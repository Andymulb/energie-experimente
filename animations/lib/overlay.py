# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4", "pillow==11.3.0", "fonttools==4.60.1", "brotli==1.1.0", "uharfbuzz==0.51.4"]
# ///
"""Lay title, captions and labels over the rendered frames and write the videos.

usage: uv run overlay.py strings.json ID.textless.mp4 --lang fr [--out DIR] [--still 2.5,4 | --sheet 12] [--anchors anchors.json] [--crf 17]
       uv run overlay.py strings.json BUILD [--out DIR] [--percent 100] [--lang en,de] [--still 2.5,4 | --sheet 12] [--no-textless] [--crf 17]

The first form needs no Blender and no rendered pictures: it reads the film without texts and the anchors.json that lies beside strings.json. Result in DIR (default:
the folder build/video beside strings.json): ID.fr.mp4, ID.fr.srt, ID.poster.fr.png.
BUILD in the second form is the folder written by render.py (anchors.json and frames100/). Result in DIR (default BUILD/video): ID.en.mp4, ID.de.mp4, ID.textless.mp4,
ID.en.srt, ID.de.srt, ID.poster.en.png, ID.poster.de.png. --still writes single pictures for the given seconds, --sheet a contact sheet with N pictures, both without a video.
Stops with exit code 1 if the texts break a rule (check_strings.py) or a label finds no free place."""
import argparse, io, json, math, os, pathlib, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from check_strings import check, normalize, wrap
sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
W, H, FPS = 1920, 1080, 30
INK, PAPER, ACCENT = (16, 36, 56), (255, 255, 255), dict(water="#2E9BEA", heat="#FF7A1A", force="#D4145A")
FONT = find_apps.film_font()          # Inter, in font/ beside this file, or the file named by ANIM_FONT
CAP_SIZE, CAP_BOTTOM, LABEL_SIZE, MARGIN, FADE = 46, 58, 34, 44, .25
_fonts, _faces = {}, {}

class Face:
    """Inter (SIL Open Font License) in one size, converted in memory from the woff2. HarfBuzz does the kerning (Te, Wa, Vo)."""
    def __init__(self, size, weight):
        optical = 32 if size > 80 else 20
        if (weight, optical) not in _fonts:
            f = TTFont(FONT); f.flavor = None
            if "fvar" in f: want = dict(wght=weight, opsz=optical); f = instancer.instantiateVariableFont(f, {a.axisTag: want.get(a.axisTag, a.defaultValue) for a in f["fvar"].axes})
            b = io.BytesIO(); f.save(b); _fonts[weight, optical] = (b.getvalue(), hb.Font(hb.Face(b.getvalue())), f["head"].unitsPerEm, set(f.getBestCmap()))
        data, self.hb, self.em, self.cmap = _fonts[weight, optical]; self.size = size; self.ft = ImageFont.truetype(io.BytesIO(data), size, layout_engine=ImageFont.Layout.BASIC); self.asc, self.desc = self.ft.getmetrics()
    def shape(self, text):
        miss = [c for c in text if ord(c) not in self.cmap]
        if miss: sys.exit(f"the font has no {miss} for {text!r}, set ANIM_FONT to another font")
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(self.hb, b, {"kern": True, "liga": False, "calt": False, "ccmp": False}); x, out, k = 0, [], self.size / self.em
        for g, p in zip(b.glyph_infos, b.glyph_positions): out.append((text[g.cluster], (x + p.x_offset) * k)); x += p.x_advance
        return out, x * k
    def width(self, text): return self.shape(text)[1]
    def draw(self, d, x, base, text, fill, centre=True):
        """Text on the line `base`, x is the middle or the left edge."""
        g, w = self.shape(text); x -= w / 2 if centre else 0
        for c, dx in g: d.text((x + dx, base), c, font=self.ft, fill=fill, anchor="ls")

