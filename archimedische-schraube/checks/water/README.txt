Particle simulation of the pump (Taichi, runs on the graphics chip; about 15 minutes per run on an M4 Pro).
1  ../uvp.sh grids.py DIR/Becken.w.stl DIR/Schraube.w.stl g.npz
2  ../gpu.sh pump_sph.py g.npz coarse 3 2.2 28 --dx=1.0            whole pump from rest, 3 turns per second, water 28 mm deep
3  ../gpu.sh pump_sph.py g.npz fine 3 1.1 28 --start=coarse/p0110.npy --phi0=ANGLE --dx=0.5 --refine=2 --smin=12 --kw=3 --alpha=0.03 --snap=0.02 --settle=0.05
   (ANGLE = -2 pi x "turn" of that moment in coarse/log.json; only the water in the screw is taken over, in finer particles)
4  ../gpu.sh losses.py fine                                         water over the walls per turn, share that reaches the brook
5  ../gpu.sh trace.py fine                                          follows every poured particle: brook, or back into the basin and on which way
