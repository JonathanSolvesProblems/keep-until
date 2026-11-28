# Hands-free with real items and hands, 2026-11-28

**The first live run: real items held up to the laptop's webcam, hands-free on, nobody touching the
laptop. 122 checks on the laptop, 9 frames sent to the cloud (10 cloud reads, as the can was read twice), 6 items logged. Not graded: no answers were
registered before the run, so this is a record of what happened, not a score.**

Setup: the live site (https://keep-until-hybrid.web.app) in Chrome on my laptop, plugged in, Gemini
Nano ready after a 150-second warm-up, the laptop's own webcam, hands-free on, the voice on. Screen
and sound recorded (`broll/live-handsfree-2026-11-28-1117.mp4`, not committed; every spoken answer
in it matches one of the shipped recordings). The app's own record of the shift is
`results/handsfree-live-2026-11-28.json` (Export results).

| Item | What the app did | Spoken |
|---|---|---|
| Campbell's chicken broth carton | The laptop saw no date on the front: "Turn it", nothing sent. On a second look it took the front's print for a date and sent that frame to the cloud, which found no date. Top: `2027 FE 14`, **Keep until 14 FEB 2029** (canned prepared meals, chart page 8) | "Turn it, so the date faces the camera." "Keep. Until February 2029." |
| Saputo feta | Set aside: needs the fridge | "Set aside for the lead. Needs the fridge. The lead checks the cold chain." |
| Saputo feta, shown again | Set aside, a second row (see below) | the same |
| A can, held bottom up | First read `2023 12 13`, a discard by the chart; the second, independent read found `OC 2029FYPY 0319 12 13` and disagreed, so **set aside for the lead instead of binned** | "Set aside for the lead." |
| Philadelphia cream cheese | Date read with no name: "Turn it so the name faces the camera"; then set aside, fridge | "Turn it, so the name faces the camera." Then the fridge line |
| PC parmesan, shredded | Set aside, fridge, on one cloud read (the laptop flagged it as a fridge item) | The fridge line |

## What it showed, and what changed

- **The can.** Its stamp says 2029: I checked the can itself after the run (the embossed stamp is too
  faint to read in the webcam frames). So the first read was wrong, and on that read alone the app
  would have binned a can that is good until 2029. The second, independent read disagreed, and the
  can went to the sort lead instead.
- **"empty" in the shift list.** The can's row was named "empty": the laptop's own check had written
  that word as the product name, no cloud read found a name, and the list fell back to it. The laptop's
  check also called the feta "orange slice". Fixed on web and Android: a name comes only from a full
  read, otherwise the chart row names the item (tests in `web/src/ai/loop.test.ts` and `LoopTest.kt`).
- **The feta twice.** It was answered, then shown again (I asked for it to be turned after it was
  already set aside), and the laptop read it as a new item. Not changed: two identical items in a
  donation box are two items, and the app cannot tell them from one item shown twice.
- **Waiting between items.** After an answer the laptop needs two empty checks in a row (about 4
  seconds) before it reads the next item, so one mistaken "nothing in view" cannot read the same item
  twice. The screen said only "Put it down for the next item", and the next item was held up while the
  first was still in view. It now says "Take it out of view, then hold up the next item."
- **"The lead checks the cold chain"** is warehouse wording a new volunteer may not know. It is also a
  shipped recording, so a plainer line waits on one new recording.
