"""Expected numbers, worked out by hand BEFORE the model was built. Units mm, N, ml, l/min."""
import math
g = 9.81
# --- basin volume over height (plain box, sockets and corbels not yet subtracted)
A = (100-3.2)*(220-3.2) - (4-math.pi)*(12-1.6)**2
print(f"basin inner area {A:.0f} mm2 = {A/1000:.2f} ml per mm; 1.0 l stands {1e6/A:.1f} mm deep, 1.4 l {1.4e6/A:.1f} mm (corbels lift this by 1 to 3 mm)")
At = (100-3.2)**2 - (4-math.pi)*10.4**2
print(f"tank inner area {At:.0f} mm2; 60 mm deep = {At*60/1e6:.3f} l (minus sockets, riser, shaft)")
# --- jet: head from tank level to nozzle exit
floor, crest, exit_ = 281.6, 341.6, 272.0
def q(d, H, cd): return cd*math.pi/4*d*d*1e-6*math.sqrt(2*g*H*1e-3)*6e4
for h in (0, 5): print(f"level {h} mm over the crest: head {crest+h-exit_:.1f} mm; " + "; ".join(f"{d} mm bore {q(d, crest+h-exit_, .80):.2f} l/min (Cd 0.80) {q(d, crest+h-exit_, .90):.2f} (0.90)" for d in (8, 6)))
# --- overflow crest: free arc of the corner shaft (270 deg, mean radius 11.1), thin weir Q = 1.84 L h^1.5
L = 1.5*math.pi*11.1e-3
for Q in (1, 2, 3, 4, 6): print(f"overflow {Q} l/min: level {1e3*(Q/6e4/1.84/L)**(2/3):.1f} mm above the crest")
# --- neck in the socket (dia 13.5) and pipe (17): needed column above the neck to pass Q
for Q in (4, 6): v = Q/6e4/(math.pi/4*13.5e-3**2); print(f"neck 13.5 mm at {Q} l/min: v {v:.2f} m/s, column {1e3*1.5*v*v/2/g:.0f} mm (39 available up to the crest)")
# --- tipping sideways over the feet: F = W * lever / height
for name, W, lev in (("tank full, basin empty", .60+.53, 75), ("1.0 l filled, tank full", 1.0+.53, 75), ("1.4 l filled, tank full", 1.4+.53, 75)): print(f"tipping, {name}: {W*g*lev/362:.1f} N at the tank rim (z 362)")
# --- water levels, hose, plug, cap
print("\nwater levels, hose, plug, cap")
print(f"MAX line for 1.15 l: {1.2+1.15e6/A:.1f} mm plus 0.3 to 0.5 mm for the sockets = about 56.6; running level then about {1.2+(1.15e6-.51e6-.017e6)/A:.0f} mm, wheel bottom at 42")
print(f"refill mistake: 1.15 l + {At*60/1e6-.03:.2f} l from the tank - 0.09 l that stay in it = 1.6 l, the basin holds {A*80.8/1e6-.03:.2f} l up to the rim at 82")
print(f"side play: pads 45.5 - gear 44.5 = 1.0 mm; gear to motor at full side play 46.4 - 45.5 = 0.9 mm")
print(f"hose: from the cap root (281.6 + 72 - 0.5) down to 15 mm below the outlet tip of the pump (1.2 + 42.5 - 15): {353.1-28.7:.0f} mm")
print(f"guide pin 5 mm in the 8 mm bore: touches after {math.degrees(math.atan(1.5/(298.5-279.4))):.1f} deg, in the 6 mm bore after {math.degrees(math.atan(.5/(298.5-279.4))):.1f} deg")
print(f"water channel in the cap: {(1+11.4)/2*5.2+11.4*2:.0f} mm2 behind a bore of {math.pi/4*6.5**2:.0f} mm2")
print(f"splash guard: about {(.16*.036+2*.10*.047)*1e6*1.6/1e3:.0f} cm3 more, minus 6 cm3 for the rear screen")
# --- splash guard, clamps, fit gauge
print("\nsplash guard, clamps, fit gauge")
print(f"splash guard 2.4 instead of 1.6 mm: stiffness goes with the cube of the thickness, {(2.4/1.6)**3:.2f} times; 10 N at the edge then bend it {5/(2.4/1.6)**3:.1f} mm instead of 5 mm, a little more because the wall below stays 1.6 mm thick; tension {(1.6/2.4)**2:.2f} times")
so, si = .42-.2*(1-math.pi/4), .45-.2*(1-math.pi/4)      # distance from line to line, outer line 0.42 and inner lines 0.45 wide, 0.2 high
print("lines side by side fill: "+", ".join(f"{2*k} lines ({k} wall loops) {2*(.21+(so+si)/2+(k-2)*si+si/2):.2f} mm" for k in (2, 3, 4))+"; so 1.6 mm = 4 lines, 2.4 mm = 6 lines")
print(f"two clamps of 200 N on the front feet (30 mm behind the front edge, 9 and 141 mm inside the side edge): to the front {(2*200*30+1.76*g*76)/362:.0f} N, sideways {(200*(9+141)+1.76*g*74)/362:.0f} N at the tank rim; one clamp sideways {(200*9+1.76*g*74)/362:.0f} N")
print(f"fit gauge: riser to socket {10.4+1.6+7.59+.25+2.3:.2f} mm, so the skirt of the cap (r 9.14) has {10.4+1.6+7.59+.25+2.3-12-9.14:.2f} mm of room; nozzle seat to socket {10.4+1.6+13.5+6.5+.6:.1f} mm, so the ears (r 20) have {10.4+1.6+13.5+6.5+.6-12-20:.1f} mm")
