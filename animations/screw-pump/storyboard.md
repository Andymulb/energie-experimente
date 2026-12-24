# Screw pump: storyboard

**The one idea:** The screw only turns on the spot. What moves up is the lowest point of each turn. The water keeps sliding back to that lowest point: it slides down along the turning wall and still goes up in the room.

Length 90.0 s, 1920x1080, 30 fps, 2700 frames, silent. The render holds no text, all words are in `strings.json`. Every number about the kit is calculated.

## Wrong explanations this film must avoid

1. **"The screw pushes the water up like a drill" or "sucks it up".** Nothing is squeezed or sucked. The pockets are open to the air and only gravity holds the water in them.
2. **"The water turns round with the screw."** It does not. The wall slides past under the water. A pocket travels in a straight line along the axis and never goes over the top.
3. **"It is flung up by fast turning."** It works at any slow speed. Fast turning makes it worse per turn.
4. **"The screw gives energy for free."** Every pocket is weight that is lifted. The hand pays for it.
5. **"The whole screw moves up like a conveyor belt."** This can come from our own cut view: in the plane y = 0 the cut faces of the trough move up together with the water. So the crank and shaft stay uncut in every cut view and are seen to turn, and black dots stick to the wall (see "Cut view").
6. "Sliding down" is meant against the turning wall, not against the room. In the room the water rises. Galileo describes it like this in *Le mecaniche*: "l'acqua ascende nella vite discendendo continuamente" (the water climbs in the screw while continually descending). https://it.wikisource.org/wiki/Le_mecaniche/Della_coclea_d%27Archimede_per_levar_l%27acqua

## Numbers used

| Quantity | Value | Source or derivation |
|---|---|---|
| Full pocket = water per turn | 6.67 ml (6.62 to 6.73), calculated | `archimedische-schraube/checks/results.txt`, "water per turn". The film says "up to 6.7 ml": while pumping from MAX the basin sinks to 24.2 mm and a pocket then holds 6.1 ml |
| Lead, inclination | 36 mm, 35 degrees | `archimedische-schraube/build.py`, parameters |
| Way of a pocket per turn | 36 mm along the axis, 20.6 mm up, 29.5 mm sideways | 36 sin 35, 36 cos 35. Pure geometry, exact |
| Water surface in a pocket | flat, depth 13.6 mm | recomputed for this storyboard with the code below, agrees with `checks/pump.py` (13.6 to 13.7) |
| Pocket at 35 / 40 / 45 / 50 / 55 degrees | 6.65 / 4.68 / 2.86 / 1.45 / 0.50 ml, calculated | code below. `checks/pump.py` on the real mesh with `--theta` gives 6.69 at 35, 2.75 to 2.98 at 45, 0.57 to 0.61 at 55 (depends on the grid). On screen rounded: 6.7, 3, 0.5 |
| Flatter than 35 degrees | 5.8 ml at 30, 5.0 at 25 | same code. Here the lip overflows first. So "flatter is always better" is wrong for this kit, the film only speaks about too steep |
| Lift in the screw | 45.5 mm, from water level 26.9 to 72.4 mm | pocket forms at root position 16.7 mm, starts to pour at 96 mm, difference x sin 35. 72.4 is the pour height at 240 degrees in `results.txt` |
| Work per turn | 3.0 mJ | 0.00667 kg x 9.81 m/s2 x 0.0455 m |
| Weight of one pocket, ideal push at the crank | 0.065 N, 0.026 N | m g; work / (2 pi x 18 mm). The push is the one for the running pump: about 2.2 pockets are on their way at the same time, one arrives per turn. Without friction. In the real kit bearing friction decides (`docs/research/physics-schraube.md`) |
| Share of poured water that reaches the brook | 81 % at 1 turn/s, 65 % at 2, 64 % at 3, simulated | `results.txt`, "water simulation". So per second still more arrives: 5.4, 8.7, 12.8 ml/s for full pockets |
| Fields watered by screws for over 2000 years | Nile Delta, 1st century BC | Diodorus Siculus 1.34.2 (he names Archimedes as inventor), text at https://math.nyu.edu/Archimedes/Screw/SourcesScrew.html. Who invented it is disputed, so the film names no inventor and claims no first date |
| Screws as power plants | in use since the 1990s | YoosefDoost and Lubitz 2020, https://www.mdpi.com/2071-1050/12/18/7352/htm: also driven by flowing water, as generators |
| Hose around a pipe lifts water | well-known home experiment | https://www.scientificamerican.com/article/lift-water-with-an-archimedes-screw/: pipe at least 25 mm, clear hose at least 6 mm, lower end dips in and out |

