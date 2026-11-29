"""Renders the Devpost gallery: one composed 1500x1000 slide per beat, in the product's own
brand, each with a headline, a badge naming where the image or number comes from, a capture
or a result, and a caption under 140 characters. Every number is read from a results file at
render time, so a changed result re-renders the slide.
    python scripts/gallery/capture.py   # the app's real states (dev server running)
    python scripts/gallery/render.py    # devpost/gallery/NN-name.png and captions.md"""
import html
import pathlib
import re
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "devpost" / "gallery" / "src"
OUT = ROOT / "devpost" / "gallery"
FONTS = (ROOT / "web" / "public" / "fonts").as_uri()
ART = (ROOT / "web" / "public" / "brand" / "art").as_uri()


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def ablation():
    t = read("results/ablation-inference-mode.md")
    row = lambda label: re.search(rf"\| \**{label}[^|]*\| \**(\d+) of (\d+)\** \| \**(\d+)\**", t)
    dev, hyb, cloud = row("On-device only"), row("Hybrid"), row("Cloud only")
    return {
        "device": f"{dev[1]} of {dev[2]}", "hybrid": f"{hyb[1]} of {hyb[2]}", "cloud": f"{cloud[1]} of {cloud[2]}",
        "hybrid_calls": int(hyb[3]), "cloud_calls": int(cloud[3]), "photos": 16,
    }


def w(d):
    return {"no_match": "clear", "check_lot": "check lot"}.get(d, d)


def recall():
    t = read("results/recall-control-2026-11-22.md")
    m = re.search(r"Model: (\d+ of \d+)\. Brand plus a product word: (\d+ of \d+)\. Brand alone: (\d+ of \d+)", t)
    second = t[t.index("## Second set"):t.index("## Both sets")]
    rows = re.findall(r"^\| (d\d) \| ([^|]+) \| ([^|]+) \| (\w+) \| (\w+) (.) \| (\w+) (.) \| (\w+) (.) \|", second, re.M)
    return {"model": m[1], "keyword": m[2], "rule": m[3], "rows": rows}


def quote():
    t = read("devpost/sources.md")
    return re.search(r'"(Many people incorrectly[^"]+)"', t)[1]


def img(name):
    return (SRC / name).as_uri()


def gate():
    import json
    v = json.loads(read("shared/gate-vectors.json"))
    return {"stamps": f"{len(v['dates']):,}", "decisions": f"{len(v['gates']):,}"}


def handsfree():
    t = read("results/handsfree-clip-2026-11-26-plugged.md")
    m = re.search(r"\*\*(\d+) checks on the laptop \(median ([\d.]+) s each\), (\d+) calls to the cloud", t)
    line = re.search(r"```\n([\d.]+s \w+.*?)\n```", t, re.S)[1].replace("\n", " ")
    looks = [(float(a), b) for a, b in re.findall(r"([\d.]+)s (\w+)", line)]
    return {"looks": m[1], "median": m[2], "calls": m[3], "timeline": looks}


def handsfree_long():
    """The registered 8-item run: its figures, its checks, and each item's mark, from the results file."""
    import json, sys
    sys.path.insert(0, str(ROOT / "scripts"))
    from make_clip import timeline
    t = read("results/handsfree-long-2026-11-26.md")
    m = re.search(r"\*\*(\d+) checks on the laptop \(median ([\d.]+) s each\), (\d+) calls to the cloud, (\d+ of \d+) graded items right", t)
    line = re.search(r"```\n([\d.]+s \w+.*?)\n```", t, re.S)[1].replace("\n", " ")
    looks = [(float(a), b) for a, b in re.findall(r"([\d.]+)s (\w+)", line)]
    control = json.loads(read("shared/handsfree-control.json"))
    marks = dict(re.findall(r"^\| ([^|]+?) \| \d+ \|.*\| (yes|\*\*no\*\*|not graded) \|$", t, re.M))
    return {"looks": m[1], "median": m[2], "calls": m[3], "items": m[4], "timeline": looks, "control": control,
            "rows": timeline(control), "marks": [marks[i["item"]] for i in control["items"]]}


def claims_output():
    import subprocess, sys
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_claims.py")], capture_output=True, text=True)
    return r.stdout.strip().splitlines()


def dates():
    t = read("results/date-control-off-ca-2026-11-22.md")
    m = re.search(r"\*\*Dates read right: (\d+) of (\d+)\.\*\*", t)
    rows = re.findall(r"^\| (.+?) \| (\d+) \|$", t[t.index("## Audit"):t.index("## Every photo")], re.M)
    return {"right": f"{m[1]} of {m[2]}", "rows": rows}


