"""reads the STEP files back with OpenCASCADE and compares them with the STL files. usage: step.py (uv run --with build123d --with trimesh)"""
import pathlib, sys, trimesh
from build123d import import_step
h=pathlib.Path(__file__).resolve().parent.parent; bad=0
for n in ("Becken","Speicherbecken","Ablassstutzen 8 mm","Ablassstutzen 6 mm","Stopfen","Füllstutzen","Generatorlager RF-300","Generatorlager 130","Generatorlager Original","Pfosten","Passprobe","Dichtprobe"):
    s=import_step(str(h/'step'/f'{n}.step')); q=s.solids(); v=sum(x.volume for x in q); m=trimesh.load(h/'stl'/f'{n}.stl',force='mesh').volume; ok=len(q)==1 and s.is_valid and abs(v/m-1)<.002; bad+=not ok; print(('ok   ' if ok else 'FAIL ')+f'{n}: {len(q)} solid, valid {s.is_valid}, STEP {v/1000:.3f} cm3, STL {m/1000:.3f} cm3 ({100*(v/m-1):+.3f} %)',flush=True)
print('failed:',bad); sys.exit(bad>0)