## Geometry

Sizes and transforms below were measured on the STL files and checked in a Blender test render. World frame = basin frame of the design: millimetres, inner floor z = 0, screw axis in the plane y = 0, rising 35 degrees towards +x, crank at +x, back wall with the brook at +y.

| File in `archimedische-schraube/stl/` | Bounding box in the file | Transform to the world frame |
|---|---|---|
| `Becken.stl` (108k triangles) | x -90.57 to 80.85, y -37.79 to 36.41, z 0 to 101.71 | move by (65.966, 3.188, -1.2) |
| `Schraube.stl` (314k triangles, stands upright, crank at +x) | x -23.81 to 23.06, y -24.15 to 22.85, z 0 to 196.13 | 1. move by (0.8074, 0.1534, -7) so that the axis is z and the trough starts at z = 0; 2. turn by **-phi** about z; 3. turn by +55 degrees about y; 4. move by (0, 0, 14.6) |

- `phi` is the crank angle in degrees. It grows in the lifting direction, which is clockwise seen from the crank. At phi = 0 the crank points down. The screw is right-handed.
- Unit vectors: axis `AX = (cos 35, 0, sin 35)`, straight below the axis `DN = (sin 35, 0, -cos 35)`, axis start `A0 = (0, 0, 14.6)`.
- **Root position** of turn k straight below the axis: `sr = 36 k + phi / 10` mm along the axis. The trough ends, cut flat, at 126 mm. Core radius 11, inner wall radius 21.74, outer radius 23.
- Basin inside: x -20 to 120.2, y -30 to 35, corner radius 20, rim z 40 at the low end. Water level while running **26.9 mm** (MIN 22, MAX 28). The basin level is held constant.
- Brook along the back wall, from about (100, 30, 41.5) to (25, 30, 34), 4.4 mm deep at one turn per second. Bowl floor under the pour points at z 48 to 54.

## The computed water (this is the heart of the film)

**Exact kinematics.** Turning a helix by phi is the same as pushing it along its axis by 36 phi / 360. So in a trough that goes on in both directions the shape of the water does not change at all: **one mesh per inclination, moved along the axis, never rotated.** Position of the pocket of turn k: `A0 + AX * sr`. Only the pouring at the top needs more meshes.

**Shape.** At angle b around the axis (0 = straight down, +90 = towards the back wall) the trough section is always the same outline, shifted by 36 b / 360. The height of a point is `s sin(35) - r cos(b) cos(35)`. The surface level W is the lower one of two overflow heights: the crest over which water runs back round the core into the lower turn, and the lowest point of the lip. At 35 degrees both are almost equal (2.71 and 2.78 mm above the root point), that is why this kit has 35 degrees. The pocket reaches from b = -159 to +69 degrees, its deepest place is at b = -11.

This code was run and gives the volumes in the table above. It may be used as it is (`uv`, python 3.13, numpy 2.5.5, trimesh 5.2.6, manifold3d 4.0.0, shapely 2.2.0, mapbox_earcut 2.1.0, networkx 3.7, scipy 1.18.1). Run it outside Blender and store the meshes as `.npz`.

