# /// script
# requires-python = "==3.13.*"
# dependencies = ["numpy==2.3.4"]
# ///
"""Give a finished film a spoken explanation.

usage: uv run voice.py speak FILM/narration.json --out DIR --model NAME --voice en=ID,de=ID [--lang en|de|all] [--lines n03,n04] [--price 15] [--pause 3] [--reference clip.wav --transcript "text"] [--max-usd 1] [--force] [--dry-run]
       uv run voice.py fit   FILM/narration.json DIR [--lang en|de|all]
       uv run voice.py mix   FILM/narration.json DIR FILM.en.mp4 OUT.en.mp4 [--lang en]
       uv run voice.py srt   FILM/narration.json DIR OUT.en.srt [--lang en]
       uv run voice.py demo  FILM/narration.json --out DIR [--lang en|de|all] [--lines n03,n04]

speak asks a speech service once per line and writes DIR/FILM.en.n01.mp3 with a .json beside it. demo does the same with the voices of macOS, only to test the timing.
fit compares every line with its time window, mix puts the lines under the video, srt writes subtitles of the spoken text.
The service must understand the common request POST .../audio/speech with model, input, voice and response_format. Its address comes from the environment variable VOICE_API.
The API key comes from the environment variable VOICE_API_KEY or from a line VOICE_API_KEY=... in the file --key-file. Exit code 0 only if everything is there and correct."""
import argparse, base64, hashlib, http.client, json, math, os, random, re, ssl, statistics, subprocess, sys, tempfile, time, urllib.error, urllib.request
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from check_strings import wrap
# An mp3 file states its own sample rate, raw pcm does not and would play at the wrong pitch after a wrong guess. So the tool asks for mp3.
API = os.environ.get("VOICE_API", "")                                        # for example https://service.example/v1/audio/speech
RETRIES, LONGEST_WAIT, TIMEOUT = 3, 120, 180                                 # own choice: tries after the first one, longest pause, seconds for one answer
LANGS = {"en": "eng", "de": "deu"}; SAY = {"en": "Samantha", "de": "Anna"}; DEMO = "macos-say"
RATE, FIRST, LAST, GAP, MAX_SPEED = 48000, .5, 89.0, .35, 1.08
LEAD, TAIL, QUIET = .03, .08, -45                                            # kept before and after the voice (s), what counts as silence (dB below the loudest moment)
LUFS, PEAK = -16.0, -1.5

# ---------------------------------------------------------- files
def load(path, langs, only=None):
    """The checked narration as (id, lines)."""
    try: d = json.load(open(path, encoding="utf-8")); film, lines = d["id"], d["lines"]; rows = [(str(n["id"]), float(n["start"]), float(n["end"])) for n in lines]
    except (OSError, ValueError, KeyError, TypeError) as x: sys.exit(f"{path} cannot be used: {type(x).__name__} {x}")
    E = [] if rows else ["there are no lines"]; name = r"[A-Za-z0-9_-]+"
    if not re.fullmatch(name, str(film)): E.append(f"id {film!r}: use only letters, digits, - and _")
    if len({r[0] for r in rows}) < len(rows): E.append("two lines have the same id")
    for (i, a, b), n in zip(rows, lines):
        if not re.fullmatch(name, i): E.append(f"line id {i!r}: use only letters, digits, - and _")
        if not FIRST - 1e-6 <= a < b <= LAST + 1e-6: E.append(f"{i}: {a} to {b} s must lie in order between {FIRST} and {LAST} s")
        for l in langs:
            t = n.get(l)
            if not isinstance(t, str) or not re.search(r"\w", t): E.append(f"{i}: language {l} is missing"); continue
            if re.search(r"[\[\]<>]", t): E.append(f"{i} {l}: brackets are directions for the voice and are not read out, they may only stand in say_{l}")
            if l == "de" and re.search(r",\s+und\b", t, re.I): E.append(f"{i} de: comma before \"und\": {t!r}")
            if not isinstance(n.get("say_" + l, t), str) or not re.search(r"\w", n.get("say_" + l, t)): E.append(f"{i}: say_{l} is empty")
    for p, q in zip(rows, rows[1:]):
        if q[1] - p[2] < GAP - 1e-6: E.append(f"{p[0]} ends at {p[2]} s and {q[0]} starts at {q[1]} s, at least {GAP} s must lie between them")
    if only: want = only.split(","); E += [f"there is no line {w!r}" for w in want if w not in {r[0] for r in rows}]
    if E: sys.exit("\n".join(f"{path}: ERROR {e}" for e in E))
    return film, [{**n, "id": r[0], "start": r[1], "end": r[2]} for n, r in zip(lines, rows) if not only or r[0] in want]

