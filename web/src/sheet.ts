// The food bank's own stock sheet. The coordinator connects once with Google; the app creates
// a "Keep Until stock" spreadsheet in their Drive and appends one row per logged item.
// Scope is drive.file: the app can open only files it created, nothing else in their Drive.
// Rows that cannot be sent yet (warehouse offline, sign-in timed out) wait in a local queue
// and go out with the next successful append, in order.

import { GoogleAuthProvider, linkWithPopup, signInWithPopup, type UserCredential } from "firebase/auth";
import { auth } from "./firebase";

const SCOPE = "https://www.googleapis.com/auth/drive.file";
const TAB = "Sort log";
const HEADER = [
  "Logged at", "Product", "Brand", "Chart row", "Date on package", "Date kind",
  "Decision", "Keep until", "Reason", "Chart page", "Read by", "Item id",
];

let token: { value: string; expires: number } | null = null;

function store(key: string, value?: string): string | null {
  try {
    if (value !== undefined) localStorage.setItem("keepuntil." + key, value);
    return localStorage.getItem("keepuntil." + key);
  } catch {
    return null;
  }
}

function forgetSheet(): void {
  try {
    localStorage.removeItem("keepuntil.sheetId");
    localStorage.removeItem("keepuntil.sheetOwner");
    localStorage.removeItem("keepuntil.sheetAccount");
  } catch {
    // storage blocked: nothing was kept either
  }
}

/** Why connecting failed, in the coordinator's words. The SDK's own code stays in the console. */
export function connectFailure(e: unknown): string {
  const code = (e as { code?: string })?.code ?? "";
  if (code === "auth/popup-closed-by-user" || code === "auth/cancelled-popup-request" || code === "auth/user-cancelled")
    return "Sign-in closed before it finished. Press Connect to try again, and pick the food bank's Google account.";
  if (code === "auth/popup-blocked") return "Chrome blocked the Google sign-in window. Allow pop-ups for this site, then press Connect again.";
  if (code === "auth/network-request-failed") return "No connection. Connect the sheet when the Wi-Fi is back; rows wait until then.";
  return "Could not connect the sheet. Press Connect to try again.";
}

export function sheetUrl(): string | null {
  const id = store("sheetId");
  if (!id) return null;
  // Opened under the account that made it: with several Google accounts in the browser, the
  // default one got "You need access" on the first live try (2026-11-28).
  const account = store("sheetAccount");
  return `https://docs.google.com/spreadsheets/d/${id}/edit${account ? `?authuser=${encodeURIComponent(account)}` : ""}`;
}

function queue(): string[][] {
  try {
    return JSON.parse(store("sheetQueue") ?? "[]");
  } catch {
    return [];
  }
}

function setQueue(rows: string[][]): void {
  store("sheetQueue", JSON.stringify(rows));
}

export function pendingRows(): number {
  return queue().length;
}