A = ablation()
D = dates()
R = recall()
GATE = gate()
H = handsfree()
HL = handsfree_long()
# The first live run with real items (results/handsfree-live-2026-11-28.md).
LIVE = dict(zip(("looks", "frames"), re.search(r"(\d+) checks on the laptop, (\d+) frames sent to the cloud",
                                               read("results/handsfree-live-2026-11-28.md")).groups()))


def discard_check():
    """The discard figures, from the results file scripts/discard_check.ts wrote up."""
    t = read("results/discard-check-2026-11-27.md")
    row = lambda label: re.search(rf"\| {label}[^|]*\| \**(\d+)\** \|", t)[1]
    return {"discards": row("Discarded"), "still": row("still a discard"), "wrong": row("wrong discards"), "disagreed": row("The second read disagreed"),
            "photos": row("Photos"), "good": row("Still good by the chart"), "kept": row("Kept by the app"),
            "wrong_keeps": row("wrong keeps"),
            "rest": str(sum(int(row(k)) for k in ("Set aside for the fridge", "Set aside for another reason", "Asked to turn", "Nothing in view")))}


X = discard_check()
# Gemini Nano reading dates alone, on the same 100 photos (results/nano-alone-2026-11-27.md).
NANO_DATES = re.search(r"Gemini Nano read (\d+) of 100 dates right", read("results/nano-alone-2026-11-27.md"))[1]
CLAIMS_OUT = claims_output()

# The clip's scenes, as committed in results/handsfree-clip-2026-11-26-plugged.md.
SCENES = [(0, 6, "empty table", None), (6, 20, "carton front", "clip-13.png"), (20, 36, "carton top", "clip-28.png"),
          (36, 46, "empty table", None), (46, 62, "yogurt lid", "clip-54.png"), (62, 70, "empty table", None)]
LOOK_COLOUR = {"clear": "#8a8780", "turn": "#151515", "next": "#5a5955", "read": "#2553c6"}


def timeline_html():
    px = 1360 / 70
    scenes = "".join(
        f'<div class="scene" style="left:{a * px}px;width:{(b - a) * px}px">'
        + (f'<img src="{img(f)}">' if f else "")
        + f"<span>{html.escape(n)}</span></div>"
        for a, b, n, f in SCENES
    )
    marks = "".join(
        f'<div class="look" style="left:{t * px - 9}px;background:{LOOK_COLOUR[k]}" title="{k}"></div>' for t, k in H["timeline"]
    )
    key = " ".join(f'<span class="key"><i style="background:{c}"></i>{k}</span>' for k, c in LOOK_COLOUR.items())
    return f'<div class="tl"><div class="scenes">{scenes}</div><div class="marks">{marks}</div><div class="axis"><span>0 s</span><span>70 s</span></div><p class="keys">{key} <span class="keynote">Each dot is one Gemini Nano check on the laptop. Blue dots went to the cloud.</span></p></div>'

ITEM_NAMES = ["broth", "corn", "yogurt", "chocolate chips", "olive oil", "baking powder", "parmesan", "baking soda"]


def long_timeline_html():
    rows = HL["rows"]
    total = rows[-1][1]
    px = 1360 / total
    photos = (ROOT / HL["control"]["photos"]).as_uri()
    scenes = "".join(
        f'<div class="scene" style="left:{a * px}px;width:{(b - a) * px}px"><img src="{photos}/{what}"></div>'
        for a, b, what, i in rows if i is not None
    )
    marks = "".join(
        f'<div class="look" style="left:{t * px - 5}px;background:{LOOK_COLOUR[k]}" title="{k}"></div>' for t, k in HL["timeline"]
    )
    items = ""
    for i, name in enumerate(ITEM_NAMES):
        faces = [(a, b) for a, b, _, j in rows if j == i]
        a, b = faces[0][0], faces[-1][1]
        mark = HL["marks"][i]
        # The expected answer, so "right" says what was right: three items show no date on any face,
        # and "turn it" is their right answer (a cold read asked, 2026-11-28).
        expected = {"keep": "keep", "set_aside": "set aside", "turn_it": "turn it"}.get(HL["control"]["items"][i]["expected"], "")
        word = {"yes": f"{expected} ✓", "**no**": f"{expected} ✗", "not graded": "not graded"}[mark]
        cls = {"yes": "", "**no**": " miss", "not graded": " ungraded"}[mark]
        items += f'<div class="item{cls}" style="left:{a * px}px;width:{(b - a) * px}px">{html.escape(name)}<small>{word}</small></div>'
    key = " ".join(f'<span class="key"><i style="background:{c}"></i>{k}</span>' for k, c in LOOK_COLOUR.items())
    return (f'<div class="tl long"><div class="scenes">{scenes}</div><div class="marks">{marks}</div><div class="items">{items}</div>'
            f'<div class="axis"><span>0 s</span><span>{total:.0f} s</span></div><p class="keys">{key} <span class="keynote">Each dot is one Gemini Nano check on the laptop. The {HL["calls"]} blue dots went to the cloud. Under each item: the answer registered before the run.</span></p></div>')


