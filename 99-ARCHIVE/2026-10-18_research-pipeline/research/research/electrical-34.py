import json
C="from S-001; confirm on the car"
parts=[
 {"id":"PT698","link":"","support":"","cad":"","note_add":"S-001 Section D p18 draws the rear washer motor (D-04) and rear wiper on the 1982 US diagram; the rear wiper is recorded as gone from the car (D-097), so the tank may be absent - confirm."},
 {"id":"PT699","link":"","support":"","cad":"","note_add":""},
 {"id":"PT700","link":"","support":"","cad":"","note_add":""},
 {"id":"PT701","link":"https://www.amazon.com/Mazda-1410-67-530-Windshield-Washer-Pump/dp/B00KWEZZRW","support":"","cad":"","note_add":"S-001 D-04: 2-pin, LB feed (ACC-side L bus, X-04 10 A rear wiper fuse) and L to the rear wiper & washer switch, which grounds it. 1410-67-530 is still listed as a genuine Mazda washer pump (shared with 626/B-series)."},
 {"id":"PT702","link":"","support":"","cad":"","note_add":""},
 {"id":"PT703","link":"https://www.amazon.com/Mazda-1981-1985-window-washer-1480-67-510/dp/B017N3PWSQ","support":"","cad":"","note_add":"New OEM 1480-67-510 rear window washer nozzle listed for 1981-85 RX-7."},
 {"id":"PT708","link":"https://www.atkinsrotary.com/81-83-Rx7-Ignition-Switch-BA24-66-155A.html","support":"","cad":"","note_add":"S-001: WR in (1.25 sq main link), ACC out L, IG out BY, ST out via 0.5 sq fusible link to BY (inhibitor switch, A/T). BA24-66-155A is NLA at Atkins; BA14-66-151A suggested as substitute; forum says the 84-85 switch fits with one extra wire and different plug colours."},
 {"id":"PT709","link":"","support":"","cad":"","note_add":"S-001 H-03: normally open, closed with key in the cylinder; joins LY (constant, X-04 15 A) to G at the Control Processing Unit (X-16), which sounds the key reminder buzzer."},
 {"id":"PT816","link":"","support":"","cad":"","note_add":"S-001 H-12 (luggage compartment light switch): single RB wire from the 5 W luggage lamp; the switch closes to body ground when the hatch opens."},
 {"id":"PT832","link":"https://parts.medcentermazda.com/p/Mazda_1986_626/SWITCH--GLOVE-TRAY/105320788/0305-60-690.html","support":"","cad":"","note_add":"S-001 H-02: BL (from the 3.4 W glove box lamp) and a ring-terminal B to ground (X-02, X-13). 0305-60-690 is still catalogued by Mazda dealers (as the 1986 626 glove tray switch)."},
 {"id":"PT849","link":"","support":"","cad":"","note_add":"S-001 H-10 auto clock: 4-cavity connector B (ground), RG (illumination, light switch), LY (constant, X-04 15 A, keeps time), GY (ignition, X-04 10 A, display)."},
]
S=[]
def s(part,cat,item,value,unit,src,page,conf,applies,note):
    S.append(dict(part=part,category=cat,item=item,value=value,unit=unit,source=src,page=page,confidence=conf,applies=applies,note=note))
