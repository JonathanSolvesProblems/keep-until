# Submission, #BuildHybridAI 2026

Final values only. One field per block. `[X]` marks a value still to come.

## Project name

```
Keep Until
```

## Tagline

```
A food bank volunteer holds up a donated item and hears keep, set aside or discard, using Food Banks Canada's chart, while Gemini Nano watches on the laptop and none of 32 discards on real photos was wrong.
```

## Platforms

```
Web (Chrome), Android
```

## Try it

```
https://keep-until-hybrid.web.app
```

## Repository

```
https://github.com/JonathanSolvesProblems/keep-until
```

## Video

```
[X]
```

## Story

```markdown
**Try it, no install:** https://keep-until-hybrid.web.app. Press **Try a sample photo** four times (a carton that has to be turned, its top, a yogurt, a jar of peanut butter dated 2021), or **Watch a hands-free run**.

## Inspiration

A volunteer at a food bank sort table picks up a donated carton of broth. The top says `2027 FE 14`. Is that a date? Is it past? Food Banks Canada publishes a chart of how long each kind of food stays good past its best-before date, but a volunteer with an item in each hand has no time to look a row up. A 2019 guest post on Food Banks Canada's blog, written about households, says what people tend to do with a date instead: "Many people incorrectly say food has 'expired' if it reaches its best before date, so they throw it out." A sort table makes that call on every donated item.

## What it does

The volunteer holds the item up to a laptop webcam and does not touch anything.

- **Gemini Nano watches.** It runs in Chrome and checks the camera every couple of seconds: is a package in view, is its date facing the camera, does it need the fridge. It says "turn it" itself, aloud. The cloud is called only when there is something to read: a date, a fridge item, or the name once the date is known. At a sort table the webcam also sees the volunteer. Watching in the cloud would send every frame, face included; in my first live run the laptop checked 122 frames and sent 9. One check every 2 seconds would also be 30 cloud requests a minute, twice the 15 a minute the cloud's free tier allows.
- **The cloud reads the date, and a published chart makes the call.** That one frame goes to Gemini, which is asked to copy the stamp as printed (Canadian stamps put the year first and use bilingual months: `2027 FE 14`) and to name the kind of food. Code parses the stamp, looks up Food Banks Canada's row and answers keep until a date, set aside for the sort lead, or discard. A discard needs a second, independent read that finds the same date; the second read is never told what the first one found.
- One item is often two photos. The front shows the name and no date, the top shows the date and no name. Keep Until asks for the side it is missing and settles from both.
- Every item becomes a row in the Google Sheet the coordinator connects (Drive file access only), and in Firestore.
- Every morning a Cloud Function pulls the Government of Canada recall feed and lists kept items that share a brand with a food recall. At the next shift start Gemini settles each one: pull it, check the lot code, or no match.

Without Gemini Nano (another browser, or the Android app on a phone that cannot run it) the volunteer presses **Read item**, every read goes to the cloud, and the screen says so.

## How I built it on Firebase

A new project: the first commit is from November 14, 2026.

- **Firebase AI Logic, a different mode for each job.** Watching the camera is `InferenceMode.ONLY_ON_DEVICE` (Gemini Nano through Chrome's Prompt API, with a JSON schema). Before each check the code confirms the browser has an on-device model, and it throws away any answer whose `inferenceSource` is not `on_device`. Reading the date is cloud only (`gemini-3.5-flash-lite`, minimal thinking, `responseJsonSchema`, at most 1,024 output tokens and 30 seconds). The recall check is `PREFER_IN_CLOUD`. Every answer records `inferenceSource`, and the screen says where each read happened and how long it took.
- **I chose the split by measuring it.** My first design read everything on Nano. On real Gemini Nano that handled 4 of 15 photos. As a checker (is a package in view, is a date facing the camera) Nano was right on 10 of 15. So Nano checks and the cloud reads. On November 27, with Chrome's newer on-device model, I tried again to give Nano the whole job: reading alone it got 13 of 100 outside dates right (the cloud: 71) and sent 94 of the 100 items to the sort lead, repeating digits it could not make out (`12/07/2222`). Each of the 4 items it did discard was right, so the two-read rule held. Nano stays the watcher.
- App Check (reCAPTCHA Enterprise on web, debug provider on Android), Authentication (anonymous for volunteers, Google with Drive file access for the coordinator's sheet), Firestore (offline persistence, append-only rules), Remote Config (the cloud model and each food bank's own policy over the chart), Performance Monitoring (a trace around every read, tagged on-device or cloud), Cloud Functions with Cloud Scheduler (the daily recall pull), Crashlytics on Android and Hosting.
- **Android** (Kotlin, `firebase-ai` with `firebase-ai-ondevice`) has the same read loop and the same chart gate, with Read item under the thumb and no hands-free. The two gates agree on 294 date stamps and 2,580 chart decisions written by the TypeScript and replayed by a Kotlin test.
- I built it with a coding agent and the Firebase agent skills (14, installed with `npx skills add firebase/agent-skills` and pinned in `skills-lock.json`); `firebase-ai-logic-basics` set the provisioning order on day two. Every decision and the measurement behind it is dated in `devpost/build-log.md`.
- The voice is 124 short recordings made once with ElevenLabs and shipped with the app, so it cannot say a sentence that is not on the list. Only if a recording cannot play does Chrome's own voice say the same words.

## Results

**Live, with real items and my hands.** On November 28 I held items from my kitchen up to the laptop's webcam on the live site, hands-free on: 122 checks on the laptop, 9 frames sent to the cloud (10 cloud reads, as the can was read twice), 6 items. The laptop answered "turn it" to the broth carton's front by itself; on a second look it took the front's print for a date and sent that frame to the cloud, which found none. The top was read in the cloud and kept until 14 February 2029. Feta, cream cheese and shredded parmesan were set aside for the fridge. A can's first read found 2023, which the chart would discard. The can is good until 2029: the second, independent read found 2029, disagreed, and the can went to the sort lead instead of the bin. No answers were registered before this run, so it is not graded.

**Hands-free, graded.** A clip of all 16 of my pantry photos played in the camera's place: 8 items, held up face by face, with the expected answer for each committed before the run. 100 checks on the laptop, 6 calls to the cloud, 6 of 7 graded items right. Nano settled 94 of the 100 frames by itself ("turn it", "put it down", nothing in view). The broth was kept until February 2029, and the yogurt and the parmesan were set aside for the fridge. The 3 items with no date in any photo were asked to be turned, which is right. The miss: it never found the small, upside-down date on a bag of chocolate chips. Run again the next morning with the voice on: 104 checks on the laptop, 6 calls to the cloud, the same 6 of 7 and the same miss. A shorter run (31 checks on the laptop, 2 calls to the cloud) replays check by check in any browser: https://keep-until-hybrid.web.app/?replay=1

**Routing, against cloud only.** Sixteen pantry photos, labelled by hand before any run:

| How items are read | Handled right | Cloud calls for 16 photos |
|---|---|---|
| Nano checks every photo, the cloud reads | 13 of 15 | 6 |
| Cloud only | 14 of 15 | 16 |
| Gemini Nano alone on the laptop | 4 of 15 | 0 |

The hybrid gives up one photo, and neither of its misses is a wrong keep or discard: each asks for the item to be turned once more. This set mostly tests routing (an app that always said "turn it" would score 9 of 15), so date reading has its own test.

**Date reading, on outside photos.** 100 products sold in Canada whose expiry date an Open Food Facts volunteer confirmed, registered before the run: the app read the same date on 71 of 100. A reviewer then looked at each of the 29 misses. On 14 the package prints two dates and the app read the best-before, use-by or expiry date where the confirmed one was the packed-on or production date; 2 were clear misreads by the app.

**Discards: 32, and none wrong.** Most of those photos are years old: by the chart, 99 of the 100 items are past keeping, so this set tests discards, not keeps. The app discarded 32 items, each after two independent reads found the same date, and every one is still a discard when the chart is given the date the Open Food Facts volunteer confirmed (`scripts/discard_check.ts`). The second-read rule has a cost: 26 times the second read did not find the same date, so the item went to the sort lead, and the first read alone would have been right. Binning good food is the chocolate chips: one cloud read took their 2027 stamp for 2026 and said discard, which is why the second read exists. The one wrong answer in the set is a keep: the app kept 2 items, 1 was wrong, an energy bar whose stamp is cut off after `25.05.2`, read as 2028 where the confirmed date makes it a discard. A keep is decided on one read.

**Recalls.** 16 pairs of a real Government of Canada recall notice and a same-brand item, expected answers committed before each run: Gemini 16 of 16, brand plus a product word 11 of 16, brand alone 6 of 16. The second set of 8 is the hard cases on purpose (chocolate chip cookies against a recall of the same brand's gingersnaps).

Every figure above is read from a file in the repository (`results/`, `shared/gate-vectors.json`, `devpost/build-log.md`), and a script in CI fails when one of them no longer matches.

## Limits

- Nobody at a food bank has used it yet. Everything here was measured on my own kitchen and pantry and on public photos.
- Hands-free has run live once, with 6 items, on one laptop, plugged in. On battery my laptop throttles its GPU, a check takes 6 to 10 seconds, and hands-free switches itself off and says to plug it in. After an answer it waits for two empty checks, about 4 seconds, before it reads the next item. Gemini Nano's first start after Chrome opens has taken from 150 seconds to about 8 minutes, during which items are read in the cloud.
- No Android phone has run Gemini Nano for this app. My Galaxy S24, the emulators and Firebase Test Lab's phones have no working on-device model, so Android has only run its cloud path, and says so on the screen.
- A keep is decided on one read. On the 100 outside photos one keep was wrong: a stamp cut off after `25.05.2` read as 2028, with the model sure of it.
- The model picks the chart row, and nothing grades that choice yet. The broth carton is filed under canned prepared foods, because the chart has no row for cartons.
- Lot codes are not read, so a recall limited to certain lots always goes to the sort lead. All 16 recall cases ran in the cloud; the on-device fallback is not measured.

## What's next

Between November 15 and 27 I wrote to Food Banks Canada, Feed Ontario, North York Harvest Food Bank, Food Banks Mississauga and Daily Bread Food Bank, asking how their volunteers decide what to keep past the date and whether I could try this at a sort shift. No shift happened before the deadline.

- A sort shift. One morning at a real table gives the number this page does not have: how many items the chart says to keep that would otherwise have been binned.
- Canadian stamps at scale. The 100-photo test is numeric dates. Year-first stamps like `2027 FE 14` need their own set, and so does the model's choice of chart row.
- A phone that runs Gemini Nano, to check the Android app's on-device path on real hardware.

## Why it fits

- **Technological implementation.** Each job uses the Firebase AI Logic mode its measurement chose (`results/ablation-inference-mode.md`): Gemini Nano settled 94 of 100 frames on the laptop, and the cloud was called for 6.
- **Design.** The answer fills the screen in its colour with its word, the stamp is re-printed large as it was read, and the voice says it, so a volunteer with full hands does not need to read. The same flow runs on Android and from sample photos with no camera.
- **Potential impact.** A sort table decides, item by item, whether a donation is food or waste. Keep Until gives the volunteer Food Banks Canada's own answer, and on 100 outside photos none of its 32 discards was wrong.
- **Quality of the idea.** A best-before date means nothing until it meets a published chart, and a camera that watches a sort table all day should not send every frame away. The model reads the stamp, code applies the chart, and no item is binned until a second read agrees.
```
