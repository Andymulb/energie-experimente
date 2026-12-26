# Steam engine: storyboard

**The one idea:** The air always comes from the same side. A slider that the engine moves itself sends it above and below the piston in turn. That makes an engine out of breath.

Length 90.0 s, 1920x1080, 30 fps, 2700 frames, then 5 s of credits. The render holds no text. All words are in `strings.json`. Every number about this engine is calculated.

## Traps this film must avoid

1. **"Steam or air sucks the piston."** It always pushes. Arrows stand on the side the air pushes from.
2. **"The air turns the wheel all the time."** At the two ends of the stroke the piston has no lever on the wheel and the slider closes both ways. The heavy wheel carries on.
3. **An engine that looks ready for steam.** This kit runs on breath. The last caption says so, no boiler is shown and the steam shot stands apart from the engine.
4. **A shared mouthpiece.** The last shot shows one for each child.

## Numbers used

Kit frame: x to the right, y to the back (mouthpiece), z up, axle of the wheel at z 0, mm.

| Quantity | Value | Source |
|---|---|---|
| Bore, stroke, connecting rod | 26, 20, 32 mm | `dampfmaschine/checks/engine.py` |
| Slider | 5.3 mm up, 4.7 mm down, its crank sits a quarter turn behind the big crank | `dampfmaschine/checks/motion.py` |
| Which way is open | fresh air above on the way down, below on the way up, both closed at the ends | `dampfmaschine/checks/airways.py` |
| Push on the piston | 2.7 N from above at 50 mbar, without friction | `dampfmaschine/checks/breath.py` |
| Air for one turn | 21 ml | `dampfmaschine/checks/breath.py` |
| Steam against water | 1 cm³ of cool water weighs 1 g and gives 1.67 litres of steam at 100 °C and 1013 hPa, so about 1700 times the room | steam tables: 0.598 kg/m³ |
| Bag under the book | 20 mbar on 15 x 20 cm gives 60 N, like 6 kg | `dampfmaschine/checks/breath.py` |

## Look

Same studio and materials as the other films (`animations/lib/blender_common.py`).

| Thing | Colour |
|---|---|
| Cylinder, cover, bottom | white, cut faces teal |
| Piston, piston rod, connecting rod | yellow |
| Slider, valve rod, valve crank | violet |
| Wheel, foot / frame, chimney / mouthpiece | teal / graphite / green |
| Fresh air / used air | blue / grey |
| **Forces, always and only** | crimson |

The lowest 200 px stay calm for captions, the title area is x 120 to 1060, y 100 to 360 px. Flow is shown by moving dots, never by arrows.

## Clock

`motion.py` drives everything from one angle. 0 to 8.6 s real time, 9 rad/s. Slow motion to 50.0 s with 6.3 s for one stroke, about 18 times slower. From 50.0 s one stroke takes 2.0 s, about 6 times slower. From 57.0 to 61.6 s the film is paused with the piston at the top, then it goes on about 5 times slower. A label names each of these.

## Shots

| Shot | Time | Picture | Text |
|---|---|---|---|
| S1 | 0 to 8.6 | Whole engine from the side. Breath flows in, the wheel starts to turn, used air leaves the chimney | title |
| S2 | to 17.8 | Slow push in. A cut opens the engine from the side from 11.6 to 14.2 s | c02, c03 |
| S3 | to 36.7 | Cut from the side, still camera. One stroke down, one up, one down. Then a little higher for the chimney | c04 to c06 |
| S4 | to 50.0 | Close to the slider, then round to the back where the second crank turns | c07, c08 |
| S5 | to 55.3 | Cut from the front, whole engine: piston, connecting rod, crank | c09 |
| S6 | to 66.8 | The engine stops at the top. Then the wheel carries on, the steel nuts shine a little | c10, c11 |
| S7 | to 74.4 | A cube of water, 1 cm. A cube of steam grows to 11.9 cm. Lines on the table every 10 mm | c12 |
| S8 | to 81.2 | A book on a freezer bag, a straw, breath. The bag fills and lifts the book | c13 |
| S9 | to 90.0 | Whole engine at speed, four mouthpieces in front | c14, credits |

## Check list

- Piston, slider and air belong together in every frame: fresh air above only while the piston goes down.
- The slider covers both openings when the piston turns round.
- The wheel turns counterclockwise seen from the wheel side.
- Labels never cover the point they name.