```python
import math, numpy as np, trimesh, manifold3d as m3, mapbox_earcut as ec
from shapely.geometry import Polygon
KIT = dict(lead=36., tip=(17.185, 28.967, .63))
def kit_section():
    t = np.radians(np.linspace(180, 315, 14)); s0 = 1.782+2+2*math.sqrt(2)               # fillet r 2 between core and 45 deg floor
    return [(13+2*math.cos(a), s0+2*math.sin(a)) for a in t]+[(21.74, 12.522), (21.74, 23.522), (16.74, 28.522), (16.74, 41.74), (11, 36)]
def level(sec, lead, tilt, tip=None):
    """full pocket: level W and wet range of angles b (0 = straight down). W is the lower one of crest towards the lower turn and lowest point of the lip"""
    P = np.array(sec); th = math.radians(tilt); B = np.radians(np.arange(-300, 301, .5)); s0 = lead*B/(2*math.pi)
    floor = np.array([((P[:, 1]+s)*math.sin(th)-P[:, 0]*math.cos(b)*math.cos(th)).min() for b, s in zip(B, s0)])
    i = int(np.argmin(np.where(abs(B) < 2.2, floor, 1e9))); j = i
    while j and floor[j-1] >= floor[j]: j -= 1
    k = i
    while k < len(B)-1 and floor[k] < floor[j]: k += 1
    W = floor[j]
    if tip: W = min(W, ((tip[1]+s0[j:k])*math.sin(th)-tip[0]*np.cos(B[j:k])*math.cos(th)).min()+tip[2])
    return W, B[j], B[k]
def pocket(sec, lead, tilt, W=None, tip=None, gap=0., end=None):
    """solid of the water in one pocket. Origin: point of the axis where the trough root is straight below (b = 0). gap: distance to the walls"""
    W0, b0, b1 = level(sec, lead, tilt, tip); W = W0 if W is None else W; th = math.radians(tilt)
    ax, dn, y = np.array([math.cos(th), 0, math.sin(th)]), np.array([math.sin(th), 0, -math.cos(th)]), np.array([0, 1., 0])
    q = np.array(Polygon(sec).buffer(-gap).exterior.coords)[:-1]; n = len(q); B = np.arange(b0, b1+.1, math.radians(2)); m = len(B)
    V = np.array([ax*(s+lead*b/(2*math.pi))+r*(math.cos(b)*dn+math.sin(b)*y) for b in B for r, s in q])
    F = [f for i in range(m-1) for a in range(n) for c in [(a+1) % n] for f in ([i*n+a, i*n+c, i*n+n+c], [i*n+a, i*n+n+c, i*n+n+a])]
    t = ec.triangulate_float64(q, np.array([n], np.uint32)).reshape(-1, 3); T = trimesh.Trimesh(V, np.vstack([F, t[:, ::-1], t+(m-1)*n]), process=False); trimesh.repair.fix_normals(T)
    M = m3.Manifold(m3.Mesh(T.vertices.astype(np.float32), T.faces.astype(np.uint32))).trim_by_plane([0, 0, -1.], -W)
    if end is not None: M = M.trim_by_plane(list(-ax), -end)                               # trough cut off flat, measured from the origin of the pocket
    return max(M.decompose(), key=lambda p: p.volume()), W
if __name__ == "__main__":
    for d in range(35, 56, 5): M, W = pocket(kit_section(), 36, d, tip=KIT["tip"]); print(d, "deg  %.2f ml  W %.2f" % (M.volume()/1000, W))
    a = np.linspace(0, 2*math.pi, 33)[:-1]; tube = [(22+3.8*math.cos(x), 3.8*math.sin(x)) for x in a]
    M, W = pocket(tube, 24, 35); print("hose %.2f ml W %.2f"%(M.volume()/1000, W), [round(math.degrees(x)) for x in level(tube,24,35)[1:]], "section full", 45.4*2*math.pi*22/1000)
    big = [(540, 0), (1000, 0), (1000, 660), (540, 660)]; M, W = pocket(big, 2000, 30); print("big %.0f l"%(M.volume()/1e6), W, [round(math.degrees(x)) for x in level(big,2000,30)[1:]])
```