def font(size, weight):
    if (size, weight) not in _faces: _faces[size, weight] = Face(size, weight)
    return _faces[size, weight]

def fit(f, text, width):
    """Break into as few lines as fit, of similar length."""
    w = text.split(); n = 1
    while True:
        lim = f.width(text) / n; out, cur = [], ""
        for x in w:
            y = (cur + " " + x).strip()
            if cur and (f.width(y) > width or len(out) < n - 1 and f.width(cur) >= lim * .86): out.append(cur); cur = x
            else: cur = y
        out.append(cur)
        if len(out) <= n or n > 6: return out
        n += 1

def rgb(c): return tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))

def rounded(w, h, r, k=4): m = Image.new("L", (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=255); return m.resize((w, h), Image.LANCZOS)

class Sprite:
    """Picture with alpha that is blended into a frame. x, y: top left corner of the panel, pad: room for the shadow around it."""
    def __init__(self, im, pad=0): a = np.asarray(im, np.float32); self.a = a[..., 3:] / 255; self.c = a[..., :3]; self.pad = pad; self.w, self.h = im.width - 2 * pad, im.height - 2 * pad
    def draw(self, F, x, y, k=1.0):
        x, y = int(round(x)) - self.pad, int(round(y)) - self.pad; h, w = self.a.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if k <= 0 or x0 >= x1 or y0 >= y1: return
        s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; R = F[y0:y1, x0:x1]; R += (self.c[s] - R) * (self.a[s] * k)

def panel(lines, fnt, ink, fill, alpha, px, py, radius, lead=1.28, chip=None, shadow=.22, blur=14):
    asc, desc = fnt.asc, fnt.desc; lh = round(fnt.size * lead); tw = math.ceil(max(fnt.width(l) for l in lines)); cw = round(fnt.size * .85) if chip else 0
    w, h = tw + 2 * px + cw, lh * len(lines) + 2 * py; pad = blur * 3; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (*INK, 0)); m = rounded(w, h, radius)
    sh = Image.new("L", im.size); sh.paste(m, (pad, pad + blur // 3)); sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255 * shadow
    box = np.zeros((im.height, im.width), np.float32); box[pad:pad + h, pad:pad + w] = np.asarray(m, np.float32) / 255 * alpha; A = box + sh * (1 - box); C = (np.array(fill) * box[..., None] + np.array(INK) * (sh * (1 - box))[..., None]) / np.maximum(A, 1e-6)[..., None]
    im = Image.fromarray(np.dstack([C, A * 255]).round().astype(np.uint8)); d = ImageDraw.Draw(im); top = pad + py + (lh - (asc + desc)) / 2
    for i, l in enumerate(lines): fnt.draw(d, pad + px + cw + tw / 2, top + i * lh + asc, l, (*ink, 255))
    if chip: s = round(fnt.size * .5); dot = rounded(s, s, s // 2); im.paste((*rgb(chip), 255), (pad + px - 2, pad + (h - s) // 2), dot)
    return Sprite(im, pad)

def caption_sprite(text): return panel(wrap(text), font(CAP_SIZE, 600), PAPER, INK, .86, 38, 17, 20)
def chip_of(c): v = c.get("chip"); return ACCENT.get(v, v) if v else None
def label_sprite(c, l): return panel(c["text"][l].split("\n"), font(LABEL_SIZE, 650), INK, PAPER, .96, 20, 9, 14, 1.2, chip_of(c), .28, 9)

def leader(F, a, b, color, k):
    """Thin line from the label edge a to the anchor b with a dot, drawn with exact sub-pixel edges so that it does not jitter."""
    x0, x1, y0, y1 = int(max(min(a[0], b[0]) - 16, 0)), int(min(max(a[0], b[0]) + 17, W)), int(max(min(a[1], b[1]) - 16, 0)), int(min(max(a[1], b[1]) + 17, H))
    if x0 >= x1 or y0 >= y1 or k <= 0: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32) + .5; dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy; R = F[y0:y1, x0:x1]
    def put(dist, r, col, o=1.0): R[:] += (np.array(col, np.float32) - R) * (np.clip(r + .5 - dist, 0, 1) * k * o)[..., None]
    dot = np.hypot(X - b[0], Y - b[1])
    if L > 1: u = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L, 0, 1); seg = np.hypot(X - a[0] - u * dx, Y - a[1] - u * dy); put(seg, 3.2, PAPER, .8); put(dot, 10.5, PAPER); put(seg, 1.4, INK)
    else: put(dot, 10.5, PAPER)
    put(dot, 7, color)

def ramp(t, a, b, fi=FADE, fo=FADE, first=False, last=False):
    """0..1 with soft ends; no fade at the very start or end of the video."""
    if not a <= t < b: return 0.0
    u = min(1 if first else (t - a + 1 / FPS) / fi, 1 if last else (b - t) / fo, 1); return u * u * (3 - 2 * u)

def edge_point(box, p): return min(max(p[0], box[0]), box[2]), min(max(p[1], box[1]), box[3])
def hits(a, b, pad=0): return a[0] - pad < b[2] and b[0] - pad < a[2] and a[1] - pad < b[3] and b[1] - pad < a[3]
def crosses(p, q, r, s): o = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]); return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0
def seg_box(p, q, b, pad=6): return any(b[0] - pad < p[0] + (q[0] - p[0]) * u < b[2] + pad and b[1] - pad < p[1] + (q[1] - p[1]) * u < b[3] + pad for u in np.linspace(0, 1, 25))

