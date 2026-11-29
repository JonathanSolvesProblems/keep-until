# Demo video: script and shot list

**Final cut (2026-11-28): `out/keep-until-demo.mp4`, 1:49, 1920x1080, from Jonathan's narration
(`broll/narration-take-2026-11-28.mp4`) with the app's own spoken lines placed in short gaps. Built by
`tmp/video/assets.py`, `tmp/video/build.py` (audio, captions and the vidkit edit plan) and
`tmp/video/fix_audio.py` (48 kHz, no digital silence, clean packets). Thumbnail
`out/thumbs/thumbnail-demo.jpg`; upload text in `out/keep-until-demo.metadata.md`. A 53-second Short
for the channel (not the submission): `out/keep-until-short.mp4`.**

**What the final cut changed from the plan below.** The clause "and on a hundred outside photos none
of its thirty-two discards was wrong" is cut from the narration in measured silence: 99 of those 100
items were past keeping, so that zero proves little (`results/discard-check-2026-11-27.md`, "What it
cannot show"). Under "Food Banks Canada's chart makes the call" the video shows the chart's own page 8,
the CANNED FOODS column outlined (`tmp/video/chart_card.py`; the gallery's copy is
`scripts/gallery/fbc_chart.py`). The sheet shot is the push into the broth's row only. After the last
line, "What runs where, on Firebase" holds for 5 seconds with no narration, then the end card.

Target 80 to 95 seconds (the rules allow 3 minutes). Narration recorded first (one take, plain
voice), b-roll cut to it afterwards with the `demo-video` skill. Raw footage goes in `broll/`
(gitignored). The last shot is the made thing landing where the food bank already works: the row
in its sheet.

## Narration

```
A donated carton of broth. The top says 2027 FE 14. Is that a date? Is it past? At a food bank sort table a volunteer has a few seconds to decide, and good food gets thrown out because of the date on it. This is Keep Until. I hold the carton up to the laptop. Gemini Nano runs right on the laptop through Firebase AI Logic, sees there's no date on this side, and nothing leaves the laptop. I turn it. Now the date faces the camera, so just that one frame goes to Gemini in the cloud, which copies the stamp the way it's printed, and Food Banks Canada's chart makes the call. In this run the laptop checked a hundred and twenty-two frames and only sent nine to the cloud. Feta needs the fridge, so it goes to the sort lead. Nothing gets binned on one read. This can is good until 2029, but the first read saw 2023. A second read disagreed, so it goes to a person instead of the bin. When two reads do agree, it discards. [In the take: a clause about the 100 outside photos, cut; see above.] The same read runs on Android. Every morning a Firebase function checks what was kept against new food recalls. And every item lands as a row in the food bank's own sheet.
```

About 210 words, read straight through in one take at a normal pace. The app's own spoken lines
("Turn it, so the date faces the camera", "Keep. Until February 2029.", the fridge line, "Set aside
for the lead", "Discard...") are already in the footage: the gaps for them are made in the edit, at
the sentence breaks, so the narration is read without pauses.

**The narration must match the footage.** "I hold the carton up" and "I turn it" are true only over
the live take (shots 3L to 5L below: your hands, the real carton, the laptop's webcam). Every
hands-free recording so far played a clip of still photos in the camera's place. If the live take
is not filmed, record these lines instead for shots 3 to 4:

```
This is Keep Until. Here a clip of my own pantry photos plays in the camera's place. Gemini Nano, running on the laptop, sees there's no date on the carton's front.

(the app, aloud: "Turn it, so the date faces the camera.")

Nothing has left the laptop. The top comes next. The date faces the camera, so that one frame goes to Gemini in the cloud, which copies the stamp as it is printed. Food Banks Canada's chart decides.
```

### The live take (about 15 minutes, the highest-value shot left)

1. Laptop plugged in, Chrome, `https://keep-until-hybrid.web.app` (or `http://localhost:5173`).
   Press **Start shift**, allow the camera, wait for "Reading on this laptop first", press
   **Hands-free**. The sound on, at a normal volume.
2. Film over your shoulder with the phone, so the item in your hand, the screen and the app's voice
   are all in one shot. The laptop's own sound is also recorded by
   `bash tmp/scripts/record_web.sh` if you want a clean screen capture as well (tell me and I start it).
3. Hold up the broth carton, front first, about 40 cm from the webcam. Wait for "Turn it". Turn it
   to the top (`2027 FE 14`). Wait for "Keep. Until February 2029." Put it down.
4. The yogurt tub, lid to the camera: "Set aside for the lead."
5. Two or three more items from the pantry the app has never seen (a can, a box of pasta). Whatever
   it says, keep it: a real answer on an unseen item is worth more than a perfect one.

## Shots

| # | Narration line | Shot | Source | Status |
|---|---|---|---|---|
| 1 | "A donated carton of broth..." | Close-up of the carton top, `2027 FE 14 02146`, in a hand | film: phone, 4K, the real carton | needs Jonathan |
| 2 | "At a food bank sort table..." | Sort table with donations (no people's faces) | film at the sort shift; fallback: a kitchen table of donations | needs Jonathan (fallback is fine) |
| 3 | "I hold the carton up..." + the app's "Turn it" | LIVE: Jonathan's hand holds the real carton's front to the laptop webcam, hands-free on; "Turn it", badge "Checked on this laptop, nothing sent" | `broll/live-handsfree-2026-11-28-1117.mp4` (screen and app sound, 1920x1080), 12 to 20 s (the voice at 17.5 s) | recorded 2026-11-28 |
| 4 | "I turn it..." + the app's "Keep. Until February 2029." | LIVE: the carton top `2027 FE 14` in the webcam, "Date in view. Reading it in the cloud.", then Keep until 14 FEB 2029, chart page 8 | same file, 26 to 36 s (the voice at 32.2 s) | recorded |
| 5 | "Feta needs the fridge..." | LIVE: the feta tub, Set aside, the app says why | same file, 86 to 99 s (the voice at 94.6 s) | recorded |
| 6a | "Nothing gets binned on one read. This can..." + the app's "Set aside for the lead." | LIVE: the can held bottom up; the answer panel shows the reason "two reads disagree on the date" | same file, 186 to 208 s (the voice at 206.0 s); pause on the reason text | recorded. The can's stamp says 2029 (checked by hand) |
| 6b | "When two reads do agree..." + the app's "Discard..." | Screen: the peanut butter jar dated 2021, red Discard, "Two reads agreed on the date", chart page 12 | `broll/voice-sample-all-2026-11-27-0907.mp4`, 13 to 19 s (the voice is at 14.1 s) | recorded |
| (spare) | | The 2026-11-27 runs of a clip of still photos, if a live shot does not cut well | `broll/handsfree-voice-1-2026-11-27-0844.mp4`: turn at 3.5 s, keep at 19 s, yogurt at 44.8 s | recorded |
| 7 | "The same read runs on Android." | The Galaxy S24, new design: the carton top read (print head on Read item, then Keep until 14 FEB 2029 printing), then the 2021 jar read and discarded after two reads agreed, the tallies counting | `broll/android-s24-2026-11-27-2102.mp4` (portrait, 80 s, starts in the app; carton keep at about 24 to 30 s, jar read and discard at 65 to 72 s) | recorded 2026-11-27 21:02. The 0840 take is the old design, trimmed of the home screen; do not use it |
| 8 | "Every morning..." | Slide 11 (recall table), then the shift-start recall line on the app's banner | `devpost/gallery/11-recall.png`; the banner is in every web recording ("Recall check: nothing to pull. 238 food recalls...") | ready |
| 9 | "And each item lands..." | The food bank's Google Sheet, pushing in to the broth's row: Campbell's Chicken, 2027 FE 14, Best before, Keep, 2029-02-14. The planned app shot before it (`s09a`) is dropped: the webcam caught me looking away in every Keep frame | `tmp/cut/s09c-sheet-push.mp4` (7 s) | recorded 2026-11-28 |

The live take skips: 36 to 86 s (the broth answered, next item waiting), 99 to 186 s (the feta shown a
second time, then waiting), 208 to 297 s (Philadelphia and parmesan, both fridge; usable as a spare).
Faces: the webcam shows Jonathan's face in parts of the live take; crop to the item or keep it, his
choice.

Longer cut, if there is room: `broll/handsfree-voice-long-2026-11-27-0854.mp4` is the full 8-item
run with the voice (275 s, 13 spoken answers). Sped up 8x under the line about hands-free, it shows
all 16 photos and the "104 checks on the laptop, 6 calls to the cloud" title at the end.

## Pre-cut segments (2026-11-28)

`tmp/cut/` (not committed) holds each shot cut, cropped and normalized to 1920x1080, 30 fps, with the
app's sound: `s03-live-turn` (8 s), `s04-live-keep` (10 s), `s05-live-feta` (13 s), `s06a-live-can`
(22 s), `s06b-sample-discard` (6 s, cropped below the address bar: the raw recording shows the tab
strip, including a personal mail tab, and the taskbar), `s06c-discard-slide` (4 s), `s07a-android-keep`
(8 s), `s07b-android-discard` (8 s), `s08-recall-slide` (5 s), `s09a-sheet-read` (43 s), `s09b-sheet-rows`
(7 s), and a spare `s05b-live-bag-newline` (a frozen bag set aside with the new fridge line, 20 s). Only
the narration is still to record.

## Rules for the cut

- Every number on screen matches its results file (the claims check covers the page; check the video by eye).
- No faces of clients or volunteers who did not agree to be filmed.
- Crop the screen recordings to the page (drop the tab strip and the taskbar) and zoom in: the text is small at full screen.
- No credit to the tools used to build it, in the video or the description.
- Ends on shot 9, not on a number.
