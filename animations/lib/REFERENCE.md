# Make or change a film

This page is for people who change the picture, the texts or the voice. To translate a film you only need [Add a language](README.md#add-a-language).

[The four steps](#the-four-steps) · [A small scene](#a-small-scene) · [blender_common.py](#blender_commonpy) · [strings.json](#stringsjson) · [Voice](#voice)

## The four steps

```sh
python3 render.py demo/demo.py --out BUILD --percent 50 --frames 0-149:15   # a quick look
python3 render.py demo/demo.py --out BUILD                                  # all frames, 1920x1080
uv run overlay.py demo/strings.json BUILD --sheet 12                        # contact sheet per language, also --still 2.5,4
uv run overlay.py demo/strings.json BUILD                                   # the videos, in BUILD/video/
```

- `render.py` writes `BUILD/anchors.json` first (seconds), then `BUILD/frames100/f_00000.png` and so on. Finished frames are skipped, so start it again after a stop. After a change of the scene use `--force`, or the old frames stay. A warning tells you. `--anchors-only` updates only the anchors. `--chunk 300` restarts Blender every 300 frames. `--blend file.blend` saves the first frame to look at in Blender.
- Only one Blender runs at a time, through the lock `/tmp/anim-blender.lock`. Between two chunks another waiting scene may go first.
- `overlay.py ... --percent 50` works with small frames, for previews.
- Measured on an M-series Mac that was busy with other work: about 1.9 s per frame at 1920x1080 and 32 samples, 1.3 s with 24, so a 90 second video takes about 1.5 hours. A video needs about 1 MB per second, `--crf 20` makes it smaller.
- The exit code is 0 only if everything is there and correct.

## A small scene

```python
import blender_common as bc
from blender_common import Track

ID = "example"
DURATION = 4.5            # seconds, must be a plain number on its own line. Optional: SAMPLES = 32, MOTION_BLUR = 0.5

def build():
    bc.studio(center=(0, 0, 40), size=200, view_az=-60)
    bc.camera([(0, dict(target=(0, 0, 40), az=-80, el=25, dist=450)), (4, dict(az=-40))])
    tank = bc.add("tank", bc.stl("wasserkraftwerk/pruefstand/stl/Speicherbecken.stl"), bc.plastic("teal"))
    bc.cut(tank, (0, -1, 0), Track([(0.5, 60), (2, 0)]), bc.cut_face("teal"))
    bc.arrow("weight", (0, -10, 90), Track([(2, (0, 0, 0)), (3, (0, 0, -40))]))
    bc.anchor("rim", (55, 0, 81.5))
```

```json
{ "id": "example", "duration": 4.5, "languages": ["en", "de"],
  "title": {"en": "Tank", "de": "Becken"}, "title_time": [0, 2],
  "captions": [{"start": 2, "end": 4.5, "en": "Water is heavy.", "de": "Wasser ist schwer."}],
  "labels":   [{"anchor": "rim", "start": 2, "end": 4.5, "en": "Rim", "de": "Rand"}],
  "poster":   {"t": 3} }
```

## blender_common.py

**Units:** millimetres in kit coordinates with z up, degrees, seconds. Blender itself works with 1 unit = 100 mm (`SCALE`), you only notice that if you use `bpy` directly. Frame n shows t = n / 30.

**Everything that moves is a function of time.** Where this list says "animated", give a constant, a `Track` or any function `t -> value`. Never keep a value from the frame before, the frames may be rendered in any order.

| Call | Meaning |
|---|---|
| `Track([(t, value), ...], ease)` | number or tuple over time. `"smooth"` (default) rests at every key, `"flow"` glides through without overshoot, `"linear"` |
| `on_frame(fn)` | your own `fn(t)` for every frame, for anything not covered here |
| `studio(center, size, view_az, floor_z, strength, top, bottom, floor_color)` | light, background and floor. `size` is the size of the subject, `view_az` the main side of the camera. `floor_z=None` leaves the floor out |
| `camera([(t, dict(target, az, el, dist, lens, roll)), ...], ease, lens, fstop)` | orbit camera. az -90 looks from the front along +y, 0 from the right. Left out values keep their last value |

**Geometry** is a `Geo` (numpy, mm) with `.move(x, y, z)`, `.rotate(x, y, z, about)`, `.scale(k)`, `.bounds` and `+`.

| Call | Meaning |
|---|---|
| `stl(path)` | kit part, path from the project folder. The file is only read |
| `box(lo, hi)`, `cylinder(r, z0, z1, center)`, `lathe([(r, z), ...], center=)` | simple solids |
| `tube(path, r_out, r_in)`, `smooth_path(points, step)` | pipe with a real bore |
| `clip(geo, normal, at_mm)`, `corner_cut(...)` | cut geometry yourself, returns `(Geo, index of the first triangle of the cut face)` |
| `underside(geo, X, Y)` | lowest surface over a grid, to press a hull into water |

**Objects**

| Call | Meaning |
|---|---|
| `add(name, geo, mat)` | into the scene, returns the Blender object |
| `cut(obj, normal, at_mm, cut_mat, normal2, at2)` | cutaway with a filled cut face: everything with `normal . x > at_mm` disappears. Animated `at_mm` makes it open. With `normal2` only the wedge beyond both planes. Coordinates of the part, so the cut moves with it |
| `place(obj, loc, rot, scale)`, `parent(child, obj)`, `show(obj, start, end)` | move (animated), attach, switch on and off |
| `arrow(name, base, vec, color, width)` | base and vec animated. The shaft grows, the head keeps its size. Makes the anchors `name_tip`, `name_mid`, `name_base` |
| `flame(name, base, height, size)`, `warm_light(pos, power)` | candle flame, glow around it |
| `animated_mesh(name, verts, faces, mat, start, loop, angle)` | verts: array or `.npy` (frames, n, 3), or a function `t -> (n, 3)`. Faces stay the same |
| `water_block(name, xs, ys, bottom, height)` | block of water with a moving surface, height (len(xs), len(ys)) animated |
| `animated_points(name, points, radius, value, colors, streak, start, loop, detail, mat)` | balls or streaks. points: array or `.npy` (frames, n, 3), NaN hides a point. radius and value (0 to 1, picks the colour): number, (n,) or (frames, n). `streak` is the tail in frames, 0 gives balls |
| `flow_points(path, n, frames, speed, spread, radius)` | makes points that run along a line, returns `(points, radius)` |
| `anchor(name, pos, parent, visible, occluders)` | point for a label, pos animated. `occluders`: objects that can hide it |

Array entries are video frames (30 per second) from `start` on. Before and after, the first and last entry stay.

**Materials:** `plastic(color)`, `cut_face(color)`, `petg()`, `glass()`, `brass()`, `metal()`, `water()`, `steam()`, `glow()`, `flame_mat()`, `arrow_mat()`. Plastic colours by name: white, teal, yellow, graphite, green, coral, sky, violet, or `"#rrggbb"`. Fixed meanings in all videos: `WATER` blue, `HEAT` orange, `FORCE` crimson. Do not use coral beside a force arrow. `animate_input(mat, "Alpha", track)` fades plastic, for `petg`, `water` and `steam` it does not work because their opacity is calculated.

**Good to know**

- Let a cut lie 0.2 to 0.3 mm in front of a water face in the same plane, or the two flicker.
- Put the floor just under the lowest part (`floor_z` 0.2 mm lower).
- `water` and `steam` are free of noise. Steam always lies in front of water. Two water objects one behind the other are not sorted.
- `petg` and `glass` are slightly grainy. Use `SAMPLES = 48` or more for scenes that show them large.
- Water shows balls and streaks inside it. For a longer look into the depth use `water(inner=.15)`.
- Cuts and anchors follow the part, `underside` does not. Move the hull first (`geo.move`), or calculate the height from the moved position.

## strings.json

Times in seconds. Every text has one entry per language, right in the object (`"en": "...", "de": "..."`).

- `duration` must match the scene. `id` is the name of the files (default: the folder), `languages` the list of codes (default: those of the title).
- `title`, `subtitle`, `title_time`: `[start, end]`, default is from 0 to the first caption. `"title_style": "corner"` (default) writes at the top left over the clear picture, keep x 120 to 1060 and y 100 to 360 calm there. `"cover"` writes in the middle over a blurred picture.
- `credits`, `credits_subtitle`, `credits_time`: last card over a blurred picture, default is the last 3.5 s. `credits_hold`: seconds the card stays on the screen longer. The films with texts become longer by that, the textless film does not.
- `voice_note`: note at the bottom left for the first seconds, only shown with `overlay.py ... --voice`, for the films with a spoken voice.
- `cards`: more cards of this kind, `{"start", "end", "title": {...}, "subtitle": {...}, "style": "cover"}`.
- `captions`: bottom of the picture, at most 2 lines of 48 characters. Lines break by themselves, `\n` sets your own break. Keep the lowest 200 px of the picture calm.
- `labels`: `anchor`, at most 2 lines of 28 characters. `chip` puts a coloured dot in front: `"water"`, `"heat"`, `"force"` or `"#rrggbb"`. The place is found by itself: away from captions, other labels and busy parts of the picture, the same in all languages. The box stands still and the line follows the anchor. `"follow": true` moves the box along. `"pos": [x, y]` sets the centre of the box by hand (1920x1080).
- The anchors `hud_top_right` and `hud_top_left` always exist: a label in the corner without a line, for notes such as "slow motion". `hud_top_right_2` stands below the first one.
- `poster`: `t`, optional its own `title` and `subtitle`.
- `source`: write here where a number comes from. Without it you get a warning.

`overlay.py` stops if a text breaks a rule or a label finds no place, and says which one.

Reading time is 13 characters per second plus 1 second. German texts here have no comma before "und".

## Voice

`voice.py` speaks the lines of `<film>/narration.json` and puts them under a finished video. The picture is copied, not encoded again.

```json
{ "id": "tesla-valve", "lines": [
  {"id": "n01", "start": 4.4, "end": 10.6, "en": "About 2 litres flow.", "say_en": "About two liters flow.", "de": "Etwa 2 Liter fließen."}
]}
```

`start` is when the voice begins, `end` the latest time it may stop, in film seconds between 0.5 and 89.0. At least 0.35 s must lie between two lines. `say_en` and `say_de` are only for the pronunciation, the subtitles always show `en` and `de`. Words in square brackets are directions for the voice and are not read out, so they may only stand in `say_`.

```sh
uv run voice.py demo  FILM/narration.json --out DEMO                        # macOS voices, only to test the timing
uv run voice.py speak FILM/narration.json --out DIR --voice en=ID,de=ID --dry-run   # shows texts and bytes, needs no key
uv run voice.py speak FILM/narration.json --out DIR --model NAME --voice en=ID,de=ID
uv run voice.py fit   FILM/narration.json DIR                               # do all lines fit into their windows?
uv run voice.py mix   FILM/narration.json DIR FILM.en.mp4 OUT.en.mp4
uv run voice.py srt   FILM/narration.json DIR OUT.en.srt
```

**Service and key.** `speak` works with any speech service that understands the common request `POST .../audio/speech` with `model`, `input`, `voice` and `response_format` and answers with an mp3. Put its address into the environment variable `VOICE_API` and the key into `VOICE_API_KEY`, or into a line `VOICE_API_KEY=...` of the file named by `--key-file`. Never write the key into a command or into this folder. It only goes into the header of the request, redirects are not followed.

**speak** sends one request per line, only with the text, the voice, the model and the format. It saves `ID.en.n01.mp3` and a `.json` with model, voice and text.

- Before you publish recordings, read the terms of the service. They must allow you to pass the voice on under CC BY 4.0.
- Lines whose text, voice and model did not change are skipped. After a stop just start the same command again. `--force --lines n03` speaks a line once more.
- `--price 15` is the price in dollars per million bytes of text. With it the tool shows the expected cost first and refuses more than `--max-usd` (default 1). `--pause 3` waits 3 seconds between two requests.
- `--reference clip.wav --transcript "..."` imitates the voice of a short recording instead of `--voice`, if the service can do that. The clip is sent to the service, so use only a voice you have permission for.
- After 429, 5xx or a lost connection it tries at most 3 more times and waits as long as the server says, otherwise about 5, 15 and 45 s. If the wait is longer than 2 minutes, it stops and says when to go on. 401, 402 and 403 stop at once.

**fit** cuts the silence at both ends and measures each line. A line that is up to 1.08 times too long is made faster, a longer one is an error. The results lie in `DIR/fit/` to listen to. It warns if a recording ends in the middle of a sound, or is read much faster or slower than the others, because words may then be missing. If most of a line is missing, that is an error. It cannot hear wrong words, so listen to every line. It also says if a film mixes voices or models.

**mix** and **srt** do the same fitting themselves. The language comes from the file names (`.en.` or `.de.`) or from `--lang`. `mix` brings every line to -16 LUFS with peaks below -1.5 dBTP and writes stereo AAC with 160 kbit/s at most. A whole film measures about 0.3 LU less because of the pauses. Before it saves the file it checks: every video packet and its time are unchanged, both streams have the same length, every line is there from start to end, there is no sound in between. In `srt` the start and end of a line are measured, the change between two subtitles inside one line is estimated from the number of letters. The last subtitle of a line stays up to 1 s longer, but never beyond `end`.