def spoken(n, l): return n.get("say_" + l, n[l])
def base(d, film, l, n): return os.path.join(d, f"{film}.{l}.{n['id']}")
def side(b):
    try: d = json.load(open(b + ".json", encoding="utf-8")); return d if isinstance(d, dict) else {}
    except (OSError, ValueError): return {}

def save(b, audio, meta):
    """The .json is written last, so a stopped run never leaves a line that looks finished."""
    if os.path.exists(b + ".json"): os.unlink(b + ".json")
    for p, data in ((b + ".mp3", audio), (b + ".json", (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode())):
        with open(p + ".part", "wb") as f: f.write(data)
        os.replace(p + ".part", p)

def run(cmd, data=None):
    p = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **({} if data is not None else {"stdin": subprocess.DEVNULL}))
    if p.returncode: sys.exit(f"{cmd[0]} failed: {p.stderr.decode(errors='replace')[-600:].strip()}")
    return p

# ---------------------------------------------------------- the API
def read_key(path):
    """Never print what comes out of here, nor an error text that could hold it."""
    key = ENV_KEY
    if not key:
        try: text = open(os.path.expanduser(path or ""), encoding="utf-8-sig").read()
        except (OSError, ValueError): sys.exit("no API key: set the environment variable VOICE_API_KEY or put the line VOICE_API_KEY=... into the file named by --key-file")
        found = [re.sub(r"\s#.*", "", v).strip(" \t\r\"'") for v in re.findall(r"^[ \t]*(?:export[ \t]+)?VOICE_API_KEY[ \t]*=(.*)$", text, re.M)]; key = ([v for v in found if v] or [""])[-1]
    if not re.fullmatch(r"[A-Za-z0-9._-]{16,}", key): sys.exit("the API key is empty or holds characters that do not belong in a key")
    return key