Section and lead for the three screws: kit `kit_section(), 36, 35, tip=KIT["tip"]`; hose and big screw see the last lines of the code. `gap` = 0.2 mm for the meshes that are rendered, otherwise water and wall flicker in the same plane. Volumes are always taken with gap 0.

**When a pocket exists.** `sr` from 16.7 to 96 mm: full mesh, rigid. Below 16.7 mm the trough is still joined to the basin and its water has the basin level: the flat basin surface at 26.9 mm runs through the screw and shows it by itself. At 16.7 mm the crest leaves the water, so the pocket mesh can be switched on without a jump.

**Pouring.** `sr` from 96 to 111 mm, with `end = 126 - sr` and world level Z of the surface: 240 degrees 72.4, 255: 72.2, 270: 71.3, 285: 69.9, 300 to 390: 69.1 mm (`results.txt`, pour heights). Pass `W = Z - 14.6 - sr sin 35`. Resulting volumes 6.65, 5.92, 4.69, 3.19, 2.18, 1.68 (315), 1.24 (330), 0.86, 0.54, 0.29, 0.11 ml against 6.68, 5.92, 4.70, 3.21, 2.17, 1.68, 1.21, 0.83, 0.60, 0.28, 0.10 in `results.txt`. (`phi` runs from 240 to 390 while `sr = 72 + phi / 10`.) Make one mesh per 3 degrees and switch between them.

**Cut view.** Cut plane y = 0, everything with y < 0 is removed, camera from the front. **Crank and shaft (along the axis more than 127 mm from the start of the trough) are never cut**: split the screw mesh there once with `clip(..., capped=False)`, move the upper part as a rigid object, cut only the lower part. The basin and its bearing are cut, so the turning shaft lies in the open half of the bearing. The plane stays in the room while the screw turns, so the lower part must be cut anew for every frame: in the coordinates of the screw after step 1 the normal of the removed side is `(sin phi, -cos phi, 0)`, distance 0. `clip()` in `animations/lib/blender_common.py` does this with real cut faces, `cut()` does not (its normal is constant). Tested with the full STL: 0.07 s for the cut, 0.06 s to fill the mesh, about 0.8 to 1.2 s per frame at half size, so no simplified mesh is needed. The water half is cut once and then only moved, because the cut plane contains the direction of travel. **What the cut hides:** the wall rises at the front (y < 0, b negative) and goes down at the back (y > 0). A pocket reaches from b = -159 to +69, so 65 % of its water is in the front half that is cut away. The cut view is right for flat surfaces, separate pockets and heights, but it cannot show the wall lifting the water. That is why S4b is not cut.

**Wall dots.** Black, radius 1.2 mm, on the outer wall at radius 23, every 30 degrees of screw angle a, at `s = 36 (k + a / 360) + 18` mm along the axis (middle of the wall band, which reaches from 12.5 to 23.5 mm above the trough root), only from 20 mm on: further down the trough has no wall yet. They turn with the screw. In cut views only dots with y > 0 are shown.

## Simulations to run before rendering

