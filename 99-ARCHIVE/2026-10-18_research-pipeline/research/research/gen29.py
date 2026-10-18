import json
C="from S-001; confirm on the car"
parts=[
 {"id":"PT646","link":"https://www.atkinsrotary.com/81-83-Rx7-Power-Window-Switch-FA03-66-350A.html","support":"","cad":"","note_add":"On 1982 power-window cars each door has its own 4-pin switch (I-06 LH: RL, B, GL, BL; I-07 RH: R, B, G, BL) on a 30 A IG fuse (S-001 p28); FA03-66-350A is one switch that serves either side, still sold new (Atkins, 2026)."},
 {"id":"PT647","link":"https://www.1aauto.com/mazda-rx-7-horns/mo-c/516-99","support":"","cad":"","note_add":"Single-wire horn: GY from the horn relay F-16, grounded through its bracket; shares the 15 A fuse with the stop lights (S-001 p22). The 1980 manual sets each horn to 3.0 +/- 0.5 A at 12 V with its adjusting screw."},
 {"id":"PT648","link":"https://www.1aauto.com/mazda-rx-7-horns/mo-c/516-99","support":"","cad":"","note_add":"Single-wire horn: GY from the horn relay F-16, grounded through its bracket; shares the 15 A fuse with the stop lights (S-001 p22). Which of F-09/F-10 is the low tone is not shown in S-001; confirm on the car."},
 {"id":"PT649","link":"","support":"","cad":"","note_add":"The 1982 system (S-001 p14, section B): main switch B-31 on a 10 A IG fuse (Br) feeds BrB to the unit B-25 and the actuator B-28; stop B-26 and clutch B-27 switches (Br/RY) cancel; set/coast/resume on the combination switch B-30; vehicle speed switch B-29 (BR)."},
 {"id":"PT650","link":"","support":"","cad":"","note_add":"A vacuum servo with three solenoid coils (VAC, VENT 1, VENT 2) on a common BrB feed (S-001 p14; coil names from the 1985 manual)."},
 {"id":"PT651","link":"","support":"","cad":"","note_add":"The actuator inner cable pulls the carburettor throttle lever; free play is set at an adjusting nut (1985 manual 15-51)."},
 {"id":"PT652","link":"","support":"","cad":"","note_add":"14-cavity connector B-25 (13 wires, one cavity unused) (S-001 p14); the 1985 manual tests it through its 13-pin plug with the ACC checker 49 9200 010."},
 {"id":"PT653","link":"","support":"","cad":"","note_add":"Three momentary contacts SET (BY), COAST (RW) and RESUME (BrW), each to a common B ground, at connector B-30 (S-001 p14)."},
 {"id":"PT654","link":"","support":"","cad":"","note_add":"The main switch it caps carries a 3.4 W indicator lamp (S-001 p14)."},
]
S=[]
def sp(part,cat,item,val,unit,src,page,conf,app,note): S.append(dict(part=part,category=cat,item=item,value=val,unit=unit,source=src,page=page,confidence=conf,applies=app,note=note))
for p in ("PT647","PT648"):
  sp(p,"Electrical","Horn current (adjusted)","3.0","A","S-045","80RX7_15_Body_Electrical.pdf p15:5 (PDF p7)","primary","other-car","tolerance +/- 0.5 A at 12 V; set with the adjusting screw, each horn separately, tone checked as a pair. 1980 manual; no 1982 figure found in S-038")
  sp(p,"Electrical","Circuit fuse (shared with stop lights)","15","A","S-001","p22 (section F)","primary","","GW from the 15 A fuse feeds relay F-16; horns sound on GY")
sp("PT646","Electrical","Power window circuit fuse","30","A","S-001","p28 (section I)","primary","","X-04 30 A fuse, BW from ignition switch IG in, BL out to both switches; not fitted on this car")
sp("PT646","Electrical","Supply at switch connector, ignition ON","battery voltage","V","S-002","Section 15 p15-37","primary","other-car","measure BL to body ground; B must show continuity to ground. 1985 manual (one 6-pin switch there, not the 1982 pair of 4-pin switches)")
sp("PT650","Electrical","Actuator solenoid coil resistance (a-b, a-c, a-d)","25-35","ohm","S-002","Section 15 p15-53","primary","other-car","a = common; 1985 manual. 1982 actuator FA43-66-310B not confirmed identical")
sp("PT650","Electrical","Actuator test with ACC checker: engine speed held","2000-3000","rpm","S-002","Section 15 p15-51","primary","other-car","slide switch H, check switch ON with engine running; release above 4000 rpm (p15-53). Needs the ACC checker 49 9200 010")
sp("PT651","Engine","Actuator cable free play (12A)","7-13","mm","S-002","Section 15 p15-51","primary","other-car","pressed lightly at the cable with 100-200 g; set at the adjusting nut. 13B: 6-11 mm")
sp("PT652","Electrical","Cruise control unit fuse","10","A","S-001","p14 (section B)","primary","","X-04 10 A fuse from BW (IG) feeds Br to main switch, stop switch and clutch switch")
sp("PT652","Electrical","Unit connector","14","cavities","S-001","p14 (section B)","primary","","B-25, 13 wires, one cavity marked not used")
sp("PT654","Lighting","Main switch indicator lamp","3.4","W","S-001","p14 (section B)","primary","","lamp inside the C.C. main switch B-31, grounded on B. The 1985 main switch has two 1.4 W lamps (S-002 15-49)")
T=[]
def t(part,term,fn,ins,wire,to,src,page,note=C): T.append(dict(part=part,terminal=term,function=fn,inside=ins,wire=wire,to=to,source=src,page=page,note=note))
# horns
for p,ref in (("PT647","F-09/F-10"),("PT648","F-09/F-10")):
  t(p,"+ (single spade)","feed from horn relay","horn coil and contact breaker to the case","GY","horn relay F-16 output, spliced to both horns","S-001","p22-23","from S-001; which horn (F-09 LH or F-10 RH) is high tone is not shown; confirm on the car")
  t(p,"case","ground","coil return","","body through the mounting bracket","S-001","p22","not a wire; from S-001; confirm on the car")