s("PT708","Electrical","Key positions","OFF, ACC, IG, ST","","S-001","10, 26","primary","","switch symbol on Section A and H pages")
s("PT708","Electrical","Supply fusible link (main, X-07)","1.25","mm2","S-001","26","primary","","WR from battery via 1.25 sq link to X-08")
s("PT708","Electrical","Start circuit fusible link (X-09)","0.5","mm2","S-001","10","primary","","ST output -> 0.5 sq link -> BY to inhibitor switch and starter")
s("PT708","Electrical","IG output fuse to alternator excitation (X-04)","15","A","S-001","10","primary","","BY -> 15 A -> BW to alternator A-08; charging-starting.md lists 7.5 A - page 10 image reads 15A, confirm on the fuse block")
s("PT708","Electrical","IG output fuse to GY bus (X-04)","10","A","S-001","26","primary","","BY -> 10 A -> GY")
s("PT708","Electrical","ACC output fuse to front wiper (X-04)","10","A","S-001","18","primary","","L -> 10 A -> LB")
s("PT708","Electrical","ACC output fuse to rear wiper/washer (X-04)","10","A","S-001","18","primary","","L -> second 10 A -> LB rear")
s("PT708","Electrical","ACC output fuse to LO bus (X-04)","20","A","S-001","26","primary","","L -> 20 A -> LO (glove box light, seat belt light); OEM-RECORD lists LO as WR constant - page 26 draws it from the switch ACC side, confirm")
s("PT708","Electrical","Continuity ACC (1980 switch)","C-E","","S-045","15:10 (pdf p12), Fig 15-32","primary","other-car","1980 terminal letters/colours A BY, B YB, C WR, D BW, E L, F RB, G B, H YB")
s("PT708","Electrical","Continuity ON (1980 switch)","C-D-E; F-H","","S-045","15:10 (pdf p12)","primary","other-car","")
s("PT708","Electrical","Continuity START (1980 switch)","C-D-A-B; F-G","","S-045","15:10 (pdf p12)","primary","other-car","E (ACC) is open in START")
s("PT708","Electrical","Continuity LOCK (1985 switch)","H-I","","S-002","15-14","primary","other-car","H-I is the 1985 key reminder contact (closed with key in)")
s("PT708","Electrical","Continuity ACC (1985 switch)","D-G; H-I","","S-002","15-14","primary","other-car","")
s("PT708","Electrical","Continuity ON (1985 switch)","D-E-F-G; H-I","","S-002","15-14","primary","other-car","")
s("PT708","Electrical","Continuity START (1985 switch)","B-C; A-D-E-F; H-I","","S-002","15-14","primary","other-car","")
s("PT708","Electrical","Replacement Mazda BA14-66-151A: substitute for NLA BA24-66-155A","BA14-66-151A","","src-atkins-ignsw","web","secondary","","Atkins lists BA24-66-155A NLA at 225 USD, says BA14-66-151A may work")
s("PT708","Electrical","Replacement Mazda 1984-85 ignition switch: fits 1981-85","one extra wire, different plug colours","","src-rx7club-ignsw","web","unverified","","forum statement")
s("PT709","Electrical","Contact type","normally open, closed with key inserted","","S-001","26","primary","","H-03 symbol")
s("PT709","Electrical","Supply fuse (LY, X-04 room)","15","A","S-001","26","primary","","constant-hot")
s("PT709","Electrical","CPU input (1985: pin N, G wire, IG key reminder switch)","N","","S-002","15-12","primary","other-car","1982 wire also G to CPU X-16 per S-001 p26")
s("PT701","Electrical","Supply fuse (X-04, rear wiper/washer)","10","A","S-001","18","primary","","on ACC-side L bus")
s("PT701","Electrical","Test: voltage at LB with ignition ON","12","V","S-002","15-46","primary","other-car","1985 wire colours LB/L match S-001 1982")
s("PT701","Electrical","Test: ground L with LB live","motor must run, else replace","","S-002","15-46","primary","other-car","")
s("PT849","Electrical","Memory supply fuse (LY, X-04)","15","A","S-001","26","primary","","constant-hot")
s("PT849","Electrical","Ignition supply fuse (GY, X-04)","10","A","S-001","26","primary","","")
s("PT816","Electrical","Switched load: luggage compartment light","5","W","S-001","26","primary","","H-11 on LY 15 A")
s("PT816","Electrical","Contact type","closes to body ground when hatch open","","S-001","26","primary","","single-wire RB, case grounded")
s("PT832","Electrical","Switched load: glove box light","3.4","W","S-001","26","primary","","H-01 on LO 20 A")
s("PT832","Electrical","Contact type","closes to ground when glove box open","","S-001","26","primary","","BL and ring-terminal B")
T=[]
def t(part,term,fn,inside,wire,to,page,src="S-001",note=C):
    T.append(dict(part=part,terminal=term,function=fn,inside=inside,wire=wire,to=to,source=src,page=page,note=note))