| Id | What | Input | Output |
|---|---|---|---|
| A | Pocket meshes, whole and cut half | code above, 35 to 55 degrees in steps of 0.5 | `pocket_TILT.npz`, volumes printed |
| B | Pour meshes, whole and cut half | table above, phi 240 to 390 in steps of 3 | 51 meshes, volumes printed |
| C | Pour drops, exact throw | rate = volume lost per frame in B; start at the pour points of `results.txt` (x 110.6 to 115.5, y -4 to +8, z 72.4 to 69.1), start speed 0.15 m/s along +x, g = 9.81 m/s2 | particles until the bowl (about 20 mm fall, 0.06 s), then along the bowl and the brook at 0.35 m/s. 1 particle = 0.01 ml |
| D | Splash back | in S7 a share of the drops of C leaves the bowl over its inner edge (x about 104) and falls into the basin: 19 % at 1 turn/s, 35 % at 2 turns/s | same particle file. Share is simulated, the single paths are drawn |
| E | Water running back | S6: volume lost by each pocket between two tilt steps; path from the crest (b at the lower end of the wet range) along the trough floor down to the next pocket | film of water 1 mm thick on the trough floor plus particles, 0.2 m/s |
| F | Slip of water and wall | S4 close-up: the wall dots, 120 tracers in the water | wall dots turn with the screw. Tracers: near the front wall they are dragged upwards for a short way, then they slide back down at the surface. Closed loops, drawn, no measured speeds |
| G | Hose and big screw | code above, last lines: hose 4.1 ml per turn at 35 degrees; big screw 2 m across, core 1.08 m, lead 2 m, 3 flights, 30 degrees | one mesh each |

No fluid solver is needed anywhere.

## Look

Use `animations/lib` (studio, palette, camera). Screw `PLASTIC["yellow"]`, basin `PLASTIC["white"]`, water `WATER`. The kit pictures show an orange screw, but orange means heat in these films. Forces only in `FORCE`. Movement arrows and measuring marks in `graphite`, thin and flat, so nobody reads them as forces. Dot on the screw: black, radius 2.5 mm. Ball: violet, radius 2.9 mm, its line white (a white ball is hard to see on the light water). Water in the cut view nearly opaque with a lighter, clearly flat top edge: the horizontal surface is the main message.

Captions sit at the bottom. Keep the lowest 200 px free of important things. No fast flashes.

## Clock

`phi(t)` in degrees:

| Time | phi | Speed |
|---|---|---|
| 0.0 to 18.5 | 180 + 86 (t - 9.5) | 0.24 turns/s |
| 18.5 to 29.3 | stands still at 954 (= 234, pockets at 23.4, 59.4 and 95.4 mm) | 0 |
| 29.3 to 35.3 | 954 to 1314, exactly one turn, soft start and end | 0.17 turns/s |
| 35.3 to 41.6 | 1314 to 1440 | 0.06 turns/s |
| 41.6 to 46.6 | 1440 to 1740, soft start | 0.17 turns/s |
| 46.6 to 51.2 | 200 + 90 (t - 46.6) | 0.25 turns/s |
| 51.2 to 58.0 | stands still at 180 (pockets at 18, 54 and 90 mm) | 0 |
| 58.0 to 61.0 | from 180, 360 per second | 1 turn/s |
| 61.0 to 64.3 | goes on with 720 per second, change within 0.3 s | 2 turns/s |
| 64.3 to 70.6 | 170 + 125 (t - 64.3), ends at 957 | 0.35 turns/s |

## Shots

Camera: azimuth and elevation as in the library (-90 is the front, looking along +y), width of the view at the target. Values marked (tested) were tried in a test render.

### S1, 0.0 to 9.5: water goes up here
- **Idea:** a small wonder. Water comes out at the top.
- **Picture:** the whole kit on a bright table. The crank turns, water shines in the turns of the screw, pours at the top and runs back along the brook.
- **Camera:** azimuth -75 to -60, elevation 35, target (62, 0, 50), width 240 mm, slow move in. At -60 / 35 water is visible in three pockets (tested).
- **Text:** title and subtitle 0.0 to 4.35, then c01.
- **Physics:** meshes A and B, drops C.