SLIDES = [
    {
        "name": "keep",
        "headline": "Best before 2027. The chart says keep it until 2029.",
        "badge": "A real run on Gemini Nano, 2026-11-26, as the app replays it",
        "body": f'<img class="cap wide" src="{img("replay-keep.png")}">',
        "caption": "Hands-free: the laptop saw the date face, the cloud read the stamp, and Food Banks Canada's chart said keep it until 2029.",
    },
    {
        "name": "problem",
        # The quote is about households and the chart is Food Banks Canada's: the headline claims
        # only what the two show (a cold read, 2026-11-28).
        "headline": "A best-before date is not the end of the food",
        "badge": "Food Banks Canada: guest blog, May 2019; Guidelines for Food Shelf Life, July 2018",
        # The problem in a Food Banks Canada guest post, and Food Banks Canada's own answer: its chart's real
        # page 8 (scripts/gallery/fbc_chart.py), the row the app files soups and broth under.
        "body": f'<div class="qcol"><blockquote class="q2">&ldquo;{html.escape(quote())}&rdquo;</blockquote>'
        '<p class="small-note">Brita Ball, PhD, on Food Banks Canada&rsquo;s blog, May 2019, writing about households.</p></div>'
        f'<div class="stack" style="flex:1"><img class="cap" src="{img("fbc-chart-p8.png")}" style="width:100%">'
        '<p class="small-note" style="max-width:none">Food Banks Canada&rsquo;s own chart, page 8: canned soups keep 2 years past best before. A sort table makes this call on every donated item.</p></div>',
        "caption": "Food Banks Canada's blog: people bin food at its best-before date. Food Banks Canada's chart, page 8: canned soups keep 2 years past it.",
    },
    {
        "name": "two-photos",
        "headline": "Front for the name, top for the date: one item",
        "badge": "The same run: the laptop said turn it by itself, nothing sent",
        "body": f'<div class="stack" style="width:100%"><div class="pair"><img class="cap" src="{img("replay-turn.png")}"><img class="cap" src="{img("replay-keep.png")}"></div>'
        '<p class="under" style="max-width:none">Left: the front has a name and no date, so Gemini Nano on the laptop says turn it, and nothing goes to the cloud. Right: the top has the date, so one cloud read answers for the item from both photos.</p></div>',
        "caption": "The front has no date, so the laptop says turn it and sends nothing. The top has the date. The app answers from both photos together.",
    },
    {
        "name": "hybrid",
        "headline": f"{A['hybrid_calls']} of {A['photos']} photos sent to the cloud, not {A['photos']}",
        "badge": "results/ablation-inference-mode.md, graded against hand labels",
        "body": f"""<table>
<tr><th>How the 16 photos are read</th><th>Handled right (15 scored)</th><th>Cloud calls (16)</th></tr>
<tr><td>Gemini Nano on the laptop only</td><td>{A['device']}</td><td>0</td></tr>
<tr class="hi"><td>Nano checks every photo, the cloud reads dates</td><td>{A['hybrid']}</td><td>{A['hybrid_calls']}</td></tr>
<tr><td>Cloud only</td><td>{A['cloud']}</td><td>{A['cloud_calls']}</td></tr>
</table>""",
        "caption": f"Gemini Nano checks each photo on the laptop; only photos with a date go to the cloud. {A['hybrid']} handled right with {A['hybrid_calls']} cloud calls.",
    },
    {
        "name": "refusal",
        "headline": "One misread would have binned good chocolate chips",
        "badge": "results/pantry-2026-11-15-cloud-repeatability.md, a real bag from my pantry",
        "body": f'''<div class="stack"><img class="cap" src="{img("chipits-stamp.png")}" style="width:620px">
<p class="small-note">The stamp, turned the right way up here. The model saw it upside down, with the day cut off.</p></div>
<table class="small"><tr><th></th><th>Read</th><th>App said</th></tr>
<tr><td>Run 1</td><td><code>26MA14</code>, 14 May 2026, already past</td><td><b>Discard</b> (wrong)</td></tr>
<tr><td>Run 2</td><td><code>2027 MA 17</code></td><td>Keep</td></tr>
<tr><td>On the bag</td><td><code>BB/MA 2027 MA</code></td><td>Best before May 2027</td></tr>
<tr class="hi"><td>Now</td><td colspan="2">A discard needs a second, independent read of the same date. If they disagree, the sort lead checks it.</td></tr>
</table>''',
        "caption": "One cloud read took a 2027 stamp for May 2026 and said discard. Now nothing is binned unless a second, independent read agrees.",
    },
    {
        "name": "discard",
        "headline": "Discard only when two reads agree",
        "badge": "results/discard-check-2026-11-27.md; photo by Open Food Facts contributors, CC BY-SA 4.0",
        "body": f'''<div class="stack"><img class="cap" src="{img("discard-peanut.png")}" style="width:860px"></div>
<table class="tiny" style="width:520px"><tr><th>100 photos, products sold in Canada</th><th>Items</th></tr>
<tr><td>Dates read right in the cloud (Gemini Nano alone: {NANO_DATES})</td><td>{D['right']}</td></tr>
<tr><td>Discarded: two reads agreed on the date</td><td>{X['discards']}</td></tr>
<tr><td>Reads disagreed: the sort lead checks it</td><td>{X['disagreed']}</td></tr>
<tr><td>Kept</td><td>{X['kept']} ({X['wrong_keeps']} wrong)</td></tr>
<tr><td>Fridge items, unclear dates, turn it, nothing in view</td><td>{X['rest']}</td></tr>
<tr class="hi"><td colspan="2">{100 - int(X['good'])} of these 100 are past keeping by the confirmed date, so the set tests reading and discards, not keeps. The one wrong answer is a keep: a cut-off year read as 2028.</td></tr>
</table>''',
        "caption": f"100 outside photos: {D['right']} dates read right. Each of {X['discards']} discards came after two reads agreed; {X['disagreed']} disagreements went to the sort lead.",
    },
    {
        "name": "aside",
        "headline": "Chilled food goes to the sort lead",
        "badge": "The same run: a real yogurt lid",
        "body": f'<img class="cap wide" src="{img("replay-aside.png")}">',
        "caption": "Fridge items, damaged packages and dates two reads disagree on are set aside for the sort lead, in plain words.",
    },
    {
        "name": "recall",
        "headline": "Same brand, same kind of food, not the same product",
        "badge": "Real recall notices; answers committed before each run; the second set is the hard cases by design",
        "body": "<div class=\"stack\" style=\"width:100%\"><table class=\"tiny\"><tr><th>Recalled</th><th>Item on the shelf</th><th>Brand alone</th><th>+ product word</th><th>Gemini</th></tr>"
        + "".join(
            f"<tr><td>{html.escape(n.split(' recalled')[0].replace(' brand', '').strip())}</td><td>{html.escape(i.strip())}</td><td>{w(rb)} {okb}</td><td>{w(rk)} {okk}</td><td><b>{w(dm)} {okm}</b></td></tr>"
            for _, n, i, exp, rb, okb, rk, okk, dm, okm in R["rows"]
        )
        + f"</table><p class=\"bigline\">Both sets, 16 cases: Gemini {R['model']}. Brand plus a product word {R['keyword']}. Brand alone {R['rule']}.</p></div>",
        "caption": f"Each morning a function lists same-brand recalls; Gemini decides them at shift start. Gemini {R['model']}; brand plus a product word {R['keyword']}.",
    },
    {
        "name": "phone",
        "headline": "Read from a metre away, on a laptop or a phone",
        "badge": "The live app at phone width, dark",
        "body": f'<img class="phone" src="{img("phone-keep.png")}"><div class="note">The verdict fills the panel in its colour, with the word. The date is shown in dot matrix, the way it is stamped on the package.</div>',
        "caption": "The decision fills the screen in its colour and always carries the word. The date is shown the way it is stamped on the package.",
    },
    {
        "name": "android",
        "headline": "The same sort table on Android",
        "badge": "Galaxy S24, a real phone; results/android-s24-2026-11-27.md",
        "body": f'<img class="phone" src="{img("android-s24-keep.png")}"><img class="phone" src="{img("android-s24-discard.png")}">'
        f'<div class="note">Same read loop, same chart, with Read item pinned under the thumb (hands-free is on the laptop only). The two gates agree on {GATE["stamps"]} date stamps and {GATE["decisions"]} chart decisions. On this Galaxy S24, with no on-device model, it reads in the cloud and says so: the carton kept until 2029, a 2021 jar discarded only after two reads agreed on the date.</div>',
        "caption": f"Android has the same read loop and chart, matching the web on {GATE['decisions']} decisions. My Galaxy S24 has no Nano, so it reads in the cloud.",
    },
    {
        "name": "hands-free",
        "headline": f"Hands-free, 8 items: {HL['looks']} checks on the laptop, {HL['calls']} calls to the cloud",
        "badge": "results/handsfree-long-2026-11-26.md, real Gemini Nano in Chrome; expected answers registered first",
        "body": long_timeline_html(),
        "caption": f"8 items, 16 photos played in the camera's place: {HL['looks']} checks on the laptop, {HL['calls']} calls to the cloud, {HL['items']} graded items right.",
    },
    {
        "name": "offline",
        "headline": "No connection? The phone says so in plain words",
        "badge": "Android 8 emulator, airplane mode; results/android-emulator-2026-11-20.md",
        "body": f'<img class="phone" src="{img("emu-a8-airplane.png")}"><img class="phone" src="{img("emu-a8-airplane-fixed.png")}">'
        '<div class="note">Before: "Hold the item steady." After: the app asks the phone whether it is online, and says the date read waits for Wi-Fi.</div>',
        "caption": "Found on an Android 8 emulator: offline, the app told volunteers to hold still. Now it asks the phone and says the read waits for Wi-Fi.",
    },
    {
        "name": "honesty",
        "headline": "A script fails the build when a number drifts",
        "badge": "scripts/check_claims.py, run in GitHub Actions on every push",
        "body": '<div class="stack" style="width:100%"><pre class="term">$ python scripts/check_claims.py\n' + html.escape("\n".join(CLAIMS_OUT)) + "</pre>"
        '<p class="under">The headline figures on the project page, the README and these captions are read from their results files at run time and compared. A retired claim coming back fails it too.</p></div>',
        "caption": "The headline figures are checked against the results files they came from, on every push. A stale or retired claim fails the build.",
    },
    {
        "name": "dates",
        "headline": f"{D['right']} dates read right on outside photos",
        "badge": "Open Food Facts photos of products sold in Canada, dates confirmed by volunteers; CC BY-SA",
        "body": "<div class=\"stack\" style=\"width:100%\"><table class=\"small\"><tr><th>The 29 misses, looked at one by one</th><th>Photos</th></tr>"
        + "".join(f"<tr><td>{html.escape(a)}</td><td>{b}</td></tr>" for a, b in D["rows"])
        + "</table><p class=\"bigline\">The test set and its scoring rule were committed before the run.</p></div>",
        "caption": f"On 100 outside photos with volunteer-confirmed dates, the app read {D['right']}; on 14 misses it read the best-before, not the packed-on date.",
    },
    {
        "name": "built",
        "headline": "What runs where, on Firebase",
        "badge": "Firebase AI Logic on Web and Android; one Firebase project",
        "body": """<div class="flow">
<div class="lane"><h3>On the laptop</h3><p><b>Gemini Nano</b>, ONLY_ON_DEVICE</p><p>Watches the camera: item in view? date facing? fridge?</p><p class="why">A check every few seconds, at no cost. These frames never leave the laptop.</p></div>
<div class="arrow">date faces the camera</div>
<div class="lane"><h3>In the cloud</h3><p><b>Gemini Flash-Lite</b>, JSON schema</p><p>Asked to copy the stamp as printed: <code>2027 FE 14</code></p><p class="why">Only for photos worth reading. A discard needs a second, independent read.</p></div>
<div class="arrow">date and food type</div>
<div class="lane"><h3>In code</h3><p><b>Food Banks Canada's chart</b></p><p>Keep until, set aside, or discard</p><p class="why">Gemini reads the stamp; the chart makes the call. Same gate on Web and Android.</p></div>
</div>
<p class="strip"><b>Lands in:</b> the food bank's Google Sheet and Firestore &nbsp; <b>Every morning:</b> Cloud Functions + Scheduler check recalls; Gemini (PREFER_IN_CLOUD) decides them at shift start &nbsp; <b>Also:</b> App Check, Auth, Remote Config, Performance Monitoring, Crashlytics, Hosting</p>""",
        "caption": "Nano watches on the laptop, the cloud reads dates, Food Banks Canada's chart decides in code, and a daily function checks recalls.",
    },
    {
        "name": "limits",
        "headline": "What it does not do yet",
        "badge": "Stated on the project page and, where it applies, on the screen",
        "body": """<ul class="limits">
<li><b>Nobody at a food bank has used it yet.</b> Everything was measured on my own pantry and on public photos.</li>
<li><b>Hands-free has run live once, with 6 items, on one laptop, plugged in.</b> On battery the laptop is too slow for it, and the app says to plug it in. Gemini Nano's first start has taken about 8 minutes.</li>
<li><b>No Android phone has run Gemini Nano for it.</b> My Galaxy S24, emulators and Test Lab phones have no working on-device model, so Android has only run its cloud path.</li>
<li><b>The model picks the chart row,</b> and nothing grades that choice yet.</li>
<li><b>Lot codes are not read.</b> A recall limited to certain lots always goes to the sort lead.</li>
</ul>""",
        "caption": "Not yet used at a food bank; hands-free run live once, plugged in; no Android Nano run; the chart row is the model's pick; no lot codes.",
    },
    {
        "name": "sources",
        "headline": "Where every rule and number comes from",
        "badge": "devpost/sources.md",
        "body": """<table class="small">
<tr><th>Used for</th><th>Source</th></tr>
<tr><td>How long each food keeps past best before</td><td>Food Banks Canada, Guidelines for Food Shelf Life, July 2018</td></tr>
<tr><td>How Canadian date stamps are printed</td><td>CFIA, Date markings and storage instructions</td></tr>
<tr><td>Food recalls checked every morning</td><td>Government of Canada, Recalls and Safety Alerts open data</td></tr>
<tr><td>Why good food gets binned</td><td>Brita Ball, PhD, guest post on Food Banks Canada's blog, 2019</td></tr>
<tr><td>A food bank's own longer limit (Remote Config)</td><td>Calgary Food Bank, Best Before Date</td></tr>
<tr><td>Date-reading test photos and their dates</td><td>Open Food Facts contributors and volunteers, CC BY-SA</td></tr>
<tr><td>Every score on this page</td><td>results/ in the repo: labels or expected answers fixed before each run</td></tr>
</table>""",
        "caption": "The chart, the stamp format, the recalls and the quote are all published sources. Every score comes from a results file in the repo.",
    },
    {
        "name": "live",
        "headline": "Live: best before 2027, kept until 2029",
        "badge": "results/handsfree-live-2026-11-28.md, on the live site",
        "body": f'<div class="stack" style="width:100%"><img class="cap wide" src="{img("live-keep-top.png")}"><p class="under" style="max-width:none">The front: &ldquo;turn it&rdquo;, from the laptop alone. The top: <code>2027 FE 14</code>, read in the cloud. Over the run, Gemini Nano checked {LIVE['looks']} frames on the laptop and sent {LIVE['frames']}.</p></div>',
        "caption": f"Live, real items: Gemini Nano checked {LIVE['looks']} frames and sent {LIVE['frames']} to the cloud. The broth carton: keep until 14 FEB 2029.",
    },
    {
        "name": "can",
        "headline": "One read would have binned a can good until 2029",
        "badge": "Live run, 2026-11-28; the can's stamp checked by hand",
        "body": f'<img class="cap" src="{img("can-reason.png")}" style="width:930px"><div class="note">First read: 2023, a discard by the chart (the date under the stamp). A second, independent read copied the stamp shown: 2029. They disagree, so a person checks it before anything is binned.</div>',
        "caption": "Live: the first read saw 2023 and would have binned a can good until 2029. The second read disagreed, so it went to the sort lead.",
    },
    {
        "name": "sheet",
        "headline": "Every item lands in the food bank's own sheet",
        "badge": "The coordinator's Google Sheet (Drive file access only); results/recall-control-2026-11-22.md",
        # The recall result itself, not the banner from the start of a session ("checked against 0
        # kept items" read as unfinished in a cold read, 2026-11-28).
        "body": f'<div class="stack" style="width:100%"><img class="cap wide" src="{img("sheet-rows.png")}">'
        f'<table class="small" style="margin-top:24px"><tr><th>Every morning a Cloud Function checks kept items against new Government of Canada recalls. 16 real notice and item pairs, answers registered first</th><th>Right</th></tr>'
        f'<tr class="hi"><td>Gemini decides: pull it, check the lot code, or no match</td><td>{R["model"]}</td></tr>'
        f'<tr><td>Brand plus a product word</td><td>{R["keyword"]}</td></tr><tr><td>Brand alone</td><td>{R["rule"]}</td></tr></table></div>',
        "caption": "Each item becomes a row in the food bank's own Google Sheet, and every morning kept items are checked against new food recalls.",
    },
]