class Film:
    """The pictures of the film without texts, straight from the MP4, so nobody needs the rendered PNG files."""
    TO_RGB = ["-an", "-sn", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24"]
    def __init__(self, path):
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate,nb_frames", "-of", "json", path], capture_output=True, text=True)
        if r.returncode: sys.exit(f"{path} cannot be read: {r.stderr.strip()[-300:]}")
        s = json.loads(r.stdout)["streams"][0]; a, b = map(int, s["avg_frame_rate"].split("/")); self.path, self.n, self.few, self.lock = path, int(s["nb_frames"]), {}, threading.Lock()
        if (s["width"], s["height"]) != (W, H) or abs(a / b - FPS) > 1e-3: sys.exit(f"{path} is {s['width']}x{s['height']} with {a / b:g} pictures per second, it must be {W}x{H} with {FPS}")
    def at(self, i):
        """One picture. A few are kept, the search for free places asks for the same ones again."""
        with self.lock:
            if i not in self.few:
                b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(i - .5, 0) / FPS:.6f}", "-i", self.path, "-frames:v", "1", *self.TO_RGB, "-"], capture_output=True).stdout
                if len(b) != W * H * 3: sys.exit(f"picture {i} cannot be read from {self.path}")
                if len(self.few) > 7: self.few.pop(next(iter(self.few)))
                self.few[i] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            return self.few[i]
    def all(self):
        """Every picture in order."""
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", self.path, *self.TO_RGB, "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
        for i in range(self.n):
            b = p.stdout.read(W * H * 3)
            if len(b) != W * H * 3: sys.exit(f"{self.path} ends after {i} of {self.n} pictures")
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
        p.stdout.close(); p.wait()

