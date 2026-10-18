import json
C="from S-001; confirm on the car"
parts=[
 {"id":"PT655","link":"","support":"","cad":"","note_add":"S-001 p24 (G-04): switched feed LgW comes through the stereo/deck position G-03 from LR (X-04 20 A, ACC), illumination RG 3.4 W, LG to the power antenna relay; speakers LG/LW (front LH) and LY/LR (front RH) on a 4-pole plug; DIN cord to the main amp. Shaft-type radio, not DIN size (src-wrighthere-stereo). confirm: what bridges G-03 on a GS with no tape deck."},
 {"id":"PT656","link":"","support":"","cad":"","note_add":"Knobs pull off the radio shafts; the 1980 manual removes the knobs, then the shaft nuts and bezel (S-045 section 15, other-car)."},
 {"id":"PT657","link":"","support":"","cad":"","note_add":"Joins the radio to the main amplifier (S-001 p24 'DIN CODE' between G-04 and G-08); carries the rear-channel signal. Pinout for '82 not given; 1985 layout recorded as other-car."},
 {"id":"PT658","link":"","support":"","cad":"","note_add":"Radio case ground; S-001 p24 draws the radio grounded through its case, not a harness pin. confirm the earth point on the car."},
 {"id":"PT659","link":"","support":"","cad":"","note_add":""},
 {"id":"PT660","link":"","support":"","cad":"","note_add":"S-001 p24 (G-08): power L from connector G-07 (LR, X-04 20 A), outputs LR/LO to rear LH (G-09) and LW/LB to rear RH (G-10); drives only the rear speakers, the radio drives the fronts. 1985 manual's equivalent 'System 3' puts the 5 W x 2 amp under the rear storage area (S-002 15-63, other-car)."},
 {"id":"PT661","link":"","support":"","cad":"","note_add":"The '82 GS wiring (S-001 p24) shows only one amplifier, the 5 W x 2 main amp; no front power amp appears, so this part is likely not on a '82 GS. confirm on the car."},
 {"id":"PT662","link":"","support":"","cad":"","note_add":"Driven directly by the radio: LH G-05 LG/LW, RH G-06 LY/LR (S-001 p24), LH through connector X-02."},
 {"id":"PT663","link":"","support":"","cad":"","note_add":"No first-gen grille listed at Atkins Rotary (Sept 2026); used only."},
 {"id":"PT664","link":"","support":"","cad":"","note_add":"The '82 brochure gives two-way coaxial rear speakers only to the GSL (S-004 p15), so the GS rear is most likely the 5 in single cone 0000-81-0643. Driven by the main amp: LH G-09 LR/LO, RH G-10 LW/LB (S-001 p24). confirm on the car."},
 {"id":"PT665","link":"","support":"","cad":"","note_add":"Catalogue fig 6680A-2 (S-005 BI p105) draws 66975 running from the dash round the cabin to the rear speakers; it carries the amp-to-rear-speaker circuits LR/LO/LW/LB of S-001 p24. confirm."},
 {"id":"PT666","link":"","support":"","cad":"","note_add":"Drawn in the FB331..633361- inset of fig 6680A-2 (S-005 BI p105) next to the amplifier."},
 {"id":"PT667","link":"","support":"","cad":"","note_add":"Catalogue fig 6680A-2 (S-005 BI p105) draws the diode (67242A) plugged into the harness at the HEAD LAMP RETRACTOR MOTOR, so the two sit one at each pop-up motor, filed under audio (likely radio noise suppression). confirm on the car."},
]
def s(part,cat,item,value,unit,src,page,conf,applies,note):
    return dict(part=part,category=cat,item=item,value=value,unit=unit,source=src,page=page,confidence=conf,applies=applies,note=note)