### S2, 9.5 to 18.5: the dot and the ball
- **Idea:** the screw does not go up. The water does.
- **Picture:** a black dot sticks to the outer wall of the trough. It draws a thin ring: always the same circle. A violet ball floats in one pocket and draws a straight, rising line.
- **Camera:** azimuth -60, elevation 35, target (55, 0, 45), width 190 mm, still. The basin front wall fades to 25 %.
- **Dot:** fixed to the screw at 72 mm along the axis, radius 23, screw angle 180 (away from the crank). In the room: `A0 + 72 AX - 23 (cos(phi) DN - sin(phi) Y)`. So it starts at the bottom and comes up at the front while its caption is on. (At 54 mm and angle 0 it would be hidden for the first half of the caption.) The ring is this circle, on the hidden side dotted.
- **Ball:** centre `A0 + AX sr + (24, -10, 4.5)`, with `sr = phi / 10`, so 18.0 mm at 9.5 s and 95.4 mm at 18.5 s. The pocket has 3.04 mm of free space around this place, so the radius is 2.9 mm. From this camera 87 % of the ball are visible at every crank angle (checked with rays against the mesh). The deeper place (22, -11, 3.2) shows only 40 %.
- **Text:** c02, c03.
- **Physics:** helix kinematics, 36 mm along the axis per turn.

### S3, 18.5 to 29.3: cut open
- **Idea:** separate pockets, each with its own flat surface.
- **Picture:** the screw stands still. A cut runs through screw and basin and takes the front half away (18.5 to 20.0). Three blue pockets lie under the core like water in three cups on a stair. At 20.5 to 23.5 a thin graphite line draws the level of each pocket, all lines are parallel to the basin surface. From 24.2 a small marker shows the lowest point of each pocket.
- **Camera:** moves during the cut to azimuth -90, elevation 8, target (62, 0, 45), width 235 mm (tested), then still.
- **Text:** c04, c05, l01.
- **Physics:** W from crest and lip, see above. In the cut plane the lowest point is on the floor of the trough at its outer corner.

### S4, 29.3 to 46.6: the lowest point moves up
- **a) 29.3 to 35.3, one turn.** The markers and the water move along the axis, and the cut faces of the trough move with them. The uncut crank and the wall dots show that the screw itself only turns. After the turn a ghost outline of the start shows the step: height bracket of 20.6 mm between the old and the new surface. Same camera as S3. **Text:** c06, l02.
- **b) 35.3 to 41.6, close-up, not cut.** Hard cut to the whole screw without the basin. The part below 127 mm is clear (`petg("#FFD75E", .12, .8)`), the water is seen through the wall, `water(inner=.75)`, whole pockets. The wall dots at the front rise out of the water, the water does not go with them, it slides back (F). The flat surface stays flat. Camera: azimuth -75, elevation 14, lens 55, distance 160 mm, target on the axis at the middle pocket, `A0 + AX sr`, travelling with it (sr 59.4 at 35.3 s). Tested as a still with the camera at rest: dots, water and flat surface are easy to see. **Text:** c07.
- **c) 41.6 to 46.6, the whole again.** Hard cut back to the view of S3. Several pockets climb, the first question is answered. **Text:** c08.
- **Physics:** the wall moves with 2 pi r n past the water, gravity brings the water back to the lowest place. A pocket keeps its volume because all pockets move together.

### S5, 46.6 to 51.2: pouring out
- **Idea:** one pocket per turn arrives.
- **Picture:** the top pocket reaches the end of the trough, gets smaller and pours into the bowl. The water runs down the brook along the back wall.
- **Camera:** cut view, azimuth -90, elevation 12, target (100, 0, 60), width 105 mm.
- **Text:** c09, l03.
- **Physics:** B and C. First pour from 47.05 to 48.7 s.

