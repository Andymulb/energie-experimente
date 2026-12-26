"""Clock and movement of the engine, shared by sim_air.py and scene.py. Only the standard library and NumPy.
Angle a in radians: 0 = piston at the top, the wheel turns counterclockwise seen from the wheel side. Same formulas as dampfmaschine/checks."""
import math
import numpy as np

PI = math.pi
R, ROD, ECC, VROD = 10.0, 32.0, 5.0, 36.0                      # crank, connecting rod, valve crank, valve rod in mm
FAST, HALF = 9.0, 6.3                                          # rad/s in real time (about 1.4 turns per second), seconds for one stroke in slow motion
S2, S3, S4, S5, S6, S7, S8, S9, END = 8.6, 17.8, 36.7, 50.0, 55.3, 66.8, 74.4, 81.2, 90.0
STOP0, STOP1 = 57.0, 61.6                                      # the film is paused with the piston at the top


def ss(x, a=0.0, b=1.0): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)

def _speed(t):
    """turning speed in rad/s"""
    if t < S2: return FAST * float(ss(t, 1.9, 4.2))
    slow = PI / HALF
    if t < S3: return slow + (FAST - slow) * (1 - float(ss(t, S2, 10.6)))
    if t < S5: return slow
    if t < STOP0: return 1.6 * (1 - float(ss(t, 55.4, STOP0)))
    if t < S7: return 1.9 * float(ss(t, STOP1, 63.2))
    return FAST * .8 if t >= S9 else 0.0

_dt = 1 / 480
_t = np.arange(0, END + _dt, _dt); _a = np.concatenate([[0], np.cumsum([_speed(x + _dt / 2) * _dt for x in _t[:-1]])])
_at = lambda t: float(np.interp(t, _t, _a))
_k3 = -_at(S3) % (2 * PI)                                                    # piston at the top when S3 starts
_k6 = -_at(STOP0) % (2 * PI)                                                 # and while the film is paused in S6

def angle(t): return _at(t) + (_k3 if t < S5 else _k6)

def piston(a): return R * np.cos(a) + np.sqrt(ROD ** 2 - (R * np.sin(a)) ** 2) - 42.0          # 0 at the top, -20 at the bottom
def slider(a): return ECC * np.sin(a) + np.sqrt(VROD ** 2 - (ECC * np.cos(a)) ** 2) - math.sqrt(VROD ** 2 - ECC ** 2)