t("PT708","C","battery feed","common contact arm","WR","X-07 1.25 sq fusible link -> battery +, via X-08","10, 26",note="colour from S-001; letter C from 1980 S-045 Fig 15-32; confirm on the car")
t("PT708","E","ACC","joined to C in ACC and ON","L","X-04 10 A (front wiper LB), 10 A (rear wiper/washer), 20 A (LO)","18, 26",note="colour from S-001; letter E from 1980 S-045; confirm on the car")
t("PT708","D","IG","joined to C in ON and START","BY","X-04 15 A -> BW alternator; X-04 10 A -> GY bus","10, 26",note="S-001 labels IG output BY; 1980 S-045 shows D as BW; confirm on the car")
t("PT708","A","ST","joined to C in START","BY","X-09 0.5 sq fusible link -> inhibitor switch A-06 -> BW starter","10",note="colour BY after the link from S-001, BY at A per 1980 S-045; confirm on the car")
t("PT709","G","switched output","closes to LY with key in","G","Control Processing Unit X-16 (key reminder buzzer)","26")
t("PT709","LY","supply","","LY","X-04 15 A room fuse (constant)","26")
t("PT709","3rd","not used","","","","26",note="marked not used on S-001 connector view; confirm on the car")
t("PT701","LB","feed","motor +","LB","X-03 -> X-04 10 A rear wiper/washer fuse (L bus from ACC)","18")
t("PT701","L","switched ground","motor -","L","X-03 -> X-12 -> X-11 -> LW at rear wiper & washer switch D-06 -> B ground","18")
t("PT849","B","ground","","B","X-02 -> X-13 body ground","26")
t("PT849","RG","illumination","display dimming / lamp","RG","light switch E-01 via X-02","26")
t("PT849","LY","memory supply","","LY","X-04 15 A (constant) via X-02","26")
t("PT849","GY","ignition supply","","GY","X-04 10 A IG bus via X-12","26")
t("PT816","RB","switched ground","contact to case/body when hatch open","RB","luggage compartment light H-11 (5 W, LY feed)","26")
t("PT832","BL","lamp side","","BL","glove box light H-01 (3.4 W, LO feed)","26")
t("PT832","B","ground","ring terminal","B","X-02 -> X-13 body ground","26")
src=[
 dict(key="src-atkins-ignsw",title="Atkins Rotary - 81-83 RX7 Ignition Switch BA24-66-155A (NLA)",kind="web",covers="PT708 availability and substitute",url="https://www.atkinsrotary.com/81-83-Rx7-Ignition-Switch-BA24-66-155A.html",format="html",credibility="secondary",obtained="yes",local_path="",note="225 USD, out of stock"),
 dict(key="src-rx7club-ignsw",title="RX7Club - Ignition switch wiring help (1st gen)",kind="forum",covers="PT708 84-85 switch interchange",url="https://www.rx7club.com/1st-generation-specific-1979-1985-18/ignition-switch-wiring-help-1139329/",format="html",credibility="tertiary",obtained="yes",local_path="",note=""),
 dict(key="src-amazon-1410-67-530",title="Amazon - Mazda 1410-67-530 washer pump",kind="web",covers="PT701 listing",url="https://www.amazon.com/Mazda-1410-67-530-Windshield-Washer-Pump/dp/B00KWEZZRW",format="html",credibility="tertiary",obtained="no",local_path="",note="found by search; not opened"),
 dict(key="src-amazon-1480-67-510",title="Amazon - Mazda RX-7 1981-1985 rear window washer nozzle 1480-67-510",kind="web",covers="PT703 listing",url="https://www.amazon.com/Mazda-1981-1985-window-washer-1480-67-510/dp/B017N3PWSQ",format="html",credibility="tertiary",obtained="no",local_path="",note="found by search; not opened"),
 dict(key="src-medcenter-0305-60-690",title="Med Center Mazda - 0305-60-690 switch, glove tray",kind="catalogue",covers="PT832, PT816 part number still catalogued",url="https://parts.medcentermazda.com/p/Mazda_1986_626/SWITCH--GLOVE-TRAY/105320788/0305-60-690.html",format="html",credibility="secondary",obtained="no",local_path="",note="found by search; not opened"),
]
json.dump(dict(parts=parts,specs=S,terminals=T,sources=src,cad=[]),open("/tmp/claude-1000/-home-crash-docs-storage-Rx7/acf76826-620d-44e5-9317-8ed93a3e1a01/scratchpad/research/electrical-34.json","w"),indent=1)
print(len(S),len(T))