### S6, 51.2 to 58.0: too steep
- **Idea:** the tilt decides how much a pocket can hold.
- **Picture:** screw alone, cut open, no basin, on a neutral stand line. It tilts about A0. The pockets shrink, the surplus runs back round the core and from pocket to pocket down. Below the lowest pocket it drips off the end of the screw and fades out. An angle arc shows the tilt.
- **Tilt:** 35 until 53.3, to 45 at 53.8, hold until 55.7, to 55 at 56.1, hold until 58.0.
- **Camera:** azimuth -90, elevation 8, width 250 mm, still, whole screw stays in the picture at 55 degrees.
- **Text:** c10, l04, l05, l06 at the angle arc, l07 as a note in the corner.
- **Physics:** A and E. Beyond 36 degrees the crest at the core is the lower overflow, not the lip. This is a thought experiment: the real kit is fixed at 35 degrees.

### S7, 58.0 to 64.3: faster
- **Idea:** more turns bring more water, but more misses the brook.
- **Picture:** same view as S5 but wider. First 1 turn per second, then 2. Drops jump over the inner edge of the bowl and fall back into the basin, clearly more at 2 turns per second. The brook gets fuller too.
- **Camera:** azimuth -90, elevation 12, target (85, 0, 50), width 150 mm.
- **Text:** c11.
- **Physics:** D. The pocket shape stays the static one (see "Simplified").

### S8, 64.3 to 70.6: who does the work
- **Idea:** lifting weight costs energy and it comes from the hand.
- **Picture:** cut view of the whole. One pocket glows a little. Force arrow down at the pocket: weight. Height mark in graphite from the basin surface (26.9) to the pour edge (72.4). Force arrow at the crank handle along its circle: the push. The pocket rises along the whole height mark: it forms at the basin surface just after the start of the shot and reaches the pour edge at its end.
- **Arrows:** weight 26 mm long, push 10.5 mm, true ratio 0.065 N to 0.026 N.
- **Camera:** azimuth -90 exactly, so that every water level is horizontal in the picture, elevation 28, so that the path of the hand opens to an ellipse, target (78, 0, 58), width 312 mm.
- **Text:** c12, l08, l09, l10.
- **Physics:** W = m g h; push x 2 pi x 18 mm = W, without friction.

### S9, 70.6 to 80.9: the big ones
- **Idea:** same trick, old and new, and it also works the other way round.
- **Picture:** one simple model: a screw 2 m across with 3 flights lies in an open concrete trough at 30 degrees between a low canal and a high one, green field beside the high one. 70.6 to 76.0 it lifts water into the field channel. 76.0 to 77.0 it stops and turns the other way: the water pockets now travel down, a small generator box at the top end lights a lamp. The picture shows a screw of today, so the label says "modern pump". Old screws were made of wood and looked different.
- **Camera:** azimuth -55, elevation 25, whole scene, slow turn of 10 degrees.
- **Speed:** 0.4 turns/s, pockets travel 2 m along the axis per turn, up, then down.
- **Text:** c13, c14, l11, l12.
- **Physics:** G. Running down, the weight of the water turns the screw. Lamp brightness follows the speed.

### S10, 80.9 to 90.0: your turn
- **Idea:** build it from things at home.
- **Picture:** a grey pipe, 34 mm across, with a clear hose wound around it (hose 10 mm outside, 7.6 mm inside, 6 turns, lead 24 mm, centre line at radius 22 mm). It lies at 35 degrees, the lower end in a bowl of water, a glass under the upper end. It turns, the lower mouth scoops, blue arcs of water climb through the hose and drip into the glass. At 86.5 it stops in a calm final picture for the credits.
- **Camera:** azimuth -60, elevation 25, width 260 mm, slow move out.
- **Text:** c15, l13, l14, credits 86.6 to 90.0.
- **Physics:** G. Same rule for the turning direction as for the kit (right-handed, clockwise seen from the upper end). Lead must be below 2 pi R / tan 35 = 197 mm, 24 is far below. The first pocket needs 6 turns to the top, so start with a filled hose.

## Anchors for the labels

