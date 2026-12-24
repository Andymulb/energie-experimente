"""Sizes and clock of the water wheel bench, shared by the scene and the calculations. Only numpy and the standard library.
Millimetres on the bench: x to the generator, y from the tower to the wheel, z up."""
import math, os, tempfile

G = 9810.0                                                          # mm/s2
AXLE = (84.0, 102.0)                                                # y, z of the wheel axle
MOTOR = (123.0, 102.0)                                              # y, z of the motor axis
BLADES, BLADE_R, BLADE_IN, BLADE_OUT, HALF = 6, 50.0, 8.5, 10.0, 12.5  # half pipes: number, distance of their centres, radii, half width
CD_R = 60.0
JET_Y, NOZZLE_Z, NOZZLE_D, JET_V0 = 38.0, 272.0, 8.0, 995.0         # jet axis, end of the nozzle, bore, speed there (3.0 l/min)
BASIN_Z, TANK_Z = 31.0, 343.0                                       # water levels
SLOW = 25.0                                                         # one second of film shows 1/25 s
FPS = 30
WHEEL = 240 * 360 / 60 / SLOW                                       # degrees per second of film: 57.6
RATIO = 50 / 12

def jet_speed(z): return math.sqrt(JET_V0 ** 2 + 2 * G * max(NOZZLE_Z - z, 0))
def jet_radius(z): return NOZZLE_D / 2 * math.sqrt(JET_V0 / jet_speed(z))

def data_folder(path=None):
    """Folder for everything that is calculated before rendering. It is large, so it never lies in the project."""
    d = path or os.environ.get("WATER_WHEEL_DATA") or os.path.join(os.environ.get("ANIM_CACHE") or os.path.join(tempfile.gettempdir(), "anim-cache"), "water-wheel")
    os.makedirs(d, exist_ok=True); return d
