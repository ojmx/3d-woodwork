# Generates projects/workbench.json from the Budget Workbench Build Guide.
# Change the key numbers below (benchtop height, saw size) and re-run: python3 scripts/make-workbench.py
import json
# ---- Key numbers from "Budget Workbench Build Guide" (Before you start) ----
H = 1000           # benchtop height – chosen for a 198 cm user (see project description)
TOP = 36           # two 18 mm MDF layers
RAIL_Z = 125 + 36  # floor to underside of bottom rails: castor 125 + OSB pad 36
LEG = H - TOP - RAIL_Z   # 778
LEG_TOP = RAIL_Z + LEG   # 939
TR_Z = LEG_TOP - 89      # top rails 850..939
SAW = dict(depth=730, width=920, height=330)   # expected sizes (doc: 730, 880-965, 330)
assert LEG == 803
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
undersaw = part("USHELF","Small shelf under the saw","C05","flat-x",[0,260,RAIL_Z+89])

doc = {
 "format":"woodwork-project/1",
 "project":{
  "name":"Budget workbench – saw, flat bench and router",
  "description":f"2400 × {TOP_D} mm mobile workbench: table saw at the left end, flat bench with dog holes, T-track and vice in the middle, router table at the right. Benchtop height {H} mm (set for a 198 cm user – confirm with the wrist-crease check), legs {LEG} mm. Changes from the build guide: saw section widened to {SB} mm so the saw fits between the legs; saw shelf, bottom shelf and under-saw shelf resized; bottom shelf notched round the legs; top 18 mm deeper to cover the back panel; vice jaw shortened to 450 mm; dog-hole grid and router trimmers placed so no hole lands on a rail.",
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
  {"id":"C05","name":"Small shelf under the saw","material":"osb18","length":SH0,"width":400,"thickness":18,"quantity":1,"notes":"From the back-panel offcut strip. Rests on the bottom cross rails at the left end and the saw/bench boundary."},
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
  {"stock":"CLS 38 × 89 mm, 3.0 m","material":"cls","quantity":1,"cuts":[f"3 × {LEG} legs + 2 × 120 foot-block pieces"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":1,"cuts":[f"1520 front top rail + 1 × {LEG} leg"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":2,"cuts":[f"2 × {LEG} legs","Offcuts (~770): 2 × 300 featherboards from one, 2 × 150 drilling-guide blocks from the other"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":6,"cuts":["2 × 924 cross rails or saw-shelf cleats (10 cross rails + 2 cleats)","One offcut (~530): 2 × 120 foot-block pieces"]},
  {"stock":"CLS 38 × 89 mm, 2.4 m","material":"cls","quantity":1,"cuts":["Spare, for a twisted or split length"],"notes":"10 × 2.4 m in total – 2 fewer than the build guide's 12. Every length allows 3 mm per saw cut and 10 mm to square each end."},
  {"stock":"18 mm MDF, 2440 × 1220","material":"mdf18","quantity":2,"cuts":[f"Merchant cuts each to 2400 × {TOP_D} (top layers)",f"Offcut strips ({1220-TOP_D}): router fence face and base, 600 × 100 each, plus filler strips"]},
  {"stock":"18 mm OSB3, 2440 × 1220","material":"osb18","quantity":1,"cuts":[f"2400 × {LEG} back panel",f"Offcut strip ({1220-LEG}): {SH0} × 400 under-saw shelf + 8 × 120 × 120 castor-pad pieces"]},
  {"stock":"18 mm OSB3, 2440 × 1220","material":"osb18","quantity":1,"cuts":[f"{2400-SH0} × 924 bottom shelf + {SB-127} × 924 saw shelf"]},
  {"stock":"20 mm hardwood dowel, 1 m","material":"dowel20","quantity":1,"cuts":["6 × 100 bench dogs"]}],
 "parts":parts,
 "fixings":[
  {"id":"F01","type":"Wood screw","size":"5 × 80 mm","quantity":110,"joins":s1+legs+toprails+trimmers+cleats+pads,"notes":"Estimate – buy a box of 200. Rail ends, legs through the cross rails, top cross rails, cleats, castor pads. Pre-drill near ends."},
  {"id":"F12","type":"Wood screw","size":"5 × 70 mm","quantity":38,"joins":legs+["BR-F","BR-B","TR-B","TR-F"]+blocks,"notes":"Long rails and top rails into the legs (rail + leg is only 76 mm, so 80 mm would poke through), and laminating the foot blocks."},
  {"id":"F13","type":"Wood screw","size":"5 × 120 mm","quantity":8,"joins":blocks+["BR-F","BR-B"],"notes":"Foot blocks to the bottom rail, 2 per block (89 mm rail + 31 mm into the block)."},
  {"id":"F02","type":"Wood screw","size":"4 × 50 mm","quantity":150,"joins":[back,lower,shelf,undersaw]+pads,"notes":"Estimate – back panel every 150 mm, lower top every 200–250 mm, shelves."},
  {"id":"F03","type":"Wood screw","size":"4 × 30 mm","quantity":40,"joins":[upper,lower],"notes":"Upper layer from below on a 300 mm grid: 12 mm bite, stops 6 mm below the surface."},
  {"id":"F14","type":"Countersunk wood screw","size":"4 × 16 mm","quantity":16,"joins":[track,upper],"notes":"T-track, about one every 100 mm. Only 23.5 mm of MDF under the groove, so a 30 mm screw would break through. Use the track's own screws if supplied."},
  {"id":"F04","type":"M8 coach bolt, washer, nut","size":"M8 × 50 mm (to confirm)","quantity":16,"joins":castors+pads,"notes":"4 per castor. 50 mm if every hole clears the rails; 140 mm for any hole that also passes through a rail. Confirm against the castor's top plate (size, hole spacing, hole diameter, thickness)."},
  {"id":"F05","type":"M8 bolt, large washer, nylon lock nut","size":"M8 × 130 mm, or 1 m of M8 threaded rod","quantity":4,"joins":[sawshelf]+cleats,"notes":"Saw shelf slots: 18 mm shelf + 89 mm cleat + any 18 mm OSB packers. Length depends on the packer stack, known only when levelling the saw – threaded rod cut to length avoids guessing."},
  {"id":"F15","type":"M8 bolt, large washer, nylon lock nut","size":"M8 × 50 mm (to confirm)","quantity":4,"joins":[saw,sawshelf],"notes":"Saw roll cage to the shelf. Confirm the cage's thickness and hole diameter at the stand's mounting points."},
  {"id":"F06","type":"M12 levelling foot + 4-prong T-nut","size":"M12, 100 mm thread","quantity":4,"joins":feet+blocks,"notes":"The blocks end 85 mm above the floor, so a 60 mm thread can't reach it. Fit the T-nut in the underside of the block, with a clearance hole above for the thread."},
  {"id":"F07","type":"M10 coach bolt, washer, nut","size":"M10 × 100–120 mm (to confirm)","quantity":4,"joins":[vice,upper,lower],"notes":"About 29 mm of top (after the head recess) + packers + vice flange + washer, nut and 2–3 threads. Confirm from the vice: flange-to-jaw-top height, flange thickness, hole size (some take M12)."},
  {"id":"F16","type":"Countersunk wood screw","size":"5 × 40 mm (to confirm)","quantity":4,"joins":jaw+[vice],"notes":"Vice jaw plate into the CLS outer jaw. Confirm against the jaw plate's thickness and hole size."},
  {"id":"F08","type":"M6 hex bolt, washer, wing nut","size":"M6 × 60 mm","quantity":6,"joins":[track],"notes":"T-bolts. 60 mm suits the 38 mm CLS featherboards; check what the other four will hold, and that the track takes M6 heads."},
  {"id":"F09","type":"Countersunk machine screw","size":"Thread to match the sub-base screw, about 8–10 mm longer","quantity":4,"joins":[router,plate],"notes":"New length = original − sub-base thickness + plate thickness."},
  {"id":"F17","type":"Pan-head wood screw","size":"4 × 25 mm (to confirm)","quantity":4,"joins":[nvr,"TR-F"],"notes":"NVR switch to the front rail. Confirm against the switch's mounting holes."},
  {"id":"F10","type":"PVA wood glue, D3","size":"1 litre","quantity":1,"joins":[]},
  {"id":"F11","type":"MDF sealer or varnish","size":"1 litre","quantity":1,"joins":[upper,lower]}],
 "steps":[
  {"number":1,"title":"Base frame","instruction":"Stage 1. Cut the parts: the two 2400 mm long rails from 3.0 m lengths, and four 924 mm cross rails from 2.4 m lengths, two per length (see the cutting plan in the Cut list tab). Square both ends of every piece.\n- On a flat floor, stand the long rails on edge, 1000 mm apart outside to outside. Set the cross rails between them at 0, 880, 1800 and 2400 mm (880 rather than the guide's 800 – it widens the saw section so the saw fits between the legs).\n- At each joint, spread PVA on the end of the cross rail, then pre-drill and drive two 5 × 80 mm screws through the long rail into it.\n- While the glue is still wet (about 10 minutes), square the frame: diagonals equal within 2 mm. Then add a third screw at each joint.","add":s1,"fixings":[{"id":"F01","quantity":24},"F10"],"tip":"Check the 924 mm against your actual rails before cutting all four. Glue in end grain adds little strength – the screws do the work – but it stops the joints creaking."},
  {"number":2,"title":"Castor pads and castors","instruction":"Glue the 120 × 120 mm OSB pieces in pairs to make four 36 mm pads. Glue and screw one under each corner, turn the frame over, and bolt a castor through each pad with four M8 coach bolts.","add":pads+castors,"fixings":["F04",{"id":"F01","quantity":16},"F10"]},
  {"number":3,"title":"Foot blocks and levelling feet","instruction":"Cut eight 120 mm pieces from CLS offcuts (see the cutting plan). Spread PVA on one face of each pair and press them together to make each 76 mm block. Fix one under the bottom long rail beside each castor, about 150 mm in from the corner.\n- Screw the two layers together with 5 × 70 mm screws, then fix each block up into the rail with two 5 × 120 mm screws.\n- Drill a clearance hole through the block, hammer the M12 T-nut into the underside, and screw the foot (100 mm thread) in from below. A 60 mm thread can't reach the floor from these blocks.\n- Turn the frame upright, wind the feet down until the wheels just lift, and level it both ways with the 1200 mm level.","add":blocks+feet,"fixings":["F06",{"id":"F12","quantity":8},"F13","F10"],"tip":"Mark the floor round each foot with tape so you can return to the same level spot."},
  {"number":4,"title":"Legs","instruction":"Stage 2. Cut all eight legs to your leg length from the 3.0 m and 2.4 m lengths in the cutting plan, and check they match.\n- Stand each leg inside the base frame against the long rail, at 0, 880, 1800 and 2400 mm, 89 mm face along the bench. The legs at 880 go on the bench side of their cross rail.\n- Two 5 × 70 mm screws through the long rail (an 80 mm screw would poke through the leg) and two 5 × 80 mm screws through the cross rail.\n- Before screwing, spread PVA on the two faces of the leg that touch the long rail and the cross rail.\n- Check each leg plumb on two faces before the glue grabs (about 10 minutes).","add":legs,"fixings":[{"id":"F12","quantity":16},{"id":"F01","quantity":16},"F10"]},
  {"number":5,"title":"Top rails and router trimmers","instruction":"Cut the 2400 mm back top rail from a 3.0 m length, the 1520 mm front top rail from a 2.4 m length, and six more 924 mm rails from 2.4 m lengths (four top cross rails, two router trimmers).\n- Screw the 2400 mm back top rail to the outside of the back legs, flush with their tops. Fit the 1520 mm front top rail from 880 to 2400 mm only. Use 5 × 70 mm screws into the legs.\n- Top cross rails at 880 (fixed on the bench side of the 880 legs, so it's clear of the saw body), 1340, 1800 and 2400 mm – none at the left end.\n- Router trimmers with their left faces at 1883 and 2180 mm, either side of the plate centre at 2050 mm. These positions keep every dog hole clear of the rails.","add":toprails+trimmers,"fixings":[{"id":"F12","quantity":14},{"id":"F01","quantity":26}],"warning":"Leave the saw section's front top rail and left-end top cross rail out – the saw's controls and extension need the space."},
  {"number":6,"title":"Back panel","instruction":"Cut the OSB to 2400 mm × leg length. Glue and screw it to the back of the frame every 150 mm with 4 × 50 mm screws. Cut the 150 mm hose hole behind the router bay, about 200 mm up. Re-check the diagonals of each section.","add":[back],"fixings":[{"id":"F02","quantity":60},"F10"],"tip":"Don't skip this – the back panel is what stops the frame racking."},
  {"number":7,"title":"Lower top layer","instruction":"Stage 3. Clamp both MDF sheets (2400 × 1018 mm) together on the frame, flush with the front and ends so the back overhangs the frame by 18 mm to cover the back panel, and jigsaw the saw opening through both, from your saw measurements plus 5 mm clearance.\n- Cut the ~200 mm router-body opening in the lower sheet only, centred 2050 mm along and 300 mm back.\n- Screw the lower sheet into every rail every 200–250 mm with countersunk 4 × 50 mm screws.","add":[lower],"fixings":[{"id":"F02","quantity":50}],"tip":"The model already shows the dog holes; you drill those in step 9."},
  {"number":8,"title":"Upper top layer","instruction":"Seal the upper sheet's underside and edges (two coats) and the lower sheet's edges. Lay it on, edges flush, and fix it from underneath only with 4 × 30 mm screws on a 300 mm grid – no glue, so it can be replaced.\n- Keep screws clear of the dog holes, T-track groove and router plate.\n- Seal the top (2–3 coats, 180 grit between) and round over the edges.","add":[upper],"fixings":[{"id":"F03","quantity":40},"F11"],"warning":"MDF dust is very fine: FFP3 mask and the vac running whenever you cut, sand or rout it."},
  {"number":9,"title":"T-track and dog holes","instruction":"Stage 4. Rout the T-track groove 50 mm in from the front edge, 900–2350 mm, so the track sits about 0.5 mm below the surface. Screw the track in with 4 × 16 mm countersunk screws (or those supplied) – longer ones break through the underside.\n- Make the CLS drilling guide and 96 mm template strip.\n- Drill 20 mm dog holes on the 96 mm grid, starting 150 mm back and 1086 mm from the left end. This start point keeps every hole clear of the rails underneath.\n- Leave out the vice area (1030–1630 mm, front 350 mm), the router plate area and the saw's outfeed strip.","add":[track],"highlight":[track,upper],"fixings":["F14","F08"],"tip":"The outfeed strip (no holes) is about 590–690 mm from the front, as in the guide's top view – check it against your saw's actual blade line."},
  {"number":10,"title":"Saw cleats and shelf","instruction":"Stage 5. Cleat top = benchtop height − saw height − 18 mm (652 mm with a 1000 mm top and the guide's 330 mm saw height).\n- Cut the two 924 mm cleats from a 2.4 m length. Screw a cleat front to back on the inside faces of the legs at the left end and at 880 mm; check each is level.\n- The shelf is 753 × 924 mm, fitting between the legs.\n- Slot four holes in the shelf ends, lay it on the cleats and bolt finger-tight.","add":cleats+[sawshelf],"fixings":["F05",{"id":"F01","quantity":8}]},
  {"number":11,"title":"Install the saw","instruction":"With a helper (about 23 kg), lift the saw in with its switch and wheels facing the left end, pushed towards the back.\n- Slide the extension fully out – it must not catch on the legs.\n- Pack the shelf until the saw table is 1–2 mm above the bench along the blade line, then tighten.\n- Bolt the roll cage down, fit MDF filler strips, and check you can reach the switch and wheels from the left end.","add":[saw],"highlight":[saw,sawshelf],"fixings":["F15"],"tip":"With the section widened to 880 mm there is about 753 mm between the legs for a saw of about 730 mm. Measure your saw before cutting the rails – if it's bigger, move the 880 mm rails and legs to suit."},
  {"number":12,"title":"Router plate and router","instruction":"Stage 6. Drill the plate to match the router's sub-base. Rout the rebate in the upper layer with battens and a flush-trim bit to exactly the plate's thickness, then jigsaw the centre leaving a 10–12 mm lip.\n- Screw the router to the plate, drop it in, and level it flush with the levelling screws.\n- Check at least 350 mm clear below the top.","add":[plate,router],"highlight":[plate,router,upper],"fixings":["F09"]},
  {"number":13,"title":"NVR switch and router fence","instruction":"Screw the NVR paddle switch to the front rail of the router section where you can knock it off with your knee. Lock the router's own trigger on and test: after a power cut it must not restart.\n- Make the fence: 600 × 100 mm face and base with a 70 mm notch, glued and screwed into an L, braced, with a dust box and T-track.\n- Make two CLS featherboards (not drawn).","add":[nvr]+fence,"fixings":["F17",{"id":"F02","quantity":8},"F10"]},
  {"number":14,"title":"Front vice","instruction":"Stage 7. Cut the two 450 mm pieces from the long-rail offcuts and glue them face to face into a 76 × 89 mm outer jaw (shortened from 600 mm so it stays clear of the saw section).\n- Position the vice under the front of the top, left edge about 1030 mm from the left end (150 mm in from the saw section); notch the front rail so the fixed jaw is flush.\n- Pack it so the metal jaws sit about 10 mm below the surface, recess the bolt heads and bolt through with M10 coach bolts.\n- Fix the outer jaw, top edge flush with the bench, and check the quick-release.","add":[vice]+jaw,"fixings":["F07","F16","F10"]},
  {"number":15,"title":"Storage, dust and electrics","instruction":"Stage 8. Notch the 1539 × 924 mm bottom shelf round the six legs (89 × 38 mm each) and screw it onto the bottom cross rails from 861 to 2400 mm. Fit the 861 × 400 mm shelf under the saw.\n- Saw: adaptors on both ports to a Y-piece, hose clipped along the back panel.\n- Router: router port and fence dust box to a second Y-piece.\n- RCD-protected supply; clip all cables inside the back panel.","add":[shelf,undersaw],"fixings":[{"id":"F02","quantity":40}]},
  {"number":16,"title":"Commission and first cuts","instruction":"Stage 9, on scrap and in this order:\n- Level the bench on its feet (wheels off the floor).\n- Blade 90° to the table; rip fence parallel.\n- Bench 1–2 mm below the saw along the whole blade line; test rip a 1 m CLS offcut.\n- Router plate flush in four directions; fence square; 3 mm test groove.\n- Run the vac with each tool; wax the saw table, plate and top.","add":[],"highlight":[saw,router,plate,upper]+feet,"warning":"Never run the saw or router with the bench on its wheels."}
 ]
}
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "workbench.json")
with open(out,"w") as f: json.dump(doc,f,indent=1,ensure_ascii=False)
print(len(parts),"parts")