# Upload order: the hero, then the on-device moment, then the story.
ORDER = ["keep", "hands-free", "refusal", "discard", "problem", "two-photos", "hybrid", "dates", "built", "aside", "recall", "android", "honesty", "limits", "sources"]
# The submission's preview: at most eight, in the demo video's order.
# The live keep opens it (real hands, real carton); the replay's keep is in the full gallery.
PREVIEW = ["live", "problem", "hands-free", "can", "discard", "built", "android", "sheet"]
PREV = ROOT / "devpost" / "preview"
PREV.mkdir(exist_ok=True)
for old in PREV.glob("*.png"):
    old.unlink()
BY_NAME = {s["name"]: s for s in SLIDES}
SLIDES = sorted([s for s in SLIDES if s["name"] in ORDER], key=lambda s: ORDER.index(s["name"]))
for old in OUT.glob("[0-9][0-9]-*.png"):
    old.unlink()

CSS = f"""
@font-face {{ font-family: A; src: url({FONTS}/atkinson-normal-latin.woff2); font-weight: 200 800; }}
@font-face {{ font-family: D; src: url({FONTS}/doto-normal-latin.woff2); font-weight: 100 900; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; width: 1500px; height: 1000px; background: #d0cec8; font-family: A; color: #151515; overflow: hidden; }}
.slide {{ position: absolute; inset: 0; padding: 56px 64px; display: grid; grid-template-rows: auto auto 1fr; gap: 18px; }}
.top {{ display: flex; justify-content: space-between; align-items: baseline; }}
.mark {{ font-family: D; font-weight: 900; font-size: 34px; letter-spacing: .04em; }}
.badge {{ font-size: 18px; color: #3a3936; border: 1.5px solid rgb(21 21 21 / .25); border-radius: 6px; padding: 6px 12px; }}
h1 {{ margin: 0; font-size: 62px; line-height: 1.02; font-weight: 800; letter-spacing: -.02em; max-width: 24ch; }}
.body {{ position: relative; min-height: 0; display: flex; gap: 28px; align-items: flex-start; }}
.cap.wide {{ width: 100%; max-height: none; }}
.under {{ margin: 14px 0 0; font-size: 30px; line-height: 1.35; max-width: 60ch; }}
.cap {{ max-width: 100%; max-height: 720px; border-radius: 8px; border: 1px solid rgb(21 21 21 / .14); box-shadow: 0 1px 0 rgb(21 21 21 / .06); }}
.pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }} .pair .cap {{ width: 100%; }}
blockquote {{ margin: 0; font-size: 48px; line-height: 1.2; max-width: 22ch; background: #f2f2ef; padding: 36px 40px; border-radius: 8px; }}
.art {{ width: 440px; margin-left: auto; align-self: flex-end; }}
.qcol {{ width: 430px; flex: none; display: flex; flex-direction: column; gap: 14px; }}
blockquote.q2 {{ font-size: 35px; max-width: none; padding: 28px 30px; }}
table {{ border-collapse: collapse; font-size: 36px; background: #f2f2ef; border-radius: 8px; overflow: hidden; width: 100%; }}
th, td {{ text-align: left; padding: 30px 28px; border-bottom: 1px solid rgb(21 21 21 / .12); }}
th {{ font-size: 24px; color: #3a3936; }}
tr.hi td {{ background: #1d7a46; color: #fff; font-weight: 800; }}
table.small {{ font-size: 26px; }} table.small td, table.small th {{ padding: 16px 20px; }}
table.small td:last-child {{ white-space: nowrap; }}
.big {{ position: absolute; right: 0; bottom: 0; margin: 0; font-size: 34px; font-weight: 800; background: #151515; color: #f2f2ef; padding: 12px 20px; border-radius: 8px; }}
.phone {{ height: 720px; border-radius: 22px; border: 1px solid rgb(21 21 21 / .2); }}
.note {{ font-size: 36px; line-height: 1.35; max-width: 26ch; }}
.stack {{ display: flex; flex-direction: column; gap: 10px; flex: none; }}
.small-note {{ margin: 0; font-size: 20px; color: #3a3936; max-width: 32ch; }}
code {{ font-family: D; font-weight: 800; letter-spacing: .03em; }}
.tl {{ width: 1372px; }}
.scenes {{ position: relative; height: 520px; }}
.scene {{ position: absolute; top: 0; height: 520px; border-left: 2px solid #f2f2ef; background: #8a8780; overflow: hidden; display: flex; align-items: flex-end; }}
.scene img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.scene span {{ position: relative; margin: 10px; background: #151515; color: #f2f2ef; font-size: 18px; font-weight: 700; padding: 4px 8px; border-radius: 4px; }}
.marks {{ position: relative; height: 40px; margin-top: 14px; border-bottom: 2px solid #151515; }}
.look {{ position: absolute; top: 4px; width: 18px; height: 18px; border-radius: 50%; }}
.axis {{ display: flex; justify-content: space-between; font-size: 18px; color: #3a3936; margin-top: 4px; }}
.keys {{ font-size: 26px; margin: 14px 0 0; }} .key {{ margin-right: 22px; }} .key i {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin-right: 6px; }}
.keynote {{ color: #3a3936; }}
.tl.long .scenes, .tl.long .scene {{ height: 500px; }}
.tl.long .scene {{ border-left: 1px solid #f2f2ef; }}
.tl.long .marks {{ height: 26px; }}
.tl.long .look {{ width: 10px; height: 10px; top: 6px; }}
.tl.long .keys {{ font-size: 23px; }}
.items {{ position: relative; height: 62px; margin-top: 10px; }}
.item {{ position: absolute; top: 0; text-align: center; font-size: 17px; font-weight: 700; line-height: 1.2; border-top: 4px solid #151515; padding-top: 5px; white-space: nowrap; display: flex; flex-direction: column; align-items: center; }}
.item small {{ font-size: 15px; font-weight: 400; }}
.item.miss {{ border-color: #a12a1c; color: #a12a1c; }}
.item.ungraded {{ border-color: #8a8780; color: #5a5955; }}
.tiny {{ font-size: 22px; }} table.tiny td, table.tiny th {{ padding: 10px 16px; }}
.bigline {{ margin: 0; align-self: flex-end; font-size: 28px; font-weight: 800; background: #151515; color: #f2f2ef; padding: 10px 18px; border-radius: 8px; }}
.flow {{ display: grid; grid-template-columns: 1fr 150px 1fr 150px 1fr; gap: 0; align-items: stretch; width: 100%; }}
.lane {{ background: #f2f2ef; border-radius: 8px; padding: 28px 28px; font-size: 28px; line-height: 1.35; }}
.lane h3 {{ margin: 0 0 12px; font-size: 22px; letter-spacing: .06em; text-transform: uppercase; color: #3a3936; }}
.lane p {{ margin: 0 0 10px; }} .lane .why {{ color: #3a3936; font-size: 24px; }}
.arrow {{ align-self: center; text-align: center; font-size: 22px; font-weight: 700; color: #2553c6; padding: 0 8px; }}
.arrow::after {{ content: "→"; display: block; font-size: 44px; line-height: 1; }}
.strip {{ position: absolute; left: 0; right: 0; bottom: 0; margin: 0; font-size: 25px; line-height: 1.45; background: #151515; color: #f2f2ef; padding: 16px 22px; border-radius: 8px; }}
.limits {{ margin: 0; padding: 0 0 0 34px; font-size: 33px; line-height: 1.4; max-width: 1250px; }} .limits li {{ margin-bottom: 16px; }}
.term {{ margin: 0; background: #151515; color: #fff; font-family: D; font-weight: 700; font-size: 34px; line-height: 1.5; padding: 28px 32px; border-radius: 8px; white-space: pre-wrap; max-width: 1150px; flex: none; }}
"""