class Stay(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect, it would carry the key to another address."""
    def redirect_request(self, *a): return None

def tls():
    c = ssl.create_default_context()
    if not c.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"): c.load_verify_locations("/etc/ssl/cert.pem")
    return c

def clean(text, key): return re.sub(r"sk-[\w-]{4,}", "[key]", re.sub(r"[\x00-\x1f\x7f]+", " ", str(text)).replace(key, "[key]"))[:300]

def pause(headers, turn):
    """Seconds to wait before the next try: what the server asks for, otherwise 5, 15, 45 s, always with a little chance."""
    wait = 5 * 3 ** turn
    try: wait = float(headers.get("Retry-After") or (float(headers["X-RateLimit-Reset"]) / 1000 - time.time() if headers.get("X-RateLimit-Reset") else wait))
    except ValueError: pass
    return max(wait, 1) + random.uniform(.2, 1.5) if math.isfinite(wait) else LONGEST_WAIT + 1

def reason(data, key):
    """The message of an error answer, empty if there is none."""
    try: e = json.loads(data).get("error") or {}; return clean(e if isinstance(e, str) else e.get("message", ""), key)
    except (ValueError, AttributeError): return ""

SENT = [-1e9]                                                                # when the last request went out
def ask(body, key, purse, price, gap):
    """One line of speech as mp3 bytes. purse: dollars that may still be spent, gap: seconds between two requests."""
    opener = urllib.request.build_opener(Stay, urllib.request.HTTPSHandler(context=tls())); usd = len(body["input"].encode()) * price / 1e6
    head = {"Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept": "audio/mpeg", "User-Agent": "voice-tool/1.0"}
    for turn in range(RETRIES + 1):
        if usd > purse[0] + 1e-9: sys.exit("stopped: further tries could cost more than --max-usd")
        time.sleep(max(0, SENT[0] + gap - time.monotonic()))
        SENT[0] = time.monotonic()
        code, H, why = 0, {}, ""
        try:
            with opener.open(urllib.request.Request(API, json.dumps(body, ensure_ascii=False).encode(), head), timeout=TIMEOUT) as r:
                H, kind = r.headers, r.headers.get("Content-Type", ""); purse[0] -= usd; data = r.read()
                if kind.split(";")[0].strip().lower() in ("audio/mpeg", "audio/mp3") and data: return data
                why = f"the answer is not an mp3 but {clean(kind, key) or 'unknown'}, {len(data)} bytes" + (f": {m}" if (m := reason(data, key)) else "")
        except urllib.error.HTTPError as x:
            code, H = x.code, x.headers
            try: why = reason(x.read(100000), key)
            except (OSError, http.client.HTTPException): pass
        except (OSError, http.client.HTTPException) as x:
            if not H and not isinstance(x, urllib.error.URLError): purse[0] -= usd          # the request was sent, so it may have been charged
            why = "no complete answer: " + clean(getattr(x, "reason", None) or type(x).__name__, key)
        say = f"HTTP {code}: {why}" if code else why
        if code == 401: sys.exit(f"the API key was refused ({say})")
        if code == 402: sys.exit(f"not enough credit ({say})")
        if code == 403: sys.exit(f"not allowed, perhaps a budget limit ({say})")
        if code == 429 and (H.get("X-Should-Retry") or "").lower() == "false": sys.exit(f"the limit does not allow this request ({say})")
        if code and code not in (408, 429) and code < 500: sys.exit(f"the request was refused ({say})" + (". Check the voice ID and the model" if code in (400, 404) else ""))
        if turn == RETRIES: sys.exit(f"given up after {RETRIES + 1} tries ({say}). Finished lines are saved, start the same command again later")
        wait = pause(H, turn)
        if wait > LONGEST_WAIT: sys.exit(f"limit reached ({say}). Free again in about {wait / 60:.0f} minutes" + ". Finished lines are saved, start the same command again then")
        print(f"  {say}. Next try in {wait:.0f} s", flush=True); time.sleep(wait)

def voices(spec, langs):
    """--voice ID for all languages or --voice en=ID,de=ID"""
    v = dict(p.split("=", 1) for p in spec.split(",")) if spec and "=" in spec and all("=" in p for p in spec.split(",")) else {l: spec for l in langs}
    if set(v) - set(LANGS) or any(x is not None and not re.fullmatch(r"[\w.:-]+", x) for x in v.values()): sys.exit("--voice needs one ID, or one per language as en=ID,de=ID")
    return v

def speak(a):
    langs = pick(a.lang); film, lines = load(a.narration, langs, a.lines); V = voices(a.voice, langs); price = a.price; ref = None
    if not a.model and not a.dry_run: sys.exit("--model is missing: the name of the speech model of your service")
    if a.voice and a.reference: sys.exit("give --voice or --reference, not both: the documentation does not say which one would win")
    if a.transcript and not a.reference: sys.exit("--transcript belongs to --reference")
    if a.reference:
        ext = os.path.splitext(a.reference)[1].lower(); kind = {".wav": "wav", ".mp3": "mpeg"}.get(ext)
        try: clip = open(a.reference, "rb").read()
        except OSError as x: sys.exit(f"--reference: {x.strerror}")
        if not kind or not 0 < len(clip) <= 15 * 2 ** 20 or len(a.transcript or "") > 10000: sys.exit("--reference must be a wav or mp3 file of at most 15 MiB, --transcript at most 10000 characters")
        ref = [{"type": "input_audio", "input_audio": {"data": f"data:audio/{kind};base64," + base64.b64encode(clip).decode()}}] + ([{"type": "text", "text": a.transcript}] if a.transcript else [])
    elif not a.dry_run and any(not V.get(l) for l in langs): sys.exit(f"--voice is missing for {', '.join(l for l in langs if not V.get(l))}")
    mark = hashlib.sha256(json.dumps(ref).encode()).hexdigest() if ref else None; todo = []
    for l in langs:
        for n in lines:
            meta = dict(model=a.model, voice=V.get(l), reference=mark, text=spoken(n, l)); b = base(a.out, film, l, n); old = side(b)
            if a.force or not os.path.exists(b + ".mp3") or any(old.get(k) != v for k, v in meta.items()): todo.append((b, l, n["id"], meta))
    size = sum(len(m["text"].encode()) for *_, m in todo); usd = size * price / 1e6
    print(f"{film}: {len(lines) * len(langs)} lines, {len(lines) * len(langs) - len(todo)} unchanged, {len(todo)} to speak\nmodel {a.model}, {size} bytes, " + (f"expected cost ${usd:.4f}" if price else "cost unknown, give --price"), flush=True)
    if not usd <= a.max_usd: sys.exit(f"stopped: that is more than --max-usd {a.max_usd:g}")
    if a.dry_run:
        for b, l, i, m in todo: print(f"  {i} {l} {len(m['text'].encode()):4d} bytes, voice {m['voice'] or ('from the reference clip' if ref else 'not chosen')}: {m['text']}")
        return
    if not todo: return
    if not API.startswith("https://"): sys.exit("set the environment variable VOICE_API to the address of your speech service, https://.../audio/speech")
    key = read_key(a.key_file); os.makedirs(a.out, exist_ok=True); purse = [a.max_usd]
    for k, (b, l, i, m) in enumerate(todo, 1):
        body = {"model": a.model, "input": m["text"], "response_format": "mp3", **({"input_references": ref} if ref else {"voice": m["voice"]})}
        data = ask(body, key, purse, price, a.pause)
        with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
            f.write(data); f.flush(); x = decode(f.name)
        if not voiced(x): sys.exit(f"{i} {l}: the answer holds no speech. Change the text or try again")
        save(b, data, {"film": film, "line": i, "lang": l, **m}); print(f"  [{k}/{len(todo)}] {i} {l} {len(x) / RATE:.1f} s", flush=True)

def demo(a):
    langs = pick(a.lang); film, lines = load(a.narration, langs, a.lines); V = {**SAY, **(voices(a.voice, langs) if a.voice else {})}; os.makedirs(a.out, exist_ok=True)
    for l in langs:
        for n in lines:
            b = base(a.out, film, l, n); old = side(b); m = dict(model=DEMO, voice=V[l], reference=None, text=spoken(n, l))
            if os.path.exists(b + ".mp3") and old.get("model") != DEMO: sys.exit(f"{b}.mp3 is a real recording, use another --out for the demo")
            if os.path.exists(b + ".mp3") and all(old.get(k) == v for k, v in m.items()): continue
            with tempfile.TemporaryDirectory() as t:
                run(["say", "-v", V[l], "-o", t + "/a.wav", "--data-format=LEI16@44100", "-f", "-"], m["text"].encode()); run(["ffmpeg", "-v", "error", "-i", t + "/a.wav", "-b:a", "128k", t + "/a.mp3"]); data = open(t + "/a.mp3", "rb").read()
            save(b, data, {"film": film, "line": n["id"], "lang": l, **m}); print(f"  {n['id']} {l}, {V[l]}", flush=True)
    print("demo voices of macOS, only for testing the timing")

# ---------------------------------------------------------- sound
def decode(path, extra=()): return np.frombuffer(run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "1", "-ar", str(RATE), *extra, "-f", "f32le", "-"]).stdout, np.float32).astype(float)

def levels(x, hop=RATE // 100): k = len(x) // hop; return np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1))

def voiced(x):
    """(first, last) sample of the voice, to 10 ms. None if there is only silence."""
    r = levels(x)
    if len(r) < 3 or r.max() < 1e-3: return None
    on = r > r.max() * 10 ** (QUIET / 20); on = np.flatnonzero(on & (np.roll(on, 1) | np.roll(on, -1)))      # one loud moment alone is a click
    return (int(on[0]) * RATE // 100, int(on[-1] + 1) * RATE // 100) if len(on) else None

def trim(x):
    """Cut the silence away. Returns (clip, seconds before the voice, seconds of voice)."""
    a, b = voiced(x); p, q = max(a - round(LEAD * RATE), 0), min(b + round(TAIL * RATE), len(x)); c = x[p:q].copy(); u = lambda n: .5 - .5 * np.cos(np.pi * (np.arange(n) + .5) / n)
    i, o = u(RATE // 200), u(max(RATE // 200, min(q - b, RATE // 20))); c[:len(i)] *= i; c[-len(o):] *= o[::-1]; return c, (a - p) / RATE, (b - a) / RATE

def fitted(path, d, l, quiet=False):
    """Every line of one language, trimmed and at most 1.08 times faster. Stops if a line is missing, outdated or too long."""
    film, lines = load(path, [l]); out, bad, warn = [], [], []
    for n in lines:
        b = base(d, film, l, n); s = side(b); room = n["end"] - n["start"]
        if not os.path.exists(b + ".mp3") or not s: bad.append(f"{n['id']} {l}: there is no recording"); continue
        if s.get("text") != spoken(n, l): bad.append(f"{n['id']} {l}: the text was changed after the recording, speak it again"); continue
        x = decode(b + ".mp3")
        if not voiced(x): bad.append(f"{n['id']} {l}: the recording is silent"); continue
        r = levels(x); clip, lead, dur = trim(x); need = dur / room; speed = 1.0; cps = len(spoken(n, l)) / dur
        if r[-2:].mean() > r.max() * .1: warn.append(f"{n['id']} {l}: the recording stops in the middle of a sound, listen to its end")
        if 1 < need <= MAX_SPEED:
            speed = min(need * 1.004, MAX_SPEED); clip, lead, dur = trim(np.frombuffer(run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f"atempo={speed:.5f}", "-f", "f32le", "-"], clip.astype(np.float32).tobytes()).stdout, np.float32).astype(float))
        late = dur - room > .011                            # the voice is measured in steps of 10 ms
        if late: bad.append(f"{n['id']} {l}: {dur * speed:.2f} s of speech for a window of {room:.2f} s needs speed {need:.3f}, at most {MAX_SPEED} is allowed. Shorten the text or move the times")
        if not quiet: print(f"  {n['id']} {l}: window {room:5.2f} s, voice {dur * speed:5.2f} s, needs {need:.3f}, " + ("TOO LONG" if late else f"speed {speed:.3f}" if speed > 1 else f"ok, {room - dur:.2f} s left") + f", {cps:.1f} characters/s")
        out.append(dict(id=n["id"], start=n["start"], end=n["end"], text=n[l], clip=clip, lead=lead, dur=dur, cps=cps, model=s.get("model"), who=(s.get("model"), s.get("voice"), s.get("reference"))))
    mid = statistics.median([o["cps"] for o in out]) if out else 0
    bad += [f"{o['id']} {l}: only {o['dur']:.2f} s of speech, most of the text must be missing. Speak it again with --force --lines {o['id']}" for o in out if o["cps"] > 2.5 * mid]
    warn += [f"{o['id']} {l}: {o['cps']:.1f} characters/s, the others have about {mid:.1f}. Listen whether words are missing or doubled" for o in out if not .6 < o["cps"] / mid < 1.6]
    for w in warn: print("warning:", w)
    if len({o["who"] for o in out}) > 1: print(f"warning: {l}: the lines come from different voices or models: " + ", ".join(f"{o['id']} {o['who'][1] or 'reference clip'} ({o['model']})" for o in out))
    if any(o["model"] == DEMO for o in out): print("NOTE: demo voices of macOS, not for publishing")
    return film, out, bad

def stop(bad):
    if bad: sys.exit("\n".join("ERROR: " + b for b in bad))

def fit(a):
    bad = []
    for l in pick(a.lang):
        film, L, e = fitted(a.narration, a.dir, l); bad += e
        if L: os.makedirs(os.path.join(a.dir, "fit"), exist_ok=True)
        for o in L: run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", os.path.join(a.dir, "fit", f"{film}.{l}.{o['id']}.wav")], o["clip"].astype(np.float32).tobytes())
    stop(bad); print("all lines fit")

def loudness(x):
    """Integrated loudness (ITU-R BS.1770, with gates) of a mono signal that plays on both channels, in LUFS."""
    n = len(x) + RATE; z = np.exp(-2j * np.pi * np.arange(n // 2 + 1) / n); H = lambda b, a: (b[0] + b[1] * z + b[2] * z * z) / (1 + a[0] * z + a[1] * z * z)
    y = np.fft.irfft(np.fft.rfft(x, n) * H((1.53512485958697, -2.69169618940638, 1.19839281085285), (-1.69065929318241, .73248077421585)) * H((1, -2, 1), (-1.99004745483398, .99007225036621)), n)[:max(len(x), RATE * 2 // 5)]
    s = np.concatenate([[0], np.cumsum(y * y)]); k = np.arange(0, len(y) - RATE * 2 // 5 + 1, RATE // 10); p = 2 * (s[k + RATE * 2 // 5] - s[k]) / (RATE * 2 // 5); L = lambda e: -.691 + 10 * math.log10(max(e, 1e-12))
    p = p[p > 10 ** ((-70 + .691) / 10)]; return L(p[p > p.mean() / 10].mean()) if len(p) else -120.0

def limit(x, top):
    """Turn down single peaks (also between the samples, 4 times oversampled) so softly that nothing clicks: 5 ms before and after."""
    n, w = len(x), RATE // 200; F = np.fft.rfft(x); F = np.concatenate([F, np.zeros(2 * n + 1 - len(F))]); p = np.abs(np.fft.irfft(F, 4 * n) * 4).reshape(n, 4).max(1)
    if p.max() <= top: return x
    g = np.pad(np.minimum(1, top / np.maximum(p, 1e-9)), 2 * w, constant_values=1); g = np.lib.stride_tricks.sliding_window_view(g, 2 * w + 1).min(1); h = np.hanning(2 * w + 3)[1:-1]; return x * np.convolve(g, h / h.sum(), "valid")

def level(x, top):
    """One line at the common loudness, peaks below `top` (dBTP)."""
    y, gain = limit(x, 10 ** (top / 20)), 0.0
    for _ in range(8):
        d = LUFS - loudness(y)
        if abs(d) < .05: break
        gain += d; y = limit(x * 10 ** (gain / 20), 10 ** (top / 20))
    return y

# ---------------------------------------------------------- video
def packets(path): return [r for r in run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-c", "copy", "-f", "framehash", "-hash", "sha256", "-"]).stdout.decode().splitlines() if r and (r[0] != "#" or r.startswith("#tb"))]
def streams(path): return json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)

def faststart(path):
    """True if the index stands before the picture data."""
    with open(path, "rb") as f:
        while len(h := f.read(8)) == 8:
            n, k = int.from_bytes(h[:4]), h[4:]
            if k in (b"moov", b"mdat"): return k == b"moov"
            if n == 1: n = int.from_bytes(f.read(8)); f.seek(n - 16, 1)
            elif n < 8: return False
            else: f.seek(n - 8, 1)
    return False

def verify(video, out, L, track, dur, l):
    """Everything that can be measured on the finished file. Returns (errors, loudness, true peak)."""
    E = []; S = streams(out)["streams"]; kinds = [s["codec_type"] for s in S]
    if kinds != ["video", "audio"]: return [f"streams are {kinds}"], 0, 0
    if packets(video) != packets(out): E.append("the video stream was changed")
    for s in S:
        if abs(float(s["duration"]) - dur) > .03 or abs(float(s.get("start_time", 0))) > .001: E.append(f"{s['codec_type']} runs from {s.get('start_time')} for {s['duration']} s instead of {dur:.3f} s")
    A = S[1]
    if (A["codec_name"], A["sample_rate"], A["channels"], A.get("tags", {}).get("language")) != ("aac", str(RATE), 2, LANGS[l]): E.append("the audio stream has the wrong format or language")
    if not faststart(out): E.append("the index is not at the start of the file")
    y = decode(out, ("-af", "pan=mono|c0=.5*c0+.5*c1")); y = np.pad(y, (0, max(0, len(track) - len(y))))[:len(track)]; busy = np.zeros(len(track), bool)
    for o in L:
        p, q = o["at"], o["at"] + len(o["clip"]); busy[max(p - 1200, 0):q + 1200] = True; b = p + round((o["lead"] + o["dur"]) * RATE)
        for name, i, j in (("line", p, q), ("start of the line", p, p + RATE // 4), ("end of the line", b - RATE // 4, b)):
            u, v = track[max(i, 0):j], y[max(i, 0):j]
            if u @ v < .95 * math.sqrt((u @ u) * (v @ v)) or not .8 < math.sqrt((v @ v) / max(u @ u, 1e-12)) < 1.25: E.append(f"{o['id']}: the {name} is not in the video as it should be")
    if np.abs(y[~busy]).max(initial=0) > .003: E.append("there is sound between the lines")
    t = run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-map", "0:a:0", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]).stderr.decode(errors="replace"); t = t[t.rindex("Summary:"):]
    return E, float(re.search(r"\bI:\s*(-?[\d.]+|-inf)", t)[1]), float(re.search(r"Peak:\s*(-?[\d.]+|-inf)", t)[1])

def mix(a):
    l = pick_one(a.lang, a.video, a.out); film, L, bad = fitted(a.narration, a.dir, l, quiet=True); stop(bad)
    if os.path.exists(a.out) and os.path.samefile(a.video, a.out): sys.exit("OUT must be another file than VIDEO")
    v = [s for s in streams(a.video)["streams"] if s["codec_type"] == "video"]
    if not v or not v[0].get("duration"): sys.exit("VIDEO has no picture or does not state its length, use an mp4 file")
    dur = float(v[0]["duration"]); total = round(dur * RATE); os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); part = a.out + ".part.mp4"; top = PEAK - 1.0
    if film not in os.path.basename(a.video): print(f"warning: these are the lines of {film}, but the video is called {os.path.basename(a.video)}")
    for o in L: o["at"] = round((o["start"] - o["lead"]) * RATE); o["raw"] = o["clip"]
    for p, q in zip(L, L[1:]):
        if p["at"] + len(p["clip"]) > q["at"]: bad.append(f"{p['id']} runs into {q['id']}")
    if L[0]["at"] < 0 or L[-1]["at"] + len(L[-1]["clip"]) > total: bad.append(f"a line lies outside the {dur:.1f} s of the video")
    stop(bad)
    try:
        for _ in range(3):                                  # AAC moves the peaks a little, so measure and try again if needed
            track = np.zeros(total)
            for o in L: o["clip"] = level(o["raw"], top); track[o["at"]:o["at"] + len(o["clip"])] = o["clip"]
            run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-c:a", "aac", "-b:a", "160k",
                 "-map_metadata", "-1", "-metadata:s:a:0", f"language={LANGS[l]}", "-movflags", "+faststart", part], track.astype(np.float32).tobytes())
            E, I, P = verify(a.video, part, L, track, dur, l)
            if P < PEAK: break
            top -= P - PEAK + .3
        if P >= PEAK: E.append(f"true peak {P} dBTP")
        if abs(I - LUFS) > 1: E.append(f"loudness {I} LUFS")
        stop(E); os.replace(part, a.out)
    finally:
        if os.path.exists(part): os.unlink(part)
    print(f"{a.out}: {len(L)} lines, {dur:.2f} s, {I} LUFS, peak {P} dBTP, video stream unchanged, {os.path.getsize(a.out) / 1e6:.1f} MB")

def parts(text):
    """Split a long text into pieces of at most two subtitle lines, best after a punctuation mark."""
    ok = lambda t: len(wrap(t)) <= 2 and max(map(len, wrap(t))) <= 48; text = " ".join(text.split())
    if ok(text) or " " not in text: return [text]
    w = text.split(); i = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) / len(text) - .5) - (.35 if w[i - 1][-1] in ".?!:;" else .1 if w[i - 1][-1] == "," else 0)); return parts(" ".join(w[:i])) + parts(" ".join(w[i:]))

def srt(a):
    l = pick_one(a.lang, a.out); _, L, bad = fitted(a.narration, a.dir, l, quiet=True); stop(bad); out = []
    stamp = lambda t: "{:02d}:{:02d}:{:02d},{:03d}".format(*(lambda ms: (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000))(round(t * 1000)))
    for o in L:
        P = parts(o["text"]); k = sum(map(len, P)); t = o["start"]; last = min(o["end"], t + o["dur"] + 1)      # the last subtitle of a line may stay up to 1 s longer
        for j, p in enumerate(P, 1): u = t + o["dur"] * len(p) / k if j < len(P) else last; out.append(f"{len(out) + 1}\n{stamp(t)} --> {stamp(u)}\n" + "\n".join(wrap(p)) + "\n"); t = u
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); open(a.out, "w", encoding="utf-8").write("\n".join(out)); print(f"{a.out}: {len(out)} subtitles")

# ---------------------------------------------------------- command line
def pick(lang): return list(LANGS) if lang == "all" else [lang]
def pick_one(lang, *files):
    """The language of a video: from --lang or from names such as tesla-valve.en.mp4. They must agree, the captions are part of the picture."""
    found = {m for f in files for m in re.findall(r"\.(%s)\." % "|".join(LANGS), os.path.basename(f))} | ({lang} if lang else set())
    if len(found) != 1: sys.exit(f"the language is not clear ({', '.join(sorted(found)) or 'none found'}), use --lang and matching file names")
    return found.pop()

ENV_KEY = ""
def main():
    global ENV_KEY
    ENV_KEY = os.environ.pop("VOICE_API_KEY", "").strip(); getattr(os, "nice", int)(10)         # ffmpeg and say must not inherit the key
    if any(re.match(r"sk-[\w-]{16,}", x) for x in sys.argv): sys.exit("never write the API key into a command, it would stay in the history of the shell")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="do", required=True)
    for name, fn in (("speak", speak), ("demo", demo), ("fit", fit), ("mix", mix), ("srt", srt)):
        p = sub.add_parser(name); p.set_defaults(fn=fn); p.add_argument("narration")
        if name in ("speak", "demo"): p.add_argument("--out", required=True); p.add_argument("--voice"); p.add_argument("--lines")
        else: p.add_argument("dir")
        if name in ("mix", "srt"): p.add_argument("--lang", choices=list(LANGS))
        else: p.add_argument("--lang", choices=[*LANGS, "all"], default="all")
        if name == "mix": p.add_argument("video")
        if name in ("mix", "srt"): p.add_argument("out")
        if name == "speak":
            p.add_argument("--model"); p.add_argument("--price", type=float, default=0.0, help="dollars per million bytes of text, for the limit --max-usd"); p.add_argument("--pause", type=float, default=0.0, help="seconds between two requests"); p.add_argument("--reference"); p.add_argument("--transcript"); p.add_argument("--max-usd", type=float, default=1.0)
            p.add_argument("--key-file"); p.add_argument("--force", action="store_true", help="speak again although nothing changed"); p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    try: a.fn(a)
    except KeyboardInterrupt: sys.exit("stopped. Finished lines are saved, the same command goes on from there")
    except OSError as x: sys.exit(f"{x.filename or 'file'}: {x.strerror or type(x).__name__}")
if __name__ == "__main__": main()
