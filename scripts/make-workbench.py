# Generates projects/workbench.json from the Budget Workbench Build Guide.
# Change the key numbers below (benchtop height, saw size) and re-run: python3 scripts/make-workbench.py
import json
# ---- Key numbers from "Budget Workbench Build Guide" (Before you start) ----
H = 1150           # benchtop height – about 50 mm below elbow height for a 198 cm user, chosen for saw and router work
TOP = 36           # two 18 mm MDF layers
RAIL_Z = 125 + 36  # floor to underside of bottom rails: castor 125 + OSB pad 36
LEG = H - TOP - RAIL_Z   # 778
LEG_TOP = RAIL_Z + LEG   # 939
TR_Z = LEG_TOP - 89      # top rails 850..939
SAW = dict(depth=730, width=920, height=330)   # expected sizes (doc: 730, 880-965, 330)
assert LEG == 953
# ---- Layout fixes (see change notes in the project description) ----
SB = 880           # saw / flat-bench boundary: widened from 800 so the saw fits between the legs
TOP_D = 1018       # top depth: 1000 frame + 18 back panel, so the top covers the panel edge
PC = 2050          # router plate centre (was 'about 2100'), set so trimmers sit between dog-hole columns
PLATE_T = 8         # router insert plate thickness (assumed – measure yours)
VICE_JAW_T = 25     # depth of the front-rail notch for the vice's fixed jaw (assumed)
DOG_X0 = 1086      # first dog-hole column; grid clears every rail under the top

parts, steps = [], []
def part(id, name, cut, orient, pos, **kw):
    d = dict(id=id, name=name, cutListId=cut, orientation=orient, position=pos); d.update(kw); parts.append(d); return id
def hw(id, name, mat, orient, pos, L, W, T, **kw):
    d = dict(id=id, name=name, bought=True, material=mat, orientation=orient, position=pos, length=L, width=W, thickness=T); d.update(kw); parts.append(d); return id

# Stage 1 - base frame
s1 = [part("BR-F","Bottom long rail – front","C08","edge-x",[0,0,RAIL_Z]),
      part("BR-B","Bottom long rail – back","C08","edge-x",[0,962,RAIL_Z])]
for x,lab in [(0,"left end"),(SB-38,f"{SB} mm"),(1781,"1800 mm"),(2362,"right end")]:
    s1.append(part(f"BX-{lab.split()[0]}", f"Bottom cross rail – {lab}", "C10", "edge-y", [x,38,RAIL_Z]))
# castor pads (2 layers each) + castors
pads, castors = [], []
for cx,cy,lab in [(0,0,"front left"),(2280,0,"front right"),(0,880,"back left"),(2280,880,"back right")]:
    tag = "".join(w[0] for w in lab.split()).upper()
    pads.append(part(f"PAD-{tag}1", f"Castor pad – {lab} (lower)", "C06", "flat-x", [cx,cy,125]))
    pads.append(part(f"PAD-{tag}2", f"Castor pad – {lab} (upper)", "C06", "flat-x", [cx,cy,143]))
    castors.append(hw(f"CAS-{tag}", f"Castor – {lab}", "hw", "flat-x", [cx+15,cy+15,0], 90, 90, 125))
# foot blocks (2 x 38 layers, under the long rail, ~150 in from each corner) + feet
blocks, feet = [], []
for bx,by,lab in [(150,0,"front left"),(2130,0,"front right"),(150,911,"back left"),(2130,911,"back right")]:
    tag = "".join(w[0] for w in lab.split()).upper()
    blocks.append(part(f"FB-{tag}1", f"Foot block – {lab} (lower)", "C13", "flat-x", [bx,by,RAIL_Z-76]))
    blocks.append(part(f"FB-{tag}2", f"Foot block – {lab} (upper)", "C13", "flat-x", [bx,by,RAIL_Z-38]))
    feet.append(hw(f"FOOT-{tag}", f"Levelling foot – {lab}", "hw", "flat-x", [bx+35,by+19.5,0], 50, 50, RAIL_Z-76))

# Stage 2 - legs, top rails, back panel
legs = []
for x,lab in [(38,"left end"),(SB,f"{SB} mm"),(1692,"1800 mm"),(2273,"right end")]:
    legs.append(part(f"LEG-F{x}", f"Leg – front, {lab}", "C07", "upright-x", [x,38,RAIL_Z]))
    legs.append(part(f"LEG-B{x}", f"Leg – back, {lab}", "C07", "upright-x", [x,924,RAIL_Z]))
toprails = [part("TR-B","Top long rail – back","C08","edge-x",[0,962,TR_Z]),
            part("TR-F",f"Front top rail ({SB}–2400 only)","C09","edge-x",[SB,0,TR_Z],
                 cutouts=[{"from":[150,0],"size":[180,89],"depth":VICE_JAW_T,"side":"bottom","note":"notch in the front face for the vice's fixed jaw – depth and width to suit your vice"}])]
for x,lab in [(SB+89,f"{SB} mm (bench side of the legs, clear of the saw)"),(1321,"1340 mm (mid flat bench)"),(1781,"1800 mm"),(2362,"right end")]:
    toprails.append(part(f"TX-{lab.split()[0]}", f"Top cross rail – {lab}", "C10", "edge-y", [x,38,TR_Z]))
trimmers = [part("TRIM-1","Router trimmer – left","C10","edge-y",[1883,38,TR_Z]),
            part("TRIM-2","Router trimmer – right","C10","edge-y",[2180,38,TR_Z])]
back = part("BACK","Back panel","C02","edge-x",[0,1000,RAIL_Z],
            cutouts=[{"from":[PC-75,200],"size":[150,150],"note":"150 mm vac hose hole behind the router bay (round in reality)"}])