specs=[
 s("PT655","Lighting","Radio illumination lamp","3.4","W","S-001","p20 (Section E)","primary","","fed RG from the combination switch tail circuit, not the dimmed RL bus; confirm the bulb in the unit"),
 s("PT655","Electrical","Supply fuse (X-04, shared with power antenna relay and main amp)","20","A","S-001","p24 (Section G)","primary","","L (ACC) bus -> X-04 20 A -> LR"),
 s("PT655","Electrical","Speakers in the GS standard system (AM/FM stereo radio with 4 speakers, power amplifier and fader control)","4","count","S-004","p15","primary","","1982 US brochure, RX-7 GS standard equipment"),
 s("PT655","Electrical","AM antenna trimmer adjustment: ACC, antenna fully extended, tune a weak station near","1400","kHz","S-002","Section 15, 15-66 and 15-71","primary","other-car","1985 manual; turn the trimmer screw for maximum sensitivity; the '82 unit's trimmer position not documented, confirm"),
 s("PT655","Electrical","Back-up (memory) lead check: voltage while cranking and running higher than about","8","V","S-002","Section 15, 15-74","primary","other-car","1985 electronic-tuner only; the '82 full-control radio has no back-up lead in S-001 p24"),
 s("PT660","Electrical","Rated output per channel","5","W","S-005","BI p105 (6680A-2, 66920A)","primary","","Clarion 0000-81-142C, 5 W x 2, '81 & '82 GS"),
 s("PT660","Electrical","Output channels","2","count","S-005","BI p105 (6680A-2, 66920A)","primary","","rear LH and rear RH (S-001 p24)"),
 s("PT661","Electrical","Rated output per channel","25","W","S-005","BI p105 (6680A-2, 66920E)","primary","","Clarion 0000-81-0287-83, 25 W x 2; listed GS & GSL without a year"),
 s("PT661","Electrical","Output channels","2","count","S-005","BI p105 (6680A-2, 66920E)","primary","",""),
 s("PT662","Electrical","Speaker nominal size, dual cone","4","in","S-005","BI p105 (6680A-2, 66960C)","primary","","about 102 mm nominal trade size; confirm cut-out on the car"),
 s("PT662","Electrical","Speaker power rating, nominal (25 W max quoted)","5","W","src-rx7club-oem-amps","thread","unverified","other-car","forum post about first-gen OEM speakers, year not stated; measure"),
 s("PT662","Electrical","Speaker check: impedance across + and - of one channel equals the speaker's rated impedance; infinite to body","","ohm","S-002","Section 15, 15-67 and 15-71","primary","other-car","1985 manual procedure; rated impedance not printed anywhere found; measure"),
 s("PT664","Electrical","Rear speaker nominal size, single cone (0000-81-0643)","5","in","S-005","BI p105 (6680A-2, 66970)","primary","","one of two alternatives; GS most likely per S-004 p15; confirm"),
 s("PT664","Electrical","Rear speaker nominal size, coaxial (0000-81-5216-01)","6.5","in","S-005","BI p105 (6680A-2, 66970)","primary","","the alternative; S-004 p15 lists 2-way coaxial rears for GSL"),
 s("PT657","Electrical","DIN cord to rear amp, 1985 pinout: 1 out R-R+, 2 battery (amp), 3 out R-L+, 4 out R-R-, 5 out R-L-, 6 ground, E shield","6","pins+shield","S-002","Section 15, 15-64 and 15-65","primary","other-car","1985 AM/FM-MPX tuner to rear amp (System 3); '82 pinout not documented; confirm"),
 s("PT667","Electrical","Diodes fitted","2","count","S-005","BI p105 (6680A-2, 67242A)","primary","","one per head lamp retractor motor per the figure inset; confirm"),
]
def t(part,term,func,inside,wire,to,page,note=C):
    return dict(part=part,terminal=term,function=func,inside=inside,wire=wire,to=to,source="S-001",page=page,note=note)