async function sheets(path: string, init: RequestInit): Promise<Response> {
  const r = await fetch(`https://sheets.googleapis.com/v4/spreadsheets${path}`, {
    ...init,
    headers: { Authorization: `Bearer ${token!.value}`, "Content-Type": "application/json" },
  });
  if (!r.ok) throw new Error(`Sheets ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return r;
}

/** Signs the coordinator in with Google and creates the stock sheet the first time. */
export async function connectSheet(foodBankName: string): Promise<{ url: string; uid: string }> {
  const provider = new GoogleAuthProvider();
  provider.addScope(SCOPE);
  // Always ask which account: a laptop at a sort table is shared, and picking the wrong account
  // once must be easy to undo by pressing Connect again.
  provider.setCustomParameters({ prompt: "select_account" });
  let result: UserCredential;
  const user = auth.currentUser;
  try {
    // Linking keeps the same user id, so items already logged this shift stay this user's.
    result = user?.isAnonymous ? await linkWithPopup(user, provider) : await signInWithPopup(auth, provider);
  } catch (e) {
    if ((e as { code?: string }).code !== "auth/credential-already-in-use") throw e;
    result = await signInWithPopup(auth, provider);
  }
  const cred = GoogleAuthProvider.credentialFromResult(result);
  if (!cred?.accessToken) throw new Error("Google did not return an access token");
  // Google access tokens last an hour; refresh a little early.
  token = { value: cred.accessToken, expires: Date.now() + 55 * 60 * 1000 };

  // With Drive file access an account can open only the sheets it created, so a different account
  // gets its own sheet rather than one it cannot write to.
  const owner = store("sheetOwner");
  const switching = Boolean(owner && owner !== result.user.uid);
  const email = result.user.email ?? result.user.providerData?.find((p) => p.providerId === "google.com")?.email ?? null;
  if (!store("sheetId") || switching) {
    const created = await (
      await sheets("", {
        method: "POST",
        body: JSON.stringify({
          properties: { title: `Keep Until stock: ${foodBankName}` },
          sheets: [{ properties: { title: TAB, gridProperties: { frozenRowCount: 1 } } }],
        }),
      })
    ).json();
    // The old sheet is forgotten only once the new one exists: forgotten first, a failed create
    // left no sheet, and items logged meanwhile were never queued (found by a code review, 2026-11-28).
    forgetSheet();
    store("sheetId", created.spreadsheetId);
    store("sheetOwner", result.user.uid);
    await sheets(`/${created.spreadsheetId}/values/${encodeURIComponent(`'${TAB}'!A1`)}?valueInputOption=RAW`, {
      method: "PUT",
      body: JSON.stringify({ values: [HEADER] }),
    });
  }
  if (email) store("sheetAccount", email);
  await formatSheet(store("sheetId")!);
  await flush();
  return { url: sheetUrl()!, uid: result.user.uid };
}

// Column widths in pixels, in HEADER order: wide enough that a row reads without clicking a cell.
const WIDTHS = [170, 240, 130, 280, 150, 110, 100, 110, 420, 90, 220, 200];

/**
 * Sizes the columns and bolds the header, on every connect (it costs one call and is the same each
 * time). The first live sheet cut every product and reason off at 100 pixels. A failure here never
 * stops the sheet from working.
 */
async function formatSheet(id: string): Promise<void> {
  try {
    const meta = await (await sheets(`/${id}?fields=sheets.properties`, { method: "GET" })).json();
    const tab = (meta.sheets as { properties?: { title?: string; sheetId?: number } }[] | undefined)?.find((s) => s.properties?.title === TAB)?.properties?.sheetId;
    if (tab === undefined) return;
    const requests = [
      ...WIDTHS.map((pixelSize, i) => ({
        updateDimensionProperties: { range: { sheetId: tab, dimension: "COLUMNS", startIndex: i, endIndex: i + 1 }, properties: { pixelSize }, fields: "pixelSize" },
      })),
      { repeatCell: { range: { sheetId: tab, startRowIndex: 0, endRowIndex: 1 }, cell: { userEnteredFormat: { textFormat: { bold: true } } }, fields: "userEnteredFormat.textFormat.bold" } },
    ];
    await sheets(`/${id}:batchUpdate`, { method: "POST", body: JSON.stringify({ requests }) });
  } catch (e) {
    console.warn("sheet formatting skipped", e);
  }
}

export function sheetConnected(): boolean {
  return Boolean(token && token.expires > Date.now() && store("sheetId"));
}

/** Queues a row and sends everything queued, oldest first. Returns rows still waiting. */
export async function appendRow(row: string[]): Promise<number> {
  setQueue([...queue(), row]);
  return flush();
}

// One flush at a time. Two at once (an item logged while connecting) sent the same queued rows
// twice, and clearing the whole queue after a send could drop a row added while it was in flight
// (found by a code review, 2026-11-28).
let flushing: Promise<number> = Promise.resolve(0);

export function flush(): Promise<number> {
  flushing = flushing.then(flushOnce, flushOnce);
  return flushing;
}

async function flushOnce(): Promise<number> {
  const id = store("sheetId");
  const rows = queue();
  if (!rows.length || !id || !token || token.expires <= Date.now() || !navigator.onLine) return rows.length;
  try {
    await sheets(`/${id}/values/${encodeURIComponent(`'${TAB}'!A1`)}:append?valueInputOption=RAW&insertDataOption=INSERT_ROWS`, {
      method: "POST",
      body: JSON.stringify({ values: rows }),
    });
    // Only the rows sent leave the queue; a row added meanwhile waits for the next flush.
    const left = queue().slice(rows.length);
    setQueue(left);
    return left.length;
  } catch {
    return queue().length;
  }
}

if (typeof window !== "undefined") window.addEventListener("online", () => void flush());