class Video:
    def __init__(self, d, build, percent, langs, anchors=None):
        self.d, self.langs = d, langs; self.dir = os.path.join(build, f"frames{percent}"); self.n = round(d["duration"] * FPS); self.problems = []
        self.film = Film(build) if os.path.isfile(build) else None; a = json.load(open(anchors or os.path.join(build, "anchors.json"))); self.anc = {k: (np.array(v["x"]), np.array(v["y"]), np.array(v["v"])) for k, v in a["anchors"].items()}
        if a["frames"] != self.n: sys.exit(f"the scene has {a['frames']} frames, strings.json says {self.n}")
        if self.film and self.film.n != self.n: sys.exit(f"{build} has {self.film.n} pictures, strings.json says {self.n}")
        self.missing = [i for i in range(self.n) if not self.has(i)]
        self.caps = [(c, {l: caption_sprite(c["text"][l]) for l in langs}) for c in d.get("captions", [])]; self.labels = [dict(c=c, s={l: label_sprite(c, l) for l in langs}) for c in d.get("labels", [])]
        self.place(); self.cards = {}
    def path(self, i): return os.path.join(self.dir, f"f_{i:05d}.png")
    def has(self, i): return bool(self.film) or os.path.exists(self.path(i))
    def frame(self, i):
        if self.film: return self.film.at(i)
        im = Image.open(self.path(i)).convert("RGB"); return np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS))

    # ---------------------------------------------------------- places of the labels
    def place(self):
        for q in self.labels:
            c = q["c"]; name = c.get("anchor"); q["hud"] = bool(re.fullmatch(r"hud_top_(left|right)(_\d)?|hud_bottom_left", name or "")); q["w"], q["h"] = max(s.w for s in q["s"].values()), max(s.h for s in q["s"].values())
            if q["hud"]:                                    # fixed to a corner of the picture, no line; _2, _3 stand below the first
                a, b = round(c["start"] * FPS), min(round(c["end"] * FPS), self.n); q.update(f=(a, b), vis=np.ones(self.n), on=list(range(a, b, 3)) or [a], cost=0, fol=False); continue
            if name not in self.anc: sys.exit(f"label {c['text']}: unknown anchor {name!r}. Known: {', '.join(self.anc)}")
            x, y, v = self.anc[name]; a, b = round(c["start"] * FPS), min(round(c["end"] * FPS), self.n); q["f"] = (a, b); vis = v.astype(float).copy(); vis[:a] = vis[a] if a < len(vis) else 0; vis[b:] = vis[b - 1]
            vis = np.convolve(np.pad(vis, 4, mode="edge"), np.ones(9) / 9, "valid"); q["vis"] = vis * vis * (3 - 2 * vis)
            on = [i for i in range(a, b, 3) if v[i]]
            if len(on) * 3 < .6 * (b - a): self.problems.append(f"label {self.name(q)}: its anchor is hidden or outside the picture for {100 - 300 * len(on) // max(b - a, 1)} % of the time")
            q["on"] = on or [a]; q["xy"] = {i: (x[i], y[i]) for i in q["on"]};
            q["pos"] = None
        for q in sorted((q for q in self.labels if q["hud"]), key=lambda q: q["c"]["anchor"]):
            above = [o for o in self.labels if o["hud"] and o.get("pos") and o["c"]["anchor"][8:12] == q["c"]["anchor"][8:12] and o["c"]["anchor"] < q["c"]["anchor"] and o["f"][0] < q["f"][1] and q["f"][0] < o["f"][1]]
            top = H - MARGIN - q["h"] if "bottom" in q["c"]["anchor"] else max((o["pos"][1] + o["h"] / 2 + 12 for o in above), default=MARGIN); q["pos"] = (W - MARGIN - q["w"] / 2 if "right" in q["c"]["anchor"] else MARGIN + q["w"] / 2, top + q["h"] / 2)
            q["xy"] = {i: q["pos"] for i in q["on"]}
        for turn in range(3):
            for q in self.labels:
                if q["hud"]: continue
                if turn and q["cost"] < 1e3 and turn == 2: continue
                best = None
                for follow in ([bool(q["c"]["follow"])] if "follow" in q["c"] else [False, True]):
                    if best and best[0] < 1e4: break
                    for pos in self.candidates(q, follow):
                        k = self.cost(q, pos, follow) + (300 if follow else 0)
                        if best is None or k < best[0]: best = (k, pos, follow)
                q["cost"], q["pos"], q["fol"] = best
        for q in self.labels:
            if q["cost"] >= 1e4: self.problems.append(f"label {self.name(q)}: no free place from {q['c']['start']} to {q['c']['end']} s. Give it \"pos\": [x, y] (centre of the box), shorten its time or move the camera")
    def name(self, q): return repr(q["c"]["text"][self.langs[0]])
    def candidates(self, q, follow):
        if "pos" in q["c"]: return [tuple(q["c"]["pos"])] if not follow else [(q["c"]["pos"][0] - np.mean([p[0] for p in q["xy"].values()]), q["c"]["pos"][1] - np.mean([p[1] for p in q["xy"].values()]))]
        P = np.array(list(q["xy"].values())); m = (0, 0) if follow else (P.min(0) + P.max(0)) / 2; out = []
        for gap in (50, 90, 140, 200, 280, 370, 470):
            for a in np.arange(0, 360, 22.5): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); out.append((m[0] + c * (gap + q["w"] / 2 * abs(c)), m[1] + s * (gap + q["h"] / 2 * abs(s) ** .5)))
        return out
    def box(self, q, i, pos=None, follow=None, size=None):
        pos, follow = pos or q["pos"], q["fol"] if follow is None else follow; w, h = size or (q["w"], q["h"]); x, y = pos
        if follow: j = min(max(i, 0), self.n - 1); ax, ay, _ = self.anc[q["c"]["anchor"]]; x, y = x + ax[j], y + ay[j]; x, y = min(max(x, MARGIN + w / 2), W - MARGIN - w / 2), min(max(y, MARGIN + h / 2), H - MARGIN - h / 2)
        return x - w / 2, y - h / 2, x + w / 2, y + h / 2
    def cap_box(self, i):
        for c, s in self.caps:
            if c["start"] * FPS <= i < c["end"] * FPS: w, h = max(x.w for x in s.values()), max(x.h for x in s.values()); return W / 2 - w / 2, H - CAP_BOTTOM - h, W / 2 + w / 2, H - CAP_BOTTOM
    def cost(self, q, pos, follow):
        k, on = 0.0, q["on"]; others = [o for o in self.labels if o is not q and o["pos"]]
        for i in on:
            b = self.box(q, i, pos, follow); p = q["xy"][i]; e = edge_point(b, p); d = math.hypot(e[0] - p[0], e[1] - p[1])
            if b[0] < MARGIN - 1 or b[1] < MARGIN - 1 or b[2] > W - MARGIN + 1 or b[3] > H - MARGIN + 1: k += 1e5
            if d < 24: k += 2e4
            c = self.cap_box(i)
            if c and hits(b, c, 18): k += 1e5
            k += d * .8 + abs(p[1] - (b[1] + b[3]) / 2) * .05
            for o in others:
                a0, a1 = o["f"]
                if not a0 <= i < a1: continue
                if o["hud"]:
                    if hits(b, self.box(o, i), 14): k += 1e5
                    continue
                j = min(o["on"], key=lambda z: abs(z - i)); ob, op = self.box(o, j), o["xy"][j]; oe = edge_point(ob, op)
                if hits(b, ob, 14): k += 1e5
                if hits((*op, *op), b, 16): k += 6e3
                if seg_box(oe, op, b): k += 3e3
                if seg_box(e, p, ob): k += 3e3
                if crosses(e, p, oe, op): k += 3e3
        k /= len(on)
        for o in others:                                    # a label that follows on another one at the same point takes its place
            near = min(abs(o["f"][0] - q["f"][1]), abs(q["f"][0] - o["f"][1])) < 45
            if near and o["c"]["anchor"] == q["c"]["anchor"] and not o["hud"] and o["fol"] == follow: k += .8 * math.dist(pos, o["pos"])
        return k + 400 * self.busy(q, pos, follow)
    def busy(self, q, pos, follow):
        """How much detail of the picture the label would cover (0 to 1), from three frames of its time."""
        r = 0
        for i in {q["on"][0], q["on"][len(q["on"]) // 2], q["on"][-1]}:
            if not hasattr(self, "_e"): self._e = {}
            if i not in self._e:
                if not self.has(i): self._e[i] = None
                else:
                    g = np.asarray(Image.fromarray(self.frame(i)).resize((W // 8, H // 8), Image.BOX), np.float32); e = np.abs(np.diff(g, axis=0, prepend=g[:1])).sum(2) + np.abs(np.diff(g, axis=1, prepend=g[:, :1])).sum(2); ref = g[[3, 3, H // 16, H // 16, -4, -4], [3, -4, 3, -4, 3, -4]]; off = np.abs(g[:, :, None] - ref).max(3).min(2)      # unlike the backdrop: part of the subject
                    m = np.maximum(np.clip(e / 60, 0, 1), np.clip((off - 25) / 40, 0, 1) * .3); self._e[i] = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            S = self._e[i]
            if S is None: continue
            x0, y0, x1, y1 = [int(min(max(v / 8, 0), m)) for v, m in zip(self.box(q, i, pos, follow), (W // 8, H // 8) * 2)]
            if x1 > x0 and y1 > y0: r = max(r, float(S[y1, x1] - S[y0, x1] - S[y1, x0] + S[y0, x0]) / ((x1 - x0) * (y1 - y0)))
        return r

    # ---------------------------------------------------------- one picture
    def compose(self, src, i, l):
        """src: uint8 frame i. Returns the picture with all texts in language l."""
        F = src.astype(np.float32); t = i / FPS; dur = self.d["duration"]
        for q in self.labels:
            c = q["c"]; k = ramp(t, c["start"], c["end"]) * float(q["vis"][i])
            if k <= 0: continue
            if q["hud"]: s = q["s"][l]; b = self.box(q, i); s.draw(F, b[2] - s.w if "right" in c["anchor"] else b[0], b[1], k); continue
            s = q["s"][l]; ax, ay, _ = self.anc[c["anchor"]]; p = (float(ax[i]), float(ay[i])); b = self.box(q, i, size=(s.w, s.h)); e = edge_point(b, p); d = math.hypot(e[0] - p[0], e[1] - p[1])
            if d > 14: leader(F, e, p, rgb(chip_of(c)) if chip_of(c) else INK, k)
            s.draw(F, b[0], b[1], k)
        for c, s in self.caps:
            k = ramp(t, c["start"], c["end"])
            if k: s[l].draw(F, (W - s[l].w) / 2, H - CAP_BOTTOM - s[l].h, k)
        for n, c in enumerate(self.d.get("cards", [])):
            k = ramp(t, c["start"], c["end"], .5, .6, c["start"] <= 0, c["end"] >= dur - 1e-3)
            if k and c.get("style") == "corner":            # over the clear picture, on a soft bright patch at the top left
                if (n, l) not in self.cards: self.cards[n, l] = self.corner(c["title"][l], c.get("subtitle", {}).get(l))
                self.cards[n, l].draw(F, 0, 0, k)
            elif k:
                g = Image.fromarray(np.clip(F, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
                V = np.asarray(g, np.float32) * .42 + np.array((246, 250, 253), np.float32) * .58; F += (V - F) * k
                if (n, l) not in self.cards: self.cards[n, l] = self.title(c["title"][l], c.get("subtitle", {}).get(l), INK, True, 64 if c.get("style") == "credits" else 124)
                self.cards[n, l].draw(F, 0, 0, k)
        return np.clip(F + .5, 0, 255).astype(np.uint8)
    def corner(self, title, sub):
        f, g = font(84, 750), font(46, 500); lines = [x for l in title.split("\n") for x in fit(f, l, 940)]; subs = [x for l in (sub or "").split("\n") if l for x in fit(g, l, 940)]; h = 98 * len(lines) + (22 + 60 * len(subs) if subs else 0)
        w = max([f.width(x) for x in lines] + [g.width(x) for x in subs]); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); a = np.exp(-(X / (w + 330)) ** 4 - (Y / (h + 230)) ** 4) * .72; a[a < .004] = 0
        im = Image.fromarray(np.dstack([np.full((H, W, 3), (246, 250, 253), np.uint8), (a * 255).round().astype(np.uint8)])); t = Image.new("RGBA", (W, H), (*INK, 0)); d = ImageDraw.Draw(t); y = 100
        for s in lines: f.draw(d, 120, y + f.asc, s, (*INK, 255), False); y += 98
        y += 22
        for s in subs: g.draw(d, 120, y + g.asc, s, (*INK, 235), False); y += 60
        return Sprite(Image.alpha_composite(im, t))
    def title(self, title, sub, ink, centre, size=124):
        im = Image.new("RGBA", (W, H), (*ink, 0)); d = ImageDraw.Draw(im); lines = title.split("\n") if centre else fit(font(100, 750), title.replace("\n", " "), 1640); size = size if centre else 100
        while max(font(size, 750).width(x) for x in lines) > 1640: size -= 4
        f, lh = font(size, 750), round(size * 1.14); g = font(54, 500); subs = wrap(sub, 60) if sub else []; h = lh * len(lines) + (34 + 70 * len(subs) if subs else 0); y = (H - h) / 2 - 20 if centre else H - 84 - h; x = W / 2 if centre else 96
        for s in lines: f.draw(d, x, y + f.asc, s, (*ink, 255), centre); y += lh
        y += 34
        for s in subs: g.draw(d, x, y + g.asc, s, (*ink, 235), centre); y += 70
        return Sprite(im)
    def poster(self, l):
        c = self.d["poster"]; F = self.frame(round(c["t"] * FPS)).astype(np.float32); u = np.clip((np.arange(H) - 560) / 380, 0, 1)[:, None, None].astype(np.float32); F += (np.array(INK, np.float32) - F) * (u * u * (3 - 2 * u) * .9)
        self.title(c["title"][l], c.get("subtitle", {}).get(l), PAPER, False).draw(F, 0, 0); return Image.fromarray(np.clip(F + .5, 0, 255).astype(np.uint8))

def encoder(path, crf):
    # hqdn3d takes out the fine render grain that would otherwise fill a third of the file
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,hqdn3d=1.5:1.5:5:5,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "slow", "-crf", str(crf), "-x264-params", "aq-mode=3:maxrate=40000:bufsize=60000", "-g", "60", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-movflags", "+faststart", "-map_metadata", "-1", path], stdin=subprocess.PIPE)

def srt(caps, l):
    f = lambda t: "{:02d}:{:02d}:{:02d},{:03d}".format(*(lambda ms: (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000))(round(t * 1000)))
    return "\n".join(f"{i}\n{f(c['start'])} --> {f(c['end'])}\n" + "\n".join(wrap(c["text"][l])) + "\n" for i, c in enumerate(caps, 1))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("strings"); ap.add_argument("build", help="the film without texts (ID.textless.mp4) or the folder of render.py"); ap.add_argument("--anchors", help="only with a film: anchors.json, if it does not lie beside strings.json"); ap.add_argument("--out"); ap.add_argument("--percent", type=int, default=100); ap.add_argument("--lang")
    ap.add_argument("--still"); ap.add_argument("--sheet", type=int); ap.add_argument("--no-textless", action="store_true"); ap.add_argument("--crf", type=int, default=17); ap.add_argument("--voice", action="store_true", help="film with a spoken voice: shows voice_note at the bottom left at the start"); a = ap.parse_args()
    d = normalize(json.load(open(a.strings, encoding="utf-8")), a.strings)
    if a.voice and "voice_note" in d:      # at the bottom left during the title
        d.setdefault("labels", []).append({"id": "voice", "anchor": "hud_bottom_left", "start": .6, "end": 4.0, "text": d["voice_note"]})
    E, warn = check(d)
    for w in warn: print("warning:", w)
    for e in E: print("ERROR:", e)
    if E: sys.exit(1)
    langs = a.lang.split(",") if a.lang else d["languages"]; film = os.path.isfile(a.build); here = os.path.dirname(os.path.abspath(a.strings))
    if not film and not os.path.isdir(a.build): sys.exit(f"{a.build} does not exist. Give the film without texts or the folder of render.py")
    if set(langs) - set(d["languages"]): sys.exit(f"strings.json has no texts for {', '.join(sorted(set(langs) - set(d['languages'])))}. It has {', '.join(d['languages'])}")
    out = a.out or os.path.join(here if film else a.build, *(["build"] if film else []), "video"); os.makedirs(out, exist_ok=True); v = Video(d, a.build, a.percent, langs, (a.anchors or os.path.join(here, "anchors.json")) if film else a.anchors); P = lambda n: os.path.join(out, f"{d['id']}.{n}")
    for p in v.problems: print("LAYOUT:", p)
    if a.still or a.sheet:
        ts = [float(t) for t in a.still.split(",")] if a.still else [(k + .5) * d["duration"] / a.sheet for k in range(a.sheet)]; idx = [min(round(t * FPS), v.n - 1) for t in ts]
        if a.sheet: have = [i for i in range(v.n) if i not in set(v.missing)]; idx = [min(have, key=lambda h: abs(h - i)) for i in idx]
        for l in langs:
            ims = [(i, Image.fromarray(v.compose(v.frame(i), i, l))) for i in idx]
            if a.still:
                for i, im in ims: im.save(P(f"still{i:05d}.{l}.png")); print(P(f"still{i:05d}.{l}.png"))
            else:
                S = Image.new("RGB", (3 * 640, -(-len(ims) // 3) * 360)); [S.paste(im.resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360)) for k, (_, im) in enumerate(ims)]; S.save(P(f"sheet.{l}.png")); print(P(f"sheet.{l}.png"))
        sys.exit(1 if v.problems else 0)
    if v.problems: sys.exit(1)
    if v.missing: sys.exit(f"{len(v.missing)} frames are missing, first: {v.missing[:10]}")
    names = langs + ([] if a.no_textless or film else ["textless"]); enc = {n: encoder(P(n + ".part.mp4"), a.crf) for n in names}
    end = next((c for c in d.get("cards", []) if c.get("hold")), None); still, more = (round((end["end"] - .5) * FPS), round(end["hold"] * FPS)) if end else (-1, 0)      # the credits stay longer, the textless film does not
    with ThreadPoolExecutor(4) as ex:
        ahead, stream = {}, v.film.all() if film else None
        for i in range(v.n):
            for j in range(i, min(i + 6, v.n) if not film else i): ahead.setdefault(j, ex.submit(v.frame, j))
            src = next(stream) if film else ahead.pop(i).result(); jobs = {n: ex.submit(v.compose, src, i, n) for n in langs}
            for n in names: enc[n].stdin.write((src if n == "textless" else jobs[n].result()).tobytes())
            if i == still:
                for _ in range(more):
                    for n in langs: enc[n].stdin.write(jobs[n].result().tobytes())
            if i % 300 == 299: print(f"{i + 1}/{v.n} frames", flush=True)
    for n in names:
        enc[n].stdin.close()
        if enc[n].wait(): sys.exit(f"ffmpeg failed for {n}")
        os.replace(P(n + ".part.mp4"), P(n + ".mp4")); print(P(n + ".mp4"), f"{os.path.getsize(P(n + '.mp4')) / 1e6:.1f} MB")
    for l in langs:
        open(P(l + ".srt"), "w", encoding="utf-8").write(srt(d.get("captions", []), l)); print(P(l + ".srt"))
        if "poster" in d: v.poster(l).save(P(f"poster.{l}.png")); print(P(f"poster.{l}.png"))
if __name__ == "__main__": main()