# Stage 3 - top. Openings measured along length (x) and width (y, from the front edge)
saw_open = {"from":[0,0],"size":[SB-7,960],"note":"saw opening – check against your saw + 5 mm all round"}
# Front three rows skip the vice area (1030–1630) and the router plate area; row at 630 skipped for the saw outfeed strip (590–690 mm, as in the build guide's top view).
dogs = [
  {"circle":20,"centre":[DOG_X0+96*6,150],"repeat":{"count":[3,3],"spacing":[96,96]},"note":"dog holes, 96 mm grid"},
  {"circle":20,"centre":[DOG_X0+96*13,150],"repeat":{"count":[1,3],"spacing":[0,96]},"note":"dog holes, 96 mm grid"},
  {"circle":20,"centre":[DOG_X0,438],"repeat":{"count":[9,1],"spacing":[96,0]},"note":"dog holes, 96 mm grid"},
  {"circle":20,"centre":[DOG_X0+96*13,438],"repeat":{"count":[1,1],"spacing":[0,0]},"note":"dog holes, 96 mm grid"},
  {"circle":20,"centre":[DOG_X0,534],"repeat":{"count":[14,1],"spacing":[96,0]},"note":"dog holes, 96 mm grid"},
  {"circle":20,"centre":[DOG_X0,726],"repeat":{"count":[14,2],"spacing":[96,96]},"note":"dog holes, 96 mm grid"},
]
lower = part("TOP-L","Top – lower layer","C01","flat-x",[0,0,LEG_TOP],
  cutouts=[saw_open, {"from":[PC-100,200],"size":[200,200],"note":"router body opening (lower layer only)"}]+dogs)
upper = part("TOP-U","Top – upper layer (replaceable)","C01","flat-x",[0,0,LEG_TOP+18],
  cutouts=[saw_open, {"from":[PC-139,193.5],"size":[278,213],"note":"router plate opening, inside the 11 mm lip"},
  {"from":[PC-150,182.5],"size":[300,235],"depth":PLATE_T,"note":"router plate rebate – depth = your plate's thickness"},
  {"from":[900,35],"size":[1450,30],"depth":12.5,"note":"T-track groove – track depth + 0.5 mm"}]+dogs)

# Stage 4
track = hw("TTRACK","T-track (front edge)","hw","flat-x",[900,35,H-12.5],1450,30,12,notes="Sits in a routed groove 50 mm in from the front edge, about 0.5 mm below the surface.")

# Stage 5 - saw
cleat_z = H - SAW["height"] - 18 - 89   # cleat top = 975-330-18 = 627
cleats = [part("CLT-L","Saw shelf cleat – left","C11","edge-y",[127,38,cleat_z]),
          part("CLT-R","Saw shelf cleat – right","C11","edge-y",[SB-38,38,cleat_z])]
sawshelf = part("SAWSH","Saw shelf (adjustable)","C04","flat-x",[127,38,cleat_z+89])
saw = hw("SAW","Table saw (Evolution R255TBL+) – approx. size","tool","flat-x",[(127+SB)/2-SAW["depth"]/2,35,cleat_z+89+18],SAW["depth"],SAW["width"],SAW["height"]+1,
         notes="Drawn as a block using the guide's expected sizes. Turned so its switch and wheels face the left end.")

# Stage 6 - router
plate = hw("PLATE","Router insert plate","hw","flat-x",[PC-150,182.5,H-PLATE_T],300,235,PLATE_T,notes="Thickness assumed 8 mm – the rebate depth must match your plate.")
router = hw("ROUTER","Router (Bosch POF 1400 ACE) – approx. size","tool","flat-x",[PC-75,225,H-8-260],150,150,260)
nvr = hw("NVR","NVR paddle switch","hw","edge-x",[PC-50,-60,860],100,80,60)
fence = [part("FEN-B","Router fence – base","C15","flat-x",[PC-300,335,H],cutouts=[{"from":[265,0],"size":[70,40],"note":"bit notch"}]),
         part("FEN-F","Router fence – face","C14","edge-x",[PC-300,317,H],cutouts=[{"from":[265,0],"size":[70,40],"note":"bit notch"}])]

# Stage 7 - vice
vice = hw("VICE","7in quick-release vice – approx. size","hw","flat-x",[SB+150,0,LEG_TOP-30-99],180,330,99,
          notes="Fixed jaw sits in a notch in the front top rail.")
jaw = [part("JAW-1","Vice outer jaw – front layer","C12","edge-x",[SB+150+90-225,-76,H-89]),
       part("JAW-2","Vice outer jaw – back layer","C12","edge-x",[SB+150+90-225,-38,H-89])]

# Stage 8 - storage
legnotch = lambda a: [{"from":[a,0],"size":[89,38],"note":"notch round leg"},{"from":[a,886],"size":[89,38],"note":"notch round leg"}]
SH0 = SB-19   # bottom shelf starts half-way across the cross rail it shares with the under-saw shelf
shelf = part("SHELF",f"Bottom shelf ({SH0}–2400)","C03","flat-x",[SH0,38,RAIL_Z+89],
             cutouts=legnotch(SB-SH0)+legnotch(1692-SH0)+legnotch(2273-SH0))
undersaw = part("USHELF","Small shelf under the saw","C05","flat-x",[0,355,RAIL_Z+89])

