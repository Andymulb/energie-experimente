"""parameter changes: every variant is rebuilt from the saved design; lists new problems, open bodies and the number of bodies. usage: variants.py DESIGN.sc [OUT.json] [--part=1/4]"""
import json, subprocess, sys
import pathlib, sys; sys.path.append(str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/"tools/find_apps.py").exists())/"tools")); import find_apps
SC=find_apps.solidcraft(); f=sys.argv[1]; part=next((x.split("=")[1] for x in sys.argv if x.startswith("--part=")),"1/1"); i_,n_=map(int,part.split("/"))
V=[("pipe 16",{"pipe_d":"16 mm","pipe_id":"13 mm","hose_id":"6 mm"}),("pipe 25",{"pipe_d":"25 mm","pipe_id":"21.5 mm"}),("axle 3",{"axle_d":"3 mm"}),("axle 5",{"axle_d":"5 mm"}),("hose 6",{"hose_id":"6 mm"}),("hose 10",{"hose_id":"10 mm"}),
   ("wall 1.26",{"wall":"1.26 mm","ring_w":"1.26 mm"}),("posts 200",{"post_len":"200 mm"}),("overflow 50",{"over_h":"50 mm","riser_h":"62 mm","tank_h":"72 mm"}),("screen 135",{"screen_z":"135 mm"}),("fits",{"slide_gap":"0.1 mm","slot_gap":"0.4 mm","rib_bite":"0.05 mm","tank_bite":"0.05 mm","cap_gap":"0.2 mm"}),("nozzles 7 and 5",{"bore_a":"7 mm","bore_b":"5 mm"}),
   ("low guard",{"guard_z":"120 mm","front_z":"100 mm"}),("riser moved",{"riser_x":"-12 mm","riser_y":"-14 mm"}),("motor 24 x 27",{"rf_d":"24.3 mm","rf_l":"27 mm"}),("motor 130, 20 long",{"m130_l":"20 mm"}),("jet at y 34",{"nozzle_y":"34 mm"}),("plug 10 thick",{"plug_t":"10 mm","pin_l":"10 mm"}),("cap duct 7",{"duct_h":"7 mm"}),("guard 1.6 thick",{"guard_t":"1.6 mm"}),("guard 3 thick, walls 1.26",{"guard_t":"3 mm","wall":"1.26 mm","ring_w":"1.26 mm"}),("guard high",{"guard_z":"150 mm","front_z":"128 mm"}),("lip 2",{"lip":"2 mm","guard_t":"3 mm"})]
V=V[i_-1::n_]; R=[]; bad=0
for k in range(0,len(V),6):
    p=subprocess.run([SC,"exec","--in",f,"inspect.parameter_variants",json.dumps({"variants":[{"name":n,"set":s} for n,s in V[k:k+6]]})],capture_output=True,text=True)
    if p.returncode: print(p.stdout[-500:],p.stderr[-1500:]); raise SystemExit(1)
    r=json.loads(p.stdout); R.append(r)
    if k==0: print("baseline",{a:v for a,v in r.get("baseline",{}).items() if not isinstance(v,(list,dict))})
    base=r.get("baseline",{}).get("bodies")
    for x in r.get("results",r.get("variants",[])):
        g,m=x.get("diagnostics",{}),x.get("metrics",{}); w={a:v for a,v in g.items() if v}; c=bool(w) or m.get("open_bodies_skipped") or m.get("bodies")!=base or x.get("error"); bad+=bool(c); print(("FAIL " if c else "ok   ")+f"{x.get('name')}: {m.get('bodies')} closed bodies, {m.get('volume_mm3',0)/1000:.1f} cm3, problems {w or 'none'}"+(f" {x.get('error')}" if x.get("error") else ""),flush=True)
if len(sys.argv)>2 and not sys.argv[2].startswith("--"): json.dump(R,open(sys.argv[2],"w"),indent=1)
print("failed:",bad); sys.exit(bad>0)