def page(s):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="slide"><div class="top"><span class="mark">KEEP UNTIL</span><span class="badge">{html.escape(s['badge'])}</span></div>
<h1>{html.escape(s['headline'])}</h1><div class="body">{s['body']}</div></div></body></html>"""


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1500, "height": 1000})
    caps = []
    for i, s in enumerate(SLIDES, 1):
        assert len(s["caption"]) <= 140, f"caption over 140 for {s['name']}: {len(s['caption'])}"
        assert "—" not in s["caption"] + s["headline"], "no em dashes"
        f = OUT / f"_{s['name']}.html"
        f.write_text(page(s), encoding="utf-8")
        pg.goto(f.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        out = OUT / f"{i:02d}-{s['name']}.png"
        pg.screenshot(path=str(out))
        f.unlink()
        caps.append(f"## {i:02d}-{s['name']}.png\n\n```\n{s['caption']}\n```\n")
        print(f"ok {out.name} caption {len(s['caption'])} chars")
    prev_caps = []
    for old in PREV.glob("[0-9]-*.png"):  # names follow the order, so a reorder leaves no stale image
        old.unlink()
    for i, name in enumerate(PREVIEW, 1):
        s = BY_NAME[name]
        assert len(s["caption"]) <= 140, f"caption over 140 for {name}: {len(s['caption'])}"
        f = PREV / f"_{name}.html"
        f.write_text(page(s), encoding="utf-8")
        pg.goto(f.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(PREV / f"{i}-{name}.png"))
        f.unlink()
        prev_caps.append(f"## {i}-{name}.png\n\n```\n{s['caption']}\n```\n")
        print(f"ok preview {i}-{name}.png caption {len(s['caption'])} chars")
    (PREV / "captions.md").write_text("# Preview images and captions, in upload order\n\n" + "\n".join(prev_caps), encoding="utf-8")
    # Written before the browser closes: on a busy laptop the close has hung.
    (OUT / "captions.md").write_text("# Gallery captions, in upload order\n\n" + "\n".join(caps), encoding="utf-8")
    b.close()