# power window switches 1982
for side,conn,mot,pairs in (("LH","I-06","I-09 LH motor via I-08",[("RL","motor lead","RL","LH motor (RL becomes R at I-08)"),("GL","motor lead","GL","LH motor (GL becomes G at I-08)")]),("RH","I-07","I-11 RH motor via I-10",[("R","motor lead","R","RH motor"),("G","motor lead","G","RH motor")])):
  t("PT646",f"{conn} BL ({side})","+12 V switched (IG)","feeds the up/down contacts","BL",f"30 A fuse X-04 via X-12/X-11; LH and RH switches share BL through {('I-06/I-07')}","S-001","p28")
  t("PT646",f"{conn} B ({side})","ground","rest contacts: both motor leads to ground when released","B","X-11, X-02, ground X-13","S-001","p28","rest-to-ground reading is from the 1985 check (S-002 15-37) and the S-001 symbol; confirm on the car")
  for term,fn,w,to in pairs:
    t("PT646",f"{conn} {term} ({side})",fn,"to BL in one direction, to B otherwise; which lead is UP not shown",w,to,"S-001","p28")
# cruise actuator B-28
t("PT650","B-28 BrB","+12 V common from main switch","common end of VAC, VENT 1, VENT 2 coils","BrB","C.C. main switch B-31 via X-11/X-12, also unit B-25","S-001","p14")
for w,coil in (("Br","VAC"),("BrY","VENT 1"),("BrR","VENT 2")):
  t("PT650",f"B-28 {w}",f"{coil} coil, switched to ground by the unit",f"{coil} solenoid coil (25-35 ohm to common, 1985)",w,"cruise control unit B-25","S-001","p14",f"colour from S-001; coil name from the 1985 diagram S-002 15-49 (other year); confirm on the car")
# unit B-25
for w,fn,to in (("BrB","power from main switch","C.C. main switch B-31 / actuator common"),("B","ground","X-13 ground"),("W","brake signal (stop lamp feed)","stop light switch, section F"),("RY","cancel input from stop and clutch switches","B-26 stop switch and B-27 clutch switch (Br fed)"),("BY","SET","combination switch B-30"),("RW","COAST","combination switch B-30"),("BrW","RESUME","combination switch B-30"),("BR","vehicle speed pulses","vehicle speed switch B-29 (in the speedometer), other side to ground"),("Br","VAC coil drive","actuator B-28"),("BrY","VENT 1 coil drive","actuator B-28"),("BrR","VENT 2 coil drive","actuator B-28"),("BL","A/T start/inhibitor signal","X-17; BY from section A on A/T cars"),("*","not used","")):
  t("PT652",f"B-25 {w}",fn,"",("" if w=="*" else w),to,"S-001","p14","from S-001; BL function read from a dashed 'for A/T' line, uncertain; confirm on the car" if w=="BL" else C)
# set switch B-30
for w,fn in (("BY","SET"),("RW","COAST"),("BrW","RESUME")):
  t("PT653",f"B-30 {w}",fn,f"momentary contact joins {w} to B when pushed/turned to {fn}",w,f"cruise control unit B-25 {w}","S-001","p14")
t("PT653","B-30 B","common ground","common side of all three contacts","B","X-13 ground","S-001","p14")
# main switch B-31 under system
t("PT649","B-31 Br","main switch feed","switch input","Br","10 A fuse X-04 (IG, BW) via X-11/X-12","S-001","p14","main switch FA03-66-340 terminals; from S-001; confirm on the car")
t("PT649","B-31 BrB","main switch output","closed when ON; also feeds the 3.4 W indicator lamp","BrB","unit B-25 and actuator B-28","S-001","p14","main switch FA03-66-340 terminals; from S-001; confirm on the car")
t("PT649","B-31 B","ground","indicator lamp return","B","ground","S-001","p14","main switch FA03-66-340 terminals; from S-001; confirm on the car")
src=[{"key":"src-atkins-fa0366350a","title":"Atkins Rotary - 81-83 Rx7 Power Window Switch (FA03-66-350A)","kind":"web","covers":"PT646 fitment (1981-83, either side, two per car), price 102 USD","url":"https://www.atkinsrotary.com/81-83-Rx7-Power-Window-Switch-FA03-66-350A.html","format":"html","credibility":"secondary","obtained":"yes","local_path":"","note":"read 2026-09-25"}]
json.dump({"parts":parts,"specs":S,"terminals":T,"sources":src,"cad":[]},open("/tmp/claude-1000/-home-crash-docs-storage-Rx7/acf76826-620d-44e5-9317-8ed93a3e1a01/scratchpad/research/electrical-29.json","w"),indent=1)
print(len(S),len(T))