| Anchor | Point |
|---|---|
| `pocket_mid_lowest` | lowest point of the middle pocket in the cut plane, moves with it |
| `lift_mark` | middle of the 20.6 mm bracket in S4a |
| `pour_point` | upper end of the pouring water in S5 |
| `tilt_angle` | end of the angle arc in S6 |
| `hud_top_right` | corner of the picture, no line: the note "calculated, per pocket" of S6 |
| `weight_arrow`, `hand_arrow` | tips of the two force arrows |
| `height_mark` | middle of the height mark |
| `big_screw_top` | upper bearing of the big screw |
| `hose_top` | third turn of the hose from the top, front side |
| `hose_mouth` | lower open end of the hose at the water surface, a fixed point in the room, not turning with the hose |

`strings.json` has the shape {title, subtitle, captions, labels, credits} with `en` and `de` in each entry. `\n` is a wanted line break. Extra keys: `id`, `duration`, `languages`, `title_time` (0.0 to 4.35 s, title and subtitle together), `credits_time` (86.6 to 90.0 s) and `source` beside numbers and facts. `lib/check_strings.py` and `lib/overlay.py` expect another shape (`cards`, and `text` around the languages), so the file has to be converted first: title with subtitle and credits become the two cards. The texts pass the check of the lib after this conversion, without errors.

## Simplified, and why this is fair

- The water is shown at rest in each pocket. That is the slow limit. Above roughly 100 to 120 turns per minute it would slosh and tilt (estimate in `docs/research/physics-schraube.md`), so at 2 turns per second the drawn pockets are too tidy.
- The basin level is held at 26.9 mm. In the kit it sinks a little and the pockets get about a tenth smaller.
- No surface tension, no water sticking to the wall, no gaps between layers.
- Ball and tracers stay in the middle of their pocket. A real ball would touch the wall now and then.
- Friction is left out of the picture in S8. In this small pump it is larger than the work on the water, so the hand does more work than weight times height.
- Big screw: plain flat flights, no gap leakage. Pump and power plant share one model at 30 degrees. Real power plants often lie flatter, about 22 degrees (YoosefDoost and Lubitz 2020).

## Check list for the finished video

- [ ] Every water surface is horizontal in every frame, also while the screw turns and tilts. Test: all surface points of a pocket have the same z within 0.05 mm.
- [ ] Volumes printed by A and B agree with the tables within 3 % (gap 0).
- [ ] The crank turns clockwise seen from the crank and the pockets go up. In S9 after 76.0 s both are reversed.
- [ ] A pocket moves 36.0 mm along the axis and 20.6 mm up per turn. No pocket ever passes over the core.
- [ ] The dot stays on its circle, the ball on its straight line, the ball never cuts into the screw. The dot is in view when its caption starts.
- [ ] No wall dot floats where the trough has no wall.
- [ ] No water pokes through a wall, no flicker between water and wall, no jump at 16.7 mm or at the start of the pouring.
- [ ] Crank and shaft are never cut and are seen to turn whenever the pump runs. In S4b the wall dots at the front go up.
- [ ] The cut face stays in the plane y = 0 while the screw turns, and it is filled.
- [ ] Water that leaves the pockets in S6 is seen running back. It does not just vanish.
- [ ] In S7 more drops fall back at 2 turns per second than at 1, and the brook still carries more.
- [ ] `FORCE` colour only on the two force arrows of S8 (weight, push). Nothing is orange.
- [ ] Without text the film is still understood: show it to someone without captions.
- [ ] Captions: no comma before "und", at least 1 s plus 1 s per 13 characters, two lines of at most 48 characters, no label covers water that matters.
- [ ] Every number on screen says "calculated" or stands beside the word, and matches the table.
- [ ] No names, addresses or private paths in any file. No other text in the render than the relief marks of the kit (arrow, hand, MIN, MAX if visible).

## Labels have fixed places

`pos` in `strings.json` is the centre of each label box in the 1920x1080 picture. Without it the overlay looks for a free place itself, and this place changes with the frames that exist. After a change of a camera look at the labels of this shot again.
