# Submission, #BuildHybridAI 2026

Final values only. One field per block.

## Project name

```
Keep Until | Hands-free best-before checks for food banks
```

## Tagline

```
A food bank volunteer holds up a donated item and hears keep, set aside or discard from Food Banks Canada's chart. Gemini Nano watches on the laptop: live, 122 frames checked, 9 sent to the cloud.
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
https://www.youtube.com/watch?v=M_4EQgqf2nk
```

## Organization name

```
N/A
```

## Start date (MM-DD-YY)

```
11-14-26
```

## How it meets the main technology requirement

```
Every model call in Keep Until goes through Firebase AI Logic, imported and called at runtime on both platforms, and hybrid inference does the main job. No other model API is called.

Web (firebase/ai, set up in web/src/firebase.ts with getAI and the Gemini Developer API backend):
- web/src/ai/reader.ts: the camera check is getGenerativeModel with InferenceMode.ONLY_ON_DEVICE (Gemini Nano in Chrome, with a JSON schema). The code reads each answer's inferenceSource and throws away any that is not on_device. The date read is ONLY_IN_CLOUD (gemini-3.5-flash-lite, responseJsonSchema).
- web/src/recall.ts: the recall decision at shift start is PREFER_IN_CLOUD.
- web/src/main.ts picks the mode for each job and falls back to the cloud when the browser has no on-device model, and the screen says where each read ran.

Android (com.google.firebase.ai with firebase-ai-ondevice): android/app/src/main/java/com/keepuntil/sort/ai/PhoneReaders.kt builds the check with OnDeviceConfig(mode = InferenceMode.ONLY_ON_DEVICE), Gemini Nano through AICore, and the read with ONLY_IN_CLOUD.

App Check protects every call (reCAPTCHA Enterprise on web, the debug provider on Android). The spoken answers are recordings shipped with the app, not a model call.
```

## Working demo URL

```
https://keep-until-hybrid.web.app
```

## Testing instructions

```
No account, key or install is needed. Use desktop Chrome in a normal window (App Check refuses automated and headless browsers).

1. Fastest check, any browser: open https://keep-until-hybrid.web.app/?sample=all. It reads the four sample photos in a row, in the cloud, and the answers appear on screen and in the tab title within about 10 to 30 seconds: "Turn it so the date faces the camera" (a broth carton's front, no date), "Keep until 14 FEB 2029" (its top, 2027 FE 14), "Set aside for the lead" (a yogurt, needs the fridge), "Discard" (peanut butter dated 2021, after two reads agree). You can also press Try a sample photo on the first screen, once per photo.

2. Hands-free, recorded, any browser: https://keep-until-hybrid.web.app/?replay=1 replays a real run on Gemini Nano check by check, showing which checks stayed on the laptop and which went to the cloud.

3. Hands-free on your own Gemini Nano: in chrome://flags turn on "Prompt API for Gemini Nano", "Prompt API for Gemini Nano with Multimodal Input" and "Gemma 4 for Built-in AI", then relaunch Chrome. Plug the laptop in (on battery hands-free switches itself off). Open the site, press Start shift, allow the camera, turn on Hands-free and hold a packaged food up to the webcam. It says "turn it" until the date faces the camera, then answers aloud. Gemini Nano's first start can take a few minutes; until it is ready, items are read in the cloud and the screen says so. With no item to hand, /?clip=1 plays a 70-second clip of real pantry photos in the camera's place on your Gemini Nano.

Samples, clips and replays are never added to a food bank's log. The Android app (android/ in the repo) has the same read loop and chart; it is shown in the video, and building it needs your own Firebase project and App Check debug token, so the web app is the way to try it here.
```

## License URL

```
https://github.com/JonathanSolvesProblems/keep-until/blob/main/LICENSE
```

## Built with

```
firebase-ai-logic, gemini-nano, gemini, chrome-built-in-ai, firebase-app-check, recaptcha-enterprise, firebase-authentication, cloud-firestore, firebase-remote-config, firebase-performance-monitoring, cloud-functions-for-firebase, cloud-scheduler, firebase-crashlytics, firebase-hosting, google-sheets-api, typescript, vite, kotlin, jetpack-compose, camerax, android, node.js, python, github-actions, elevenlabs
```

## Story