g="p24 (Section G)"
terms=[
 t("PT655","LgW (3-pole)","switched +12 V supply","to the power switch; when ON also feeds the LG antenna-relay contact","LgW","G-03 stereo position, which passes LR (X-04 20 A, ACC) through its switch",g,C+"; on a GS with no deck, what joins LR to LgW at G-03 is unknown"),
 t("PT655","RG","illumination +","3.4 W lamp to case ground","RG","combination switch E-01 tail circuit (Section E p20)",g),
 t("PT655","LG (3-pole)","power antenna up signal","power switch contact, live while radio ON","LG","X-02 -> G-01 power antenna relay coil",g),
 t("PT655","LG (4-pole)","front LH speaker output","output stage, left","LG","X-02 -> G-05 front LH speaker (also G-11, unused with main amp)",g,C+"; polarity not marked"),
 t("PT655","LW","front LH speaker output","output stage, left","LW","X-02 -> G-05 front LH speaker (also G-11, unused with main amp)",g,C+"; polarity not marked"),
 t("PT655","LY","front RH speaker output","output stage, right","LY","G-06 front RH speaker (also G-11, unused with main amp)",g,C+"; polarity not marked"),
 t("PT655","LR (4-pole)","front RH speaker output","output stage, right","LR","G-06 front RH speaker (also G-11, unused with main amp)",g,C+"; same colour as the LR supply, different circuit"),
 t("PT655","DIN","line out to main amp","rear-channel signal","","PT657 DIN cord -> G-08 main amp",g),
 t("PT655","case","ground","","","radio earth wire PT658 / body",g),
 t("PT660","L","+12 V supply","","L","G-07 connector -> LR -> X-04 20 A (ACC)",g),
 t("PT660","LR","rear LH speaker output","","LR","G-09 rear LH speaker",g,C+"; polarity not marked"),
 t("PT660","LO","rear LH speaker output","","LO","G-09 rear LH speaker",g,C+"; polarity not marked"),
 t("PT660","LW","rear RH speaker output","","LW","G-10 rear RH speaker",g,C+"; polarity not marked"),
 t("PT660","LB","rear RH speaker output","","LB","G-10 rear RH speaker",g,C+"; polarity not marked"),
 t("PT660","DIN","signal input from radio","","","PT657 DIN cord -> G-04 radio",g),
 t("PT662","LH: LG","voice coil","coil","LG","radio G-04 via X-02",g,C+"; G-05"),
 t("PT662","LH: LW","voice coil","coil","LW","radio G-04 via X-02",g,C+"; G-05"),
 t("PT662","RH: LY","voice coil","coil","LY","radio G-04",g,C+"; G-06"),
 t("PT662","RH: LR","voice coil","coil","LR","radio G-04",g,C+"; G-06"),
 t("PT664","LH: LR","voice coil","coil","LR","main amp G-08",g,C+"; G-09"),
 t("PT664","LH: LO","voice coil","coil","LO","main amp G-08",g,C+"; G-09"),
 t("PT664","RH: LW","voice coil","coil","LW","main amp G-08",g,C+"; G-10"),
 t("PT664","RH: LB","voice coil","coil","LB","main amp G-08",g,C+"; G-10"),
]
sources=[
 dict(key="src-rx7club-oem-amps",title="RX7Club 1st-Generation forum - RX7 OEM amps thread",kind="forum",covers="first-gen factory Clarion amps (25 W units, '84-'85) and OEM speaker rating 5 W nominal / 25 W max, 4 in front replacements",url="https://www.rx7club.com/1st-generation-specific-1979-1985-18/rx7-oem-amps-970085/",format="html",credibility="tertiary",obtained="no",local_path="",note="mostly '84-'85 cars"),
 dict(key="src-wrighthere-stereo",title="Wright-Here.net - First Gen RX-7 Stereo Upgrades",kind="web",covers="factory 4 in front speakers, shafted radio plus smaller-than-DIN deck opening",url="http://wright-here.net/cars/rx7/mods/RX7stereo.html",format="html",credibility="tertiary",obtained="no",local_path="",note="written about a '79"),
]
out=dict(parts=parts,specs=specs,terminals=terms,sources=sources,cad=[])
json.dump(out,open('/tmp/claude-1000/-home-crash-docs-storage-Rx7/acf76826-620d-44e5-9317-8ed93a3e1a01/scratchpad/research/electrical-30.json','w'),indent=1)
print(len(specs),len(terms))