doc = {
 "format":"woodwork-project/1",
 "project":{
  "name":"Budget workbench – saw, flat bench and router",
  "description":f"2400 × {TOP_D} mm mobile workbench: table saw at the left end, flat bench with dog holes, T-track and vice in the middle, router table at the right. Benchtop height {H} mm (about 50 mm below elbow height for a 198 cm user, chosen for saw and router work – mock it up before cutting the legs), legs {LEG} mm. Changes from the build guide: saw section widened to {SB} mm so the saw fits between the legs; saw shelf, bottom shelf and under-saw shelf resized; bottom shelf notched round the legs; top 18 mm deeper to cover the back panel; vice jaw shortened to 450 mm; dog-hole grid and router trimmers placed so no hole lands on a rail. Build order also differs: shelves go in before the top, the vice before the dog holes, and the top is sealed after all its cutting.",
  "author":"Oli","version":"1 (from the Budget Workbench Build Guide)","positionsFrom":"corner","explodeFactor":0.35},
 "materials":[
  {"id":"cls","name":"CLS 38 × 89 mm","type":"timber","colour":"#e8cd98"},
  {"id":"mdf18","name":"18 mm MDF","type":"sheet","colour":"#b8946a"},
  {"id":"osb18","name":"18 mm OSB3","type":"sheet","colour":"#cfa65c"},
  {"id":"dowel20","name":"20 mm hardwood dowel","type":"timber","colour":"#c58f55"},
  {"id":"hw","name":"Bought-in hardware","type":"hardware","colour":"#8c939b"},
  {"id":"tool","name":"Power tool","type":"hardware","colour":"#5c6f86"}],
 "cutList":[
  {"id":"C01","name":"Top layer (lower and upper)","material":"mdf18","length":2400,"width":TOP_D,"thickness":18,"quantity":2,"notes":f"Ask the merchant to cut both sheets to 2400 × {TOP_D} (18 mm deeper than the guide, so the top covers the back panel's edge). The {1220-TOP_D} mm offcut strips make the router fence and fillers."},
  {"id":"C02","name":"Back panel","material":"osb18","length":2400,"width":LEG,"thickness":18,"quantity":1,"notes":f"Height = leg length ({LEG}). 150 mm hose hole behind the router bay. The {1220-LEG} mm offcut strip makes the under-saw shelf and castor pads."},
  {"id":"C03","name":"Bottom shelf","material":"osb18","length":2400-SH0,"width":924,"thickness":18,"quantity":1,"notes":f"Six 89 × 38 mm notches to clear the legs at {SB}, 1800 and 2400 mm. Rests on the bottom cross rails."},
  {"id":"C04","name":"Saw shelf","material":"osb18","length":SB-127,"width":924,"thickness":18,"quantity":1,"notes":"Fits between the legs, resting on the two cleats. Slot 4 bolt holes ~10 × 30 mm for height adjustment."},
  {"id":"C05","name":"Small shelf under the saw","material":"osb18","length":SH0,"width":290,"thickness":18,"quantity":1,"notes":"From the offcut strip of the shelves' OSB sheet. Rests on the bottom cross rails at the left end and the saw/bench boundary."},
  {"id":"C06","name":"Castor pad layer","material":"osb18","length":120,"width":120,"thickness":18,"quantity":8,"notes":"Glue in pairs to make four 36 mm pads."},
  {"id":"C07","name":"Leg","material":"cls","length":LEG,"width":89,"thickness":38,"quantity":8,"notes":"Your leg length. Cut from 3.0 m and 2.4 m lengths – see the cutting plan. Clamp all eight together to check they match."},
  {"id":"C08","name":"Long rail (back top, back bottom, front bottom)","material":"cls","length":2400,"width":89,"thickness":38,"quantity":3,"notes":"Cut from 3.0 m lengths so both ends can be squared."},
  {"id":"C09","name":"Front top rail","material":"cls","length":2400-SB,"width":89,"thickness":38,"quantity":1,"notes":f"{SB}–2400 mm only; saw section left open. Cut from a 2.4 m length with one leg."},
  {"id":"C10","name":"Cross rail","material":"cls","length":924,"width":89,"thickness":38,"quantity":10,"notes":"4 bottom, 4 top, 2 router trimmers. Two per 2.4 m length. Check 924 against your rails first."},
  {"id":"C11","name":"Saw shelf cleat","material":"cls","length":924,"width":89,"thickness":38,"quantity":2,"notes":"Two per 2.4 m length, with the cross rails."},
  {"id":"C12","name":"Vice outer jaw layer","material":"cls","length":450,"width":89,"thickness":38,"quantity":2,"notes":"Glue face to face (76 × 89 mm). Shortened from 600 mm so it stays clear of the saw section."},
  {"id":"C13","name":"Levelling-foot block layer","material":"cls","length":120,"width":89,"thickness":38,"quantity":8,"notes":"Two per foot, glued face to face."},
  {"id":"C14","name":"Router fence face","material":"mdf18","length":600,"width":100,"thickness":18,"quantity":1,"notes":"70 mm bit notch in the middle. From the MDF offcut strips."},
  {"id":"C15","name":"Router fence base","material":"mdf18","length":600,"width":100,"thickness":18,"quantity":1,"notes":"70 mm bit notch in the middle."},
  {"id":"C16","name":"Bench dog","material":"dowel20","length":100,"width":20,"thickness":20,"quantity":6,"notes":"Chamfer both ends. Not drawn in the model."}],
 "cuttingPlan":[
  {"stock":"CLS 38 × 89 mm, 3.0 m","material":"cls","quantity":2,"cuts":["1 × 2400 long rail + 1 × 450 vice-jaw piece"]},
  {"stock":"CLS 38 × 89 mm, 3.0 m","material":"cls","quantity":1,"cuts":["1 × 2400 long rail + 4 × 120 foot-block pieces"]},
  {"stock":"CLS 38 × 89 mm, 3.0 m","material":"cls","quantity":1,"cuts":[f"3 × {LEG} legs"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":2,"cuts":[f"2 × {LEG} legs"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":1,"cuts":[f"1 × {LEG} leg + 2 × 120 foot-block pieces + 2 × 300 featherboards"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":1,"cuts":["1520 front top rail + 2 × 120 foot-block pieces + 2 × 150 drilling-guide blocks"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":6,"cuts":["2 × 924 cross rails or saw-shelf cleats (10 cross rails + 2 cleats)"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":1,"cuts":["Spare, for a twisted or split length"],"notes":"11 × 2.4 m in total – one fewer than the build guide's 12. Every length allows 3 mm per saw cut and 10 mm to square each end."},
  {"stock":"18 mm MDF, 2440 × 1220","material":"mdf18","quantity":2,"cuts":[f"Merchant cuts each to 2400 × {TOP_D} (top layers)",f"Offcut strips ({1220-TOP_D}): router fence face and base, 600 × 100 each, plus filler strips"]},
  {"stock":"18 mm OSB3, 2440 × 1220","material":"osb18","quantity":1,"cuts":[f"2400 × {LEG} back panel",f"Offcut strip ({1220-LEG}): 8 × 120 × 120 castor-pad pieces"]},
  {"stock":"18 mm OSB3, 2440 × 1220","material":"osb18","quantity":1,"cuts":[f"{2400-SH0} × 924 bottom shelf + {SB-127} × 924 saw shelf",f"Offcut strip (296): {SH0} × 290 under-saw shelf"]},
  {"stock":"20 mm hardwood dowel, 1 m","material":"dowel20","quantity":1,"cuts":["6 × 100 bench dogs"]}],
 "parts":parts,
 "fixings":[
  {"id":"F01","type":"Wood screw","size":"5 × 80 mm","quantity":110,"joins":s1+legs+toprails+trimmers+cleats+pads,"notes":"Estimate – buy a box of 200. Rail ends, legs through the cross rails, top cross rails, cleats, castor pads. Pre-drill near ends."},
  {"id":"F12","type":"Wood screw","size":"5 × 70 mm","quantity":38,"joins":legs+["BR-F","BR-B","TR-B","TR-F"]+blocks,"notes":"Long rails and top rails into the legs (rail + leg is only 76 mm, so 80 mm would poke through), and laminating the foot blocks."},
  {"id":"F13","type":"Wood screw","size":"5 × 120 mm","quantity":8,"joins":blocks+["BR-F","BR-B"],"notes":"Foot blocks to the bottom rail, 2 per block (89 mm rail + 31 mm into the block)."},
  {"id":"F02","type":"Wood screw","size":"4 × 50 mm","quantity":150,"joins":[back,lower,shelf,undersaw]+pads,"notes":"Estimate – back panel every 150 mm, lower top every 200–250 mm, shelves."},
  {"id":"F03","type":"Wood screw","size":"4 × 30 mm","quantity":64,"joins":[upper,lower]+fence,"notes":"4 for the router-rebate battens, 40 for the upper layer from below on a 300 mm grid (12 mm bite, stops 6 mm below the surface), 10 for the fence dust box, 10 for the saw filler strips."},
  {"id":"F14","type":"Countersunk wood screw","size":"4 × 16 mm","quantity":31,"joins":[track,upper,back]+fence,"notes":"15 for the T-track (about one every 100 mm), 6 for the fence's track, 10 for the hose P-clips. Under the groove there's only 23.5 mm of MDF, so the track screws must be short. Only 23.5 mm of MDF under the groove, so a 30 mm screw would break through. Use the track's own screws if supplied."},
  {"id":"F04","type":"M8 coach bolt, washer, nut","size":"M8 × 50 mm","quantity":16,"joins":castors+pads,"notes":"4 per castor, fitted into the pad from the frame side (heads recessed 6 mm) before the pad goes on, so they never pass through a rail. 50 mm suits a castor plate up to about 6 mm thick."},
  {"id":"F05","type":"M8 bolt, large washer, nylon lock nut","size":"M8 × 130 mm, or 1 m of M8 threaded rod","quantity":4,"joins":[sawshelf]+cleats,"notes":"Saw shelf slots: 18 mm shelf + 89 mm cleat + any 18 mm OSB packers. Length depends on the packer stack, known only when levelling the saw – threaded rod cut to length avoids guessing."},
  {"id":"F15","type":"M8 bolt, large washer, nylon lock nut","size":"M8 × 50 mm (to confirm)","quantity":4,"joins":[saw,sawshelf],"notes":"Saw roll cage to the shelf. Confirm the cage's thickness and hole diameter at the stand's mounting points."},
  {"id":"F06","type":"M12 levelling foot + 4-prong T-nut","size":"M12, 100 mm thread","quantity":4,"joins":feet+blocks,"notes":"The blocks end 85 mm above the floor, so a 60 mm thread can't reach it. Fit the T-nut in the underside of the block, with a clearance hole above for the thread."},
  {"id":"F07","type":"M10 coach bolt, washer, nut","size":"M10 × 100–120 mm (to confirm)","quantity":4,"joins":[vice,upper,lower],"notes":"About 29 mm of top (after the head recess) + packers + vice flange + washer, nut and 2–3 threads. Confirm from the vice: flange-to-jaw-top height, flange thickness, hole size (some take M12)."},
  {"id":"F16","type":"Countersunk wood screw","size":"5 × 40 mm (to confirm)","quantity":4,"joins":jaw+[vice],"notes":"Vice jaw plate into the CLS outer jaw. Confirm against the jaw plate's thickness and hole size."},
  {"id":"F08","type":"M6 hex bolt, washer, wing nut","size":"M6 × 60 mm","quantity":6,"joins":[track],"notes":"T-bolts. 60 mm suits the 38 mm CLS featherboards; check what the other four will hold, and that the track takes M6 heads."},
  {"id":"F09","type":"Countersunk machine screw","size":"Thread to match the sub-base screw, about 8–10 mm longer","quantity":4,"joins":[router,plate],"notes":"New length = original − sub-base thickness + plate thickness."},
  {"id":"F17","type":"Pan-head wood screw","size":"4 × 25 mm (to confirm)","quantity":4,"joins":[nvr,"TR-F"],"notes":"NVR switch to the front rail. Confirm against the switch's mounting holes."},
  {"id":"F10","type":"Wood glue (PVA, D3)","size":"1 litre","quantity":1,"joins":[]},
  {"id":"F11","type":"MDF sealer or varnish","size":"1 litre","quantity":1,"joins":[upper,lower]},
  {"id":"F18","type":"Wood screw (vice packers)","size":"packer thickness + 25 mm (to confirm)","quantity":8,"joins":[vice,upper,lower],"notes":"Packers to the underside of the top. Never longer than packer + 30 mm, or they break through the 36 mm top."},
  {"id":"F19","type":"Y-piece, vac size","size":"32–38 mm","quantity":2,"joins":[]},
  {"id":"F20","type":"Abrasive sheets or discs","size":"120 and 180 grit","quantity":1,"joins":[upper],"notes":"1 pack."},
  {"id":"F21","type":"Flexible vac hose","size":"32–38 mm","quantity":3,"joins":[],"notes":"Quantity in metres."},
  {"id":"F22","type":"Hose adaptors for the saw and router ports","size":"to suit measured spigots","quantity":1,"joins":[],"notes":"1 set."},
  {"id":"F23","type":"Jubilee clip","size":"to suit hose","quantity":6,"joins":[]},
  {"id":"F24","type":"P-clip","size":"to suit hose","quantity":10,"joins":[back]},
  {"id":"F25","type":"Paste wax","size":"1 tin","quantity":1,"joins":[saw,plate,upper]},
  {"id":"F26","type":"Dust spigot for the fence box","size":"35 mm","quantity":1,"joins":fence},
  {"id":"F27","type":"Plug-in RCD adaptor (only if the socket isn't RCD-protected)","size":"230 V 13 A","quantity":1,"joins":[]},
  {"id":"F28","type":"Foam draught strip (optional)","size":"1 roll","quantity":1,"joins":[saw]}],
 "steps":[
  {"number":1,"title":"Base frame",
   "instruction":"Cut the two 2400 mm long rails from 3.0 m lengths and four 924 mm cross rails from 2.4 m lengths, two per length (see the cutting plan in the Cut list tab). Square both ends of every piece, and check the 924 mm against the actual gap between your rails before cutting all four.\n- On a flat floor, stand the long rails on edge, 1000 mm apart outside to outside. Set the cross rails between them at 0, 880, 1800 and 2400 mm (880 rather than the guide's 800 – it widens the saw section so the saw fits between the legs).\n- Dry-fit first: clamp each joint and pre-drill two holes through the long rail into the cross rail.\n- One joint at a time: unclamp, spread wood glue on the end of the cross rail, re-clamp and drive the two 5 × 80 mm screws.\n- While the glue is still wet (about 10 minutes), square the frame: diagonals equal within 2 mm. Then pre-drill and add a third screw at each joint.",
   "tip":"Glue in end grain adds little strength – the screws do the work – but it stops the joints creaking.",
   "tools":["Mitre saw or circular saw","Tape measure and combination square","Drill driver, 3 mm and 5 mm bits","Impact driver","2–4 clamps"],
   "add":s1,"fixings":[{"id":"F01","quantity":24},"F10"]},
  {"number":2,"title":"Castor pads and castors",
   "instruction":"Turn the frame upside down – the pads and castors go on its underside.\n- Cut eight 120 × 120 mm pieces from the back-panel offcut (cut the back panel itself now, 2400 mm × leg length, and set it aside). Spread wood glue between each pair and clamp them into four 36 mm pads. Leave the glue to set for an hour.\n- Hold a castor centred on each pad and mark its four bolt holes. Drill 9 mm holes right through.\n- On the face of the pad that will go against the frame, counterbore each hole about 20 mm wide and 6 mm deep, and tap an M8 coach bolt in from that side so its square neck bites into the OSB and its head sits below the surface.\n- Spread wood glue on that face and fix the pad under the corner with four 5 × 80 mm screws into the rails, keeping clear of the bolts.\n- Fit each castor over its bolts, then a washer and nut on each, and tighten.",
   "tip":"Fitting the bolts into the pad before it goes on means the square necks grip the wood. Bolted the other way, with the heads against the castor's steel plate, they would just spin.",
   "tools":["Circular or track saw (OSB)","Drill, 9 mm bit and 20 mm Forstner bit","Hammer","13 mm spanner or socket","Clamps"],
   "add":pads+castors,"fixings":[{"id":"F01","quantity":16},"F04","F10"]},
  {"number":3,"title":"Foot blocks and levelling feet",
   "instruction":"With the frame still upside down, cut eight 120 mm pieces of CLS from offcuts (see the cutting plan).\n- Make four blocks: spread wood glue on one face of each pair, press them together and drive two 5 × 70 mm screws near the ends, clear of the middle. Leave the glue to set.\n- Drill a 14 mm clearance hole through the middle of each block. On the face that will be at the bottom, counterbore to suit the T-nut's barrel and hammer the M12 T-nut in.\n- Glue each block, T-nut face outwards, to the underside of the long rail beside a castor, about 150 mm in from the corner. Fix it with two 5 × 120 mm screws through the block into the rail, clear of the hole.\n- Drill on through the hole about 25 mm into the rail, so the 100 mm thread can wind fully up. Screw a foot into each T-nut.\n- Turn the frame the right way up, roll it to its spot, wind the feet down until the wheels just lift, and level it both ways with the 1200 mm level.",
   "tip":"Mark the floor round each foot with tape so you can return to the same level spot.",
   "tools":["Mitre saw","Drill, 14 mm bit and a Forstner bit to suit the T-nut","Hammer","Impact driver","1200 mm spirit level"],
   "add":blocks+feet,"fixings":[{"id":"F12","quantity":8},"F13","F06","F10"]},
  {"number":4,"title":"Legs",
   "instruction":"Cut all eight legs to your leg length from the 3.0 m and 2.4 m lengths in the cutting plan. Clamp them together and check they're identical.\n- Each leg stands inside the frame in the corner between a long rail and a cross rail, 89 mm face along the bench: at the left end and at 880 mm on the right-hand side of the cross rail, at 1800 mm and 2400 mm on the left-hand side.\n- Its bottom end is flush with the underside of the rails. At the ends it sits on the castor pad.\n- One leg at a time: spread wood glue on the two faces that touch the long rail and the cross rail, and clamp the leg in place.\n- Check it's plumb on two faces, then drive two 5 × 70 mm screws through the long rail (an 80 mm screw would poke through the leg) and two 5 × 80 mm screws through the cross rail.\n- Re-check plumb before the glue grabs (about 10 minutes).",
   "tools":["Mitre saw","Clamps","600 mm spirit level","Drill and impact driver"],
   "add":legs,"fixings":[{"id":"F12","quantity":16},{"id":"F01","quantity":16},"F10"]},
  {"number":5,"title":"Shelves (before the top goes on)",
   "instruction":"Fit both shelves now. Once the top rails are on, they can't be lowered in between the legs.\n- Cut the 1539 × 924 mm bottom shelf from the second OSB sheet. Mark the six legs it meets (at 880, 1800 and 2400 mm, front and back) on its edges, and cut an 89 × 38 mm notch at each.\n- Lower it in from above, notches round the legs, onto the bottom cross rails from 861 mm to 2400 mm. Screw it to each cross rail with 4 × 50 mm screws every 200 mm. No glue, so it can come out.\n- Cut the 861 × 290 mm saw-section shelf from the offcut strip of the same sheet. Lay it across the cross rails at 0 and 880 mm, centred front to back, and screw it down the same way.",
   "tools":["Circular or track saw","Jigsaw (for the notches)","Tape measure and square","Drill driver"],
   "add":[shelf,undersaw],"fixings":[{"id":"F02","quantity":24}]},
  {"number":6,"title":"Top rails and router trimmers",
   "instruction":"Check that all eight leg tops are level with each other (straight edge and level); trim any high one.\n- Cut the 2400 mm back top rail from a 3.0 m length, the 1520 mm front top rail from a 2.4 m length, and six 924 mm rails from 2.4 m lengths (four top cross rails, two router trimmers).\n- Back top rail: spread wood glue on the outer faces of the back legs, clamp the rail flush with the leg tops, and fix it with two 5 × 70 mm screws into each leg.\n- Front top rail: the same, on the front legs from 880 mm to 2400 mm only.\n- Top cross rails at 880 mm (on the bench side of the 880 legs, clear of the saw body), 1340, 1800 and 2400 mm, flush with the tops. Two 5 × 80 mm screws through each long rail into each end.\n- Measure your router plate before fitting the trimmers. They go with their left faces at 1883 and 2180 mm, either side of the plate centre at 2050 mm, which keeps every dog hole clear of the rails. They're fixed the same way as the cross rails.",
   "warning":"Leave the saw section's front top rail and left-end top cross rail out – the saw's controls and extension need the space.",
   "tools":["Mitre saw","1 m straight edge and spirit level","Clamps","Drill and impact driver"],
   "add":toprails+trimmers,"fixings":[{"id":"F12","quantity":14},{"id":"F01","quantity":24},"F10"]},
  {"number":7,"title":"Back panel",
   "instruction":"Square each section of the frame first (diagonals equal) – the back panel locks it.\n- Cut the 150 mm hose hole in the back panel before fitting it: behind the router bay, about 200 mm up from the bottom edge.\n- Spread wood glue on the backs of the legs and the two back long rails. Offer the panel up, flush with the bottom of the rails, the leg tops and both ends, and fix it with 4 × 50 mm screws every 150 mm.",
   "tip":"Don't skip this – the back panel is what stops the frame racking.",
   "tools":["150 mm hole saw or jigsaw","Tape measure","Drill driver"],
   "add":[back],"fixings":[{"id":"F02","quantity":60},"F10"]},
  {"number":8,"title":"Lower top layer",
   "instruction":"Clamp both MDF sheets (2400 × 1018 mm) together, edges flush, on trestles with battens underneath – not on the frame, where the jigsaw would cut into the legs.\n- Mark the saw opening from your saw measurements plus 5 mm all round: from the left end to about 873 mm, and from the front edge to about 960 mm. Jigsaw it through both sheets and sand the edges.\n- Separate the sheets. In the lower sheet only, cut the ~200 mm router-body opening, centred 2050 mm along and 300 mm back.\n- Lay the lower sheet on the frame, flush with the front and ends; it overhangs the back of the frame by 18 mm, covering the back panel's top edge. Screw it into every rail every 200–250 mm with 4 × 50 mm screws, heads countersunk below the surface.",
   "warning":"MDF dust is very fine: FFP3 mask and the vac running whenever you cut, sand or rout it.",
   "tools":["Trestles and battens","Jigsaw with a fine blade","Clamps","Drill, countersink bit, driver","Sander, 120 grit"],
   "add":[lower],"fixings":[{"id":"F02","quantity":50}]},
  {"number":9,"title":"Upper top layer",
   "instruction":"Seal the upper sheet's underside and all four edges, and the lower sheet's edges, with two coats of sealer. Let them dry as the tin says.\n- Lay the upper sheet on the lower one, edges flush, and fix it from underneath only with 4 × 30 mm screws on a 300 mm grid – no glue, so it can be replaced.\n- Keep the screws clear of the T-track line (35–65 mm from the front), the dog-hole grid and the router plate area.\n- Don't seal the top surface yet: the groove, dog holes and plate rebate are cut first.",
   "tip":"While the sealer dries, glue the two 450 mm vice-jaw pieces face to face and clamp them overnight, ready for step 10. The model already shows the dog holes, groove and rebate you'll cut later.",
   "tools":["Brush or roller","Drill driver","Clamps (for the vice jaw)"],
   "add":[upper],"fixings":[{"id":"F03","quantity":40},"F11","F20","F10"]},
  {"number":10,"title":"Front vice",
   "instruction":"Plane or sand the faces of the glued outer jaw (76 × 89 × 450 mm) flat.\n- Hold the vice under the front of the top, left edge about 1030 mm from the left end. Mark where its fixed jaw meets the front top rail, and cut a notch with a handsaw and chisel so the jaw's face is flush with the rail's front.\n- Cut CLS packers so the metal jaws sit about 10 mm below the surface. Screw them to the underside of the top with screws no longer than the packer's thickness plus 25 mm, so nothing breaks through the top.\n- Mark the four mounting holes from below. Check the bolt heads will be clear of the T-track groove (35–65 mm from the front) – move the vice back slightly if not.\n- Drill pilot holes up, then from the top counterbore each with a Forstner bit so the head sits below the surface. Drill through for the bolts, drop the coach bolts in from above, and tighten the nuts below.\n- Clamp the outer jaw to the vice's jaw plate, top edge flush with the bench. Drill through the plate's holes and screw it on from behind. Check the quick-release through its full travel.",
   "tools":["Handsaw and chisel","Forstner bit to suit the bolt heads","Drill and bits","Spanners","Clamps","Plane or sander"],
   "add":[vice]+jaw,"fixings":["F07","F18","F16"]},
  {"number":11,"title":"T-track groove and dog holes",
   "instruction":"Rout the T-track groove 50 mm in from the front edge (35–65 mm), from 900 to 2350 mm, 12.5 mm deep (track depth + 0.5 mm), in two or three passes. Sneak up on a snug width with an offcut of track. Don't fit the track yet.\n- Make the drilling guide: glue and clamp two 150 mm CLS offcuts face to face, let the glue set, then drill a 20 mm hole through, square both ways. Make a 1000 × 100 mm MDF template strip marked every 96 mm.\n- Drill the 20 mm dog holes through both layers, with scrap underneath to stop breakout. Rows run 150, 246, 342, 438, 534, 726 and 822 mm back, columns every 96 mm from 1086 mm. This keeps every hole clear of the rails.\n- Leave out the vice area (1030–1630 mm, front 350 mm), the router plate area (1900–2300 mm, front 450 mm) and the saw's outfeed strip (590–690 mm back).\n- Chamfer the top edge of each hole lightly. Cut six 100 mm bench dogs from the dowel and chamfer both ends.",
   "tip":"Check the outfeed strip against your saw's actual blade line before drilling.",
   "tools":["Router, straight bit (8 mm shank), edge guide or batten","Drill, 20 mm lip-and-spur or Forstner bit","Clamps","Hacksaw (for the dowel)","Square"],
   "add":[],"highlight":[upper,lower],"fixings":["F10"]},
  {"number":12,"title":"Router plate rebate and opening",
   "instruction":"Remove the router's plastic sub-base and use it as a template to drill and countersink the plate, centred on its bit opening.\n- Place the plate centred 2050 mm along and 300 mm back. Butt four straight battens tightly round it and screw them down into the waste area (inside the line of the future opening) with 4 × 30 mm screws, then lift the plate out.\n- Set the top-bearing flush-trim bit to exactly the plate's thickness (test on an offcut) and rout the rebate clockwise in shallow passes, the bearing running on the battens.\n- Remove the battens. Mark a line 11 mm in from the rebate edge, drill a starter hole and jigsaw out the centre, leaving a lip for the plate. Square the rebate corners with a chisel only if the plate's corners are square.",
   "tools":["Router, top-bearing flush-trim bit (8 mm shank)","4 straight battens and screws","Drill, countersink","Jigsaw","Chisel"],
   "add":[],"highlight":[upper],"fixings":[{"id":"F03","quantity":4}]},
  {"number":13,"title":"Seal the top",
   "instruction":"All cutting in the top is now done, so seal it in one go.\n- Round over all the outer edges with sandpaper, and vacuum the dust out of the groove and dog holes.\n- Apply two or three coats of sealer to the top surface. Brush it into the T-track groove, the inside of each dog hole and the edges of the plate rebate and opening. Sand lightly with 180 grit between coats.\n- Let it dry fully before fitting anything.",
   "tools":["Brush and roller","Sander or block, 120 and 180 grit","Vacuum"],
   "add":[],"highlight":[upper],"fixings":["F11","F20"]},
  {"number":14,"title":"Fit the T-track, router plate and router",
   "instruction":"Cut the T-track to 1450 mm with a hacksaw, keeping the offcut (about 500 mm) for the router fence, and file the ends smooth. Screw it into the groove with 4 × 16 mm countersunk screws about every 100 mm (or those supplied) – longer ones break through the underside.\n- Screw the router to the plate with the new machine screws, tightening them evenly.\n- Lower the plate and router into the rebate. Lay a straight edge across in several directions and adjust the levelling screws until the plate is flush all round.\n- Check the router hangs freely, with at least 350 mm clear below the top.",
   "tools":["Hacksaw and file","Drill driver","Straight edge","Screwdriver or hex key for the levelling screws"],
   "add":[track,plate,router],"fixings":[{"id":"F14","quantity":15},"F09"]},
  {"number":15,"title":"NVR switch and router fence",
   "instruction":"Screw the NVR paddle switch to the front rail of the router section, where you can knock it off with your knee. Plug the router into it and lock the router's own trigger on. Test it: pull the plug at the wall, restore power, and check the router does not restart until you press the switch.\n- Fence: cut a 600 × 100 mm face and base from the MDF offcut strips, with a 70 mm notch in the middle of each for the bit. Spread wood glue along the base's edge, clamp the face on square, and screw through the face into the base with 4 × 50 mm screws. Glue and screw two triangular offcut braces behind.\n- Make a small open-backed box from offcuts behind the notch, glued and screwed with 4 × 30 mm screws, and fit the 35 mm spigot for the vac. Screw the 500 mm T-track offcut along the fence face with 4 × 16 mm screws.\n- Featherboards: cut two 300 mm CLS offcuts, angle one end at 30°, saw slots about 3 mm apart and 75 mm deep along the grain, and cut a slot for an M6 T-bolt in each.\n- Clamp the fence to the top with F-clamps at each end.",
   "tools":["Jigsaw or saw","Clamps and F-clamps","Drill driver","Combination square","Handsaw or bandsaw (for the featherboard slots)"],
   "add":[nvr]+fence,"fixings":["F17",{"id":"F02","quantity":8},{"id":"F03","quantity":10},{"id":"F14","quantity":6},"F08","F26","F10"]},
  {"number":16,"title":"Saw cleats and shelf",
   "instruction":"Work out the cleat height: cleat top = benchtop height − saw height − 18 mm (802 mm with an 1150 mm top and the guide's 330 mm saw height).\n- Cut two 924 mm cleats from a 2.4 m length. Screw one, front to back, to the inside faces of the left-end legs, and one to the 880 mm legs, with two 5 × 80 mm screws into each leg. Check each is level.\n- Cut the 753 × 924 mm saw shelf from the second OSB sheet. Drill four slotted holes about 10 × 30 mm through its ends where it crosses the cleats, and drill 9 mm holes down through the cleats to match.\n- Lay the shelf on the cleats and bolt it finger-tight for now. You'll fit packers and tighten it in the next step.",
   "tools":["Mitre saw","Tape measure and level","Drill, 9 mm bit (long enough for 89 mm), jigsaw for the slots","Spanners"],
   "add":cleats+[sawshelf],"fixings":["F05",{"id":"F01","quantity":8}]},
  {"number":17,"title":"Install the saw",
   "instruction":"With a helper (about 23 kg), lift the saw onto the shelf with its switch and wheels facing the left end, pushed towards the back.\n- Slide the extension fully out over the front – it must not catch on the legs at 0 or 880 mm.\n- Lay a straight edge from the saw table onto the bench and measure how much packing the shelf needs to bring the saw table 1–2 mm above the bench.\n- Mark the roll cage's mounting holes on the shelf, then lift the saw out. Drill the holes, fit OSB packers between the shelf and the cleats, and bolt the shelf down tight (cut threaded rod to suit the packer stack).\n- Refit the saw and bolt the roll cage down with M8 bolts, large washers and lock nuts. Re-check it's 1–2 mm above the bench along the whole blade line; adjust with thin packers or washers.\n- Cut MDF filler strips for the gaps beside the cast table, set fractionally below its surface, and screw them to offcut battens with 4 × 30 mm screws. Check you can reach the switch and both wheels from the left end without bending.",
   "tip":"There's about 753 mm between the legs for a saw of about 730 mm. Measure your saw before you build step 1 – if it's bigger, move the 880 mm rails and legs to suit.",
   "tools":["Helper","1 m straight edge","Drill, 9 mm bit","Spanners","Hacksaw (threaded rod)","Jigsaw (filler strips)"],
   "add":[saw],"highlight":[saw,sawshelf],"fixings":["F15",{"id":"F03","quantity":10}]},
  {"number":18,"title":"Dust collection and electrics",
   "instruction":"Saw: fit an adaptor to the body port and another to the blade-guard port, sized from your spigot measurements. Join both to a Y-piece with short lengths of hose and jubilee clips.\n- Router: run hose from the router's 35 mm port and from the fence dust box's spigot to the second Y-piece, leaving slack so the fence can move.\n- Clip the hoses along the inside of the back panel every 300 mm with P-clips and 4 × 16 mm screws, clear of the extension, castors and vice.\n- Check the socket is RCD-protected (use a plug-in RCD adaptor if not). Run the saw and the router's NVR switch from separate sockets or a fixed, switched, RCD-protected extension inside the flat-bench section. Clip all cables inside the back panel.\n- Keep the vac on the bottom shelf near the back so its hose reaches both tools.",
   "tools":["Screwdriver","Craft knife (hose)","Drill driver"],
   "add":[],"highlight":[back,shelf],"fixings":["F19","F21","F22","F23","F24",{"id":"F14","quantity":10},"F27"]},
  {"number":19,"title":"Commission and first cuts",
   "instruction":"Do these in order, on scrap:\n- Level the bench on its feet (wheels off the floor).\n- Raise the blade fully and check it's 90° to the table; set the rip fence parallel to the blade.\n- Check the bench is 1–2 mm below the saw table along the whole blade line, then test-rip a 1 m CLS offcut – it should run onto the bench without catching.\n- Check the router plate is flush in four directions and the fence is square to the top; make a 3 mm test groove.\n- Run the vac with each tool and seal any big gaps round the saw with foam strip.\n- Wax the saw table, router plate and top, and buff off.",
   "warning":"Never run the saw or router with the bench on its wheels.",
   "tools":["Combination square","1 m straight edge","1200 mm level"],
   "add":[],"highlight":[saw,router,plate,upper]+feet,"fixings":["F25","F28"]}
 ]
}
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "workbench.json")
with open(out,"w") as f: json.dump(doc,f,indent=1,ensure_ascii=False)
print(len(parts),"parts")