```markdown
## A carton at the sort table

A volunteer at a food bank sort table picks up a donated carton of broth. The top says `2027 FE 14`. Is that a date? Is it past?

Food Banks Canada publishes a chart of how long each kind of food stays good past its best-before date. A volunteer with an item in each hand has no time to look a row up. A 2019 guest post on Food Banks Canada's blog, written about households, says what people tend to do instead: "Many people incorrectly say food has 'expired' if it reaches its best before date, so they throw it out." A sort table makes that call on every donated item, and anything unclear goes to the sort lead, the person running the table.

Monthly visits to Canada's food banks reached close to 2.2 million in March 2025, double 2019 (Food Banks Canada, HungerCount 2025).

## Hands full, nothing to press

The volunteer holds the item up to a laptop webcam and doesn't touch anything.

Gemini Nano watches the camera, on the laptop, in Chrome. Every couple of seconds it checks whether a package is in view, whether its date faces the camera, and whether it needs the fridge. If the date faces away it says "turn it", aloud. Watching from the cloud would mean sending every frame, about 30 a minute, and the webcam sees the volunteer's face too. So the cloud is only called when there is something to read: a date, a fridge item, or the name once the date is known.

That frame goes to Gemini, which copies the stamp as printed (Canadian stamps put the year first and use bilingual months, like `2027 FE 14`) and names the kind of food. Then code takes over. It parses the stamp, looks up Food Banks Canada's row and answers: keep until a date, set aside for the sort lead, or discard. A discard needs a second, independent read that finds the same date, and the second read is never told what the first one found.

- One item is often two photos. The front shows the name and no date, the top shows the date and no name. Keep Until asks for the side it's missing and answers from both.
- Every item becomes a row in the Google Sheet the coordinator connects (Drive file access only), and in Firestore.
- Every morning a Cloud Function pulls the Government of Canada recall feed and lists kept items that share a brand with a food recall. At the next shift start Gemini decides each one: pull it, check the lot code, or no match.

Without Gemini Nano (another browser, or the Android app on a phone that can't run it) the volunteer presses **Read item**, every read goes to the cloud, and the screen says so.

No item or webcam to hand? On the live site, press **Try a sample photo** four times (a carton that has to be turned, its top, a yogurt, a jar of peanut butter dated 2021), or **Watch a hands-free run**.

## Live, with real items

On November 28 I held items from my kitchen up to the webcam on the live site, hands-free: 122 checks on the laptop, 9 frames sent to the cloud (10 cloud reads: the can was read twice), 6 items. The laptop said "turn it" to the broth carton's front by itself (one later look at the front went to the cloud, which found no date), and the top was read in the cloud and kept until 14 February 2029. Feta, cream cheese and parmesan were set aside for the fridge.

Then a can. Its first read found 2023, a discard by the chart. The second, independent read found 2029, its real date, so it went to the sort lead instead of the bin. Not graded: no answers were registered first.

## How I built it on Firebase

A new project: the first commit is from November 14, 2026.

- **Firebase AI Logic, a different mode for each job.** Watching the camera is `InferenceMode.ONLY_ON_DEVICE` (Gemini Nano through Chrome's Prompt API, with a JSON schema). Before each check the code confirms the browser has an on-device model, and it throws away any answer whose `inferenceSource` isn't `on_device`. Reading the date is cloud only (`gemini-3.5-flash-lite`, minimal thinking, `responseJsonSchema`, at most 1,024 output tokens and 30 seconds). The recall check is `PREFER_IN_CLOUD`. Every answer records `inferenceSource`, and the screen says where each read happened and how long it took.
- App Check (reCAPTCHA Enterprise on web, debug provider on Android), Authentication (anonymous for volunteers, Google with Drive file access for the coordinator's sheet), Firestore (offline persistence, append-only rules), Remote Config (the cloud model and each food bank's own policy over the chart), Performance Monitoring (a trace around every read, tagged on-device or cloud), Cloud Functions with Cloud Scheduler (the daily recall pull), Crashlytics on Android, and Hosting.
- **Android** (Kotlin, `firebase-ai` with `firebase-ai-ondevice`) has the same read loop and the same chart gate, with Read item under the thumb and no hands-free. The two gates agree on 294 date stamps and 2,580 chart decisions, written by the TypeScript and replayed by a Kotlin test.
- I built it with a coding agent and the Firebase agent skills (14, installed with `npx skills add firebase/agent-skills` and pinned in `skills-lock.json`); `firebase-ai-logic-basics` set the provisioning order on day two. Decisions through November 19 are dated in `devpost/build-log.md`, and every later measurement has its own dated file in `results/`.
- The voice is 124 short recordings made once with ElevenLabs and shipped with the app, so it can't say a sentence that isn't on the list. Only if a recording can't play does Chrome's own voice say the same words.

## What didn't work first

My first design had Gemini Nano read everything. On real Gemini Nano that handled 4 of 15 photos. As a checker (is a package in view, is a date facing the camera) Nano was right on 10 of 15. So Nano checks and the cloud reads.

On November 27, with Chrome's newer on-device model, I tried again to give Nano the whole job. Reading alone it got 13 of 100 outside dates right (the cloud: 71) and sent 94 of the 100 items to the sort lead, repeating digits it couldn't make out (`12/07/2222`). Each of the 4 items it did discard was right, so the two-read rule held. Nano stays the watcher.

The two-read rule came from my pantry. One cloud read took a bag of chocolate chips' 2027 stamp for 2026 and said discard. So a discard now needs two reads that agree. A keep is still decided on one (see Limits).

## Results

**Hands-free, graded.** My 16 pantry photos played in the camera's place as 8 items, with expected answers committed first: 100 checks on the laptop, 6 calls to the cloud, 6 of 7 graded items right. The miss was the small, upside-down date on a bag of chocolate chips, never found. Run again the next morning: 104 checks on the laptop, 6 calls to the cloud, the same 6 of 7. A shorter run replays check by check in any browser: https://keep-until-hybrid.web.app/?replay=1

**Routing, against cloud only.** Sixteen pantry photos, labelled by hand before any run:

| How items are read | Handled right | Cloud calls for 16 photos |
|---|---|---|
| Nano checks every photo, the cloud reads | 13 of 15 | 6 |
| Cloud only | 14 of 15 | 16 |
| Gemini Nano alone on the laptop | 4 of 15 | 0 |

The hybrid's two misses each ask for one more turn, never a wrong keep or discard. Most of these photos should get "turn it" (always saying it would score 9 of 15), so dates have their own test.

**Dates and discards, on 100 outside photos.** Products sold in Canada, each date confirmed by an Open Food Facts volunteer, registered before the run: the cloud read 71 of 100 dates right, Gemini Nano alone 13. On 14 of the 29 misses the app read the best-before where the confirmed date was the packed-on date. 99 of the 100 items are past keeping, so this set tests reading and discarding, not keeping. All 32 discards came after two reads agreed, and all are still discards by the confirmed date. As for the second read, its cost here is 26 items sent to the sort lead that one read had right. The one wrong answer is a keep: an energy bar whose stamp is cut off after `25.05.2`, read as 2028.

**Recalls.** 16 pairs of a real Government of Canada recall notice and a same-brand item, expected answers committed before each run: Gemini 16 of 16, brand plus a product word 11 of 16, brand alone 6 of 16. The second set of 8 is the hard cases on purpose (chocolate chip cookies against a recall of the same brand's gingersnaps).

Every figure above is read from a file in the repository (`results/`, `shared/gate-vectors.json`, `devpost/build-log.md`), and a script in CI fails when one of them no longer matches.

## Limits

- Nobody at a food bank has used it yet. Everything here was measured on my own kitchen and pantry and on public photos.
- A frame sent to the cloud is the whole webcam picture, so it can show the volunteer too. The laptop sends fewer frames, not cropped ones: 9 of 122 in the live run.
- Hands-free has run live once, with 6 items, on one laptop, plugged in. On battery my laptop throttles its GPU, a check takes 6 to 10 seconds, and hands-free switches itself off and says to plug it in. After an answer it waits for two empty checks, about 4 seconds, before it reads the next item. Gemini Nano's first start after Chrome opens has taken from 150 seconds to about 8 minutes, during which items are read in the cloud.
- No Android phone has run Gemini Nano for this app. My Galaxy S24, the emulators and Firebase Test Lab's phones have no working on-device model, so Android has only run its cloud path, and says so on the screen.
- A keep is decided on one read. On the 100 outside photos one keep was wrong: a stamp cut off after `25.05.2` read as 2028, with the model sure of it.
- The model picks the chart row, and nothing grades that choice yet. The broth carton is filed under canned prepared foods, because the chart has no row for cartons.
- Lot codes are not read, so a recall limited to certain lots always goes to the sort lead. All 16 recall cases ran in the cloud; the on-device fallback is not measured.

## What's next

Between November 15 and 27 I wrote to Food Banks Canada, Feed Ontario, North York Harvest Food Bank, Food Banks Mississauga and Daily Bread Food Bank, asking how their volunteers decide what to keep past the date and whether I could try this at a sort shift. No shift happened before the deadline.

- A sort shift. One morning at a real table gives the number this page doesn't have: how many items the chart says to keep that would otherwise have been binned.
- Canadian stamps at scale. The 100-photo test is numeric dates. Year-first stamps like `2027 FE 14` need their own set, and so does the model's choice of chart row.
- A phone that runs Gemini Nano, to check the Android app's on-device path on real hardware.

## Why it fits

- **Technological implementation** ("how effectively does it use Firebase AI Logic hybrid inference"). Each job uses the mode its measurement chose (`results/ablation-inference-mode.md`). In the graded hands-free run Gemini Nano handled 94 of 100 frames on the laptop and the cloud was called for 6 (`results/handsfree-long-2026-11-26.md`).
- **Design** ("a complete, coherent product experience, not just a technical proof of concept"). The answer fills the screen in its colour with its word, the stamp is re-printed large as it was read, and the voice says it, so a volunteer with full hands doesn't need to read. Every item lands in the food bank's own sheet, and the recall watch keeps going after the shift. The same flow runs on Android, and from sample photos with no camera.
- **Potential impact** ("a credible, specific case for solving a real problem for a real audience"). Food bank visits in Canada have doubled since 2019, and a sort table decides, item by item, whether a donation is food or waste. Keep Until gives the volunteer Food Banks Canada's own answer and never bins on one read: live, a can that one read would have binned, good until 2029, went to a person instead.
- **Quality of the idea** ("a creative, non-obvious use of Firebase AI Logic"). A camera that watches a sort table all shift shouldn't send every frame away, so the on-device model watches and the cloud only reads. The model reads the stamp, code applies a published chart, and no item is binned until a second read agrees.
```
