#!/usr/bin/env python3
"""What can a breath do? Force on the piston, air per turn and weight on the freezer bag, all without friction and leaks.
usage: python3 checks/breath.py        (standard library only)"""
import math

BORE, ROD, STROKE, G = 26.0, 6.0, 20.0, 9.81          # mm, mm, mm, m/s2
top = math.pi/4*BORE**2; below = top-math.pi/4*ROD**2; air = (top+below)*STROKE/1000
print(f"area above the piston {top:.0f} mm2, below it {below:.0f} mm2, air for one turn {air:.0f} ml")
for mbar in (20, 50):
    push, pull = (mbar*1e-4*a for a in (top, below))
    print(f"{mbar} mbar: {push:.1f} N from above like {push/G*1000:.0f} g, {pull:.1f} N from below, work {mbar*100*air*1e-6*1000:.0f} mJ for each turn")
print(f"bag of 15 x 20 cm at 20 mbar: {20*100*.15*.2:.0f} N, like {20*100*.15*.2/G:.0f} kg")
