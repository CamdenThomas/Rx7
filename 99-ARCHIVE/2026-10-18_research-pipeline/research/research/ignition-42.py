import json
P="/tmp/claude-1000/-home-crash-docs-storage-Rx7/acf76826-620d-44e5-9317-8ed93a3e1a01/scratchpad/research/ignition-42.json"
AT="Atkins Rotary 360-832-1990, Dan@Atkinsrotary.com (https://www.atkinsrotary.com/contact-us/)"
MT="Mazdatrix 562-426-7960, mazdatrix.inc@gmail.com (https://www.mazdatrix.com)"
parts=[
 {"id":"PT013","link":"https://www.atkinsrotary.com/81-85-Rx7-Ignition-Coil-8245-18-100.html","support":"","cad":"","note_add":"Genuine Mazda coils are no longer made; Atkins sells an aftermarket NGK coil under 8245-18-100 for all 1980-85 12A/13B. S-001 Section B: trailing coil B-18 (BW +, YG -), leading coil B-19 (BW +, YL -); confirm on the car."},
 {"id":"PT014","link":"https://www.atkinsrotary.com/81-85-Rx7-Distributor-N249-18-200A-NLA.html","support":"","cad":"sketchfab-99115a3a","note_add":"Leading timing is set by rotating the housing on its lock nut, trailing timing by moving the trailing vacuum unit on its screws (S-002 p.5-36, S-006 p.44). Atkins lists a rebuilt 1981-85 unit as N249-18-200A (NLA)."},
 {"id":"PT015","link":"https://www.atkinsrotary.com/80-85-Rx7-Distributor-Cap-8245-24-310B-9U.html","support":"","cad":"","note_add":"Atkins sells 8245-24-310B for all 1980-85 rotaries at 57.00 USD; Mazdatrix lists it as 24-310B-8245 at 58.32 USD."},
 {"id":"PT016","link":"https://mazdatrix.com/product/ign-rotor-all-rotary-80-85/","support":"","cad":"","note_add":"Standard Motor Products JR87 crosses to 8245-24-303A (RockAuto)."},
 {"id":"PT017","link":"","support":"","cad":"","note_add":"The 16,000 ohm +/-40% lead limit is per 1 m (39.37 in) of lead (S-002 p.5-37). On 1981 cars the leading leads had black boots and the trailing leads blue (S-006 p.44); confirm on the car."},
 {"id":"PT018","link":"","support":"","cad":"","note_add":""},
 {"id":"PT019","link":"","support":"","cad":"","note_add":"NGK stock number for BR8EQ-14 is 2329."},
 {"id":"PT256","link":"https://www.atkinsrotary.com/81-85-Rx7-Distributor-Pickup-Coil-and-Breaker-Plate-N236-24-314.html","support":AT,"cad":"","note_add":"N236-24-314 is sold as pick-up coil and breaker plate for all 1981-85 RX-7 (Atkins 330.00 USD, out of stock; Mazdatrix 253.86 USD). Each pick-up coil's two leads run straight into its igniter (S-001 Section B)."},
 {"id":"PT257","link":"","support":MT,"cad":"","note_add":"The air gap is measured between the signal rotor's protrusion and the pick-up coil core (S-002 p.5-35)."},
 {"id":"PT258","link":"https://mazdatrix.com/product/ign-igniter-used-rx7-81-85-style/","support":MT,"cad":"","note_add":"Aftermarket replacement Standard Motor Products LX-642 (obsolete) crosses to E30124910; Mazdatrix sells used, tested igniters at 135.00 USD. Trailing igniter B-20 (YG, BW), leading B-21 (YL, BW) per S-001; confirm on the car."},
 {"id":"PT259","link":"","support":MT,"cad":"","note_add":""},
 {"id":"PT260","link":"","support":MT,"cad":"","note_add":"The trailing vacuum unit's position on its attaching screws sets trailing timing (S-002 p.5-36; S-006 p.44)."},
 {"id":"PT261","link":"","support":MT,"cad":"","note_add":"Capacity 0.24-0.30 uF (S-038 T:3). Single BW lead (B-22) to the ignition feed, case to ground (S-001 Section B); confirm on the car."},
 {"id":"PT262","link":"","support":MT,"cad":"","note_add":""},
]
S1="S-001"; P1="PDF p.12-13 (Section B)"
def sp(part,cat,item,value,unit,src,page,conf,applies,note):
    return dict(part=part,category=cat,item=item,value=value,unit=unit,source=src,page=page,confidence=conf,applies=applies,note=note)
specs=[
 sp("PT261","Ignition","Condenser capacity","0.24-0.30","uF","S-038","T:3 (PDF p.5)","primary","",""),
 sp("PT014","Ignition","Ignition timing mark location","Eccentric shaft pulley; leading mark yellow, trailing mark red, read against the indicator pin on the front cover","","S-038,S-006,S-002","S-038 T:3; S-006 PDF p.34 (printed 44); S-002 p.5-35","primary","","Location is from S-038 (1982); the colours are from S-006 (1981) and the indicator pin from S-002 (1985)."),
 sp("PT014","Ignition","Timing adjustment method","Leading: loosen the distributor lock nut and rotate the housing. Trailing: loosen the trailing vacuum unit's attaching screws and move the unit","","S-002,S-006","S-002 p.5-36; S-006 PDF p.34 (printed 44)","primary","other-car","1985 and 1981 manuals give the same method; no 1982 source opened states it."),
 sp("PT014","Ignition","Distributor installation alignment","Set leading yellow mark on the pulley to the indicator pin; align tally marks on housing and driven gear; turn the housing until the signal rotor protrusion aligns with the pick-up core; tighten lock nut","","S-002","p.5-35","primary","other-car","1985 procedure."),
 sp("PT256","Ignition","Pick-up coil signal test","DC ammeter (max graduation 1 mA) across the coupler terminals; the needle must move when a screwdriver on the magnet core is quickly pulled away; test leading and trailing","","S-002","p.5-34","primary","other-car","1985 procedure; resistance values are on the distributor (PT014)."),
 sp("PT257","Ignition","Air gap remedy","If the gap between the signal rotor protrusion and pick-up core is out of spec, replace the pick-up coil and bearing assembly or the distributor drive shaft","","S-002","p.5-35","primary","other-car","The 0.5-0.9 mm figure is already recorded on PT014 from S-038."),
 sp("PT258","Ignition","Igniter check","Bench circuit with a 12 V test lamp of less than 10 W; switching ON and OFF quickly must make the lamp flash; test each igniter","","S-002","p.5-37","primary","other-car","1985 procedure."),
 sp("PT258","Ignition","Replacement Standard Motor Products LX-642: ratings and interchange","12 V; one connector, male blade terminals; bolt-on; made in Japan; interchange Beck/Arnley 1800041, Delphi DS10035, Kem E5007, ACDelco 88921543 / E1952A, Airtex 6H1162, Wells 55-1662, Duralast JA1098, Mazda E30124910; obsolete","","src-wrenchmonkey-lx642","product page","secondary","",""),
 sp("PT015","Ignition","Distributor cap inspection","Cracks, carbon tracks, burnt and corroded terminals; worn centre contact","","S-002","p.5-33","primary","other-car","1985 procedure."),
 sp("PT015","Ignition","Replacement YEC YD306","Listed for Mazda 8245-24-310B, RX-7","","src-ebay-yd306","product page","secondary","",""),
 sp("PT016","Ignition","Distributor rotor inspection","Cracks; excessive burning at the end of the metal strip","","S-002","p.5-33","primary","other-car","1985 procedure."),
 sp("PT016","Ignition","Replacement Standard Motor Products JR87: construction and interchange","Plastic body, aluminium contact, push-on, black; interchange 824524303A, 12329681, JR87T, N32218V05","","src-rockauto-jr87","moreinfo pk=46521","secondary","",""),
 sp("PT017","Ignition","High-tension lead handling","Do not puncture leads with a probe; remove from plugs by grasping and twisting the moulded cap, never by pulling the cord","","S-002","p.5-37 to 5-38","primary","other-car","1985 procedure."),
 sp("PT017","Ignition","High-tension lead boot colours","Leading: black boot; trailing: blue boot","","S-006","PDF p.34 (printed 44)","primary","other-car","1981 training manual; confirm on the car."),
 sp("PT013","Ignition","Replacement NGK coil sold as 8245-18-100","Aftermarket NGK coil sold by Atkins as a replacement for 1980-85 12A/13B; 77.25 USD","","src-atkins-coil","product page","secondary","","OEM Mazda coils are no longer made."),
 sp("PT256","Ignition","Replacement Mazda N236-24-314 (pick-up coil and breaker plate)","Fits 1981-85 RX-7 12A; Atkins 330.00 USD (out of stock), Mazdatrix 253.86 USD","","src-atkins-pickup","product page","secondary","","N236-24-314 is the catalogue's alternative number; Mazdatrix listing via src-mazdatrix-ign."),
 sp("PT019","Identity","NGK stock number","2329 (BR8EQ-14)","","src-wrenchmonkey-br8eq14","product page","secondary","",""),
]
def t(part,term,fn,inside,wire,to,note="from S-001; confirm on the car"):
    return dict(part=part,terminal=term,function=fn,inside=inside,wire=wire,to=to,source=S1,page=P1,note=note)
terms=[
 t("PT013","T +","Trailing coil (B-18) positive feed","primary winding supply","BW","Ignition switch IG via BY and the 15 A fuse on X-04, shared BW bus with leading coil, igniters, condenser, emission control unit B and choke & check relay","from S-001; ring terminal on the coil per the B-18 connector view; confirm on the car"),
 t("PT013","T -","Trailing coil (B-18) negative","primary winding, switched to ground by the trailing igniter","YG","Igniter (T) B-20; tachometer (Section C); emission control unit terminal A (B-01)"),
 t("PT013","T HT","Trailing coil high-tension tower","secondary winding output","","Distributor cap centre (trailing) via coil wire","HT lead, no colour code; from S-001 symbol; confirm on the car"),
 t("PT013","L +","Leading coil (B-19) positive feed","primary winding supply","BW","Same BW ignition feed as the trailing coil","from S-001; ring terminal on the coil per the B-19 connector view; confirm on the car"),
 t("PT013","L -","Leading coil (B-19) negative","primary winding, switched to ground by the leading igniter","YL","Igniter (L) B-21"),
 t("PT013","L HT","Leading coil high-tension tower","secondary winding output","","Distributor cap centre (leading) via coil wire","HT lead, no colour code; from S-001 symbol; confirm on the car"),
 t("PT258","B-20 YG","Trailing igniter switched output","switches trailing coil negative to ground on the pick-up signal (inferred from the circuit)","YG","Trailing coil (B-18) negative"),
 t("PT258","B-20 BW","Trailing igniter supply","power supply","BW","Ignition BW feed"),
 t("PT258","B-21 YL","Leading igniter switched output","switches leading coil negative to ground on the pick-up signal (inferred from the circuit)","YL","Leading coil (B-19) negative"),
 t("PT258","B-21 BW","Leading igniter supply","power supply","BW","Ignition BW feed"),
 t("PT258","GND","Igniter ground","ground","","Ground (drawn to earth, no colour given)","from S-001; the 1985 check (S-002 p.5-37) also shows a ground terminal; confirm on the car"),
 t("PT258","PU","Pick-up inputs","two leads per pick-up coil into its igniter","","Pick-up coils (PT256), inside the distributor","internal, no colour given; from S-001; confirm on the car"),
 t("PT256","2 leads (each coil)","Pick-up coil signal","magnetic pick-up winding","","Its igniter (trailing B-20 / leading B-21), inside the distributor","internal, no colour given; from S-001; confirm on the car"),
 t("PT261","B-22 BW","Condenser lead","capacitor to case","BW","Ignition BW feed (radio-noise suppression)"),
 t("PT261","case","Condenser case","capacitor other plate","","Ground"),
]
def src(key,title,kind,covers,url,fmt,cred,note=""):
    return dict(key=key,title=title,kind=kind,covers=covers,url=url,format=fmt,credibility=cred,obtained="no",local_path="",note=note)
sources=[
 src("src-atkins-coil","Atkins Rotary - 80-85 RX-7 Ignition Coil (8245-18-100)","web","PT013 replacement coil, fitment, price","https://www.atkinsrotary.com/81-85-Rx7-Ignition-Coil-8245-18-100.html","html","secondary"),
 src("src-atkins-pickup","Atkins Rotary - 81-85 RX-7 Distributor Pickup Coil & Breaker Plate (N236-24-314)","web","PT256 fitment, price","https://www.atkinsrotary.com/81-85-Rx7-Distributor-Pickup-Coil-and-Breaker-Plate-N236-24-314.html","html","secondary"),
 src("src-atkins-cap","Atkins Rotary - 80-85 RX-7 Distributor Cap (8245-24-310B)","web","PT015 fitment, price; links rotor 8245-24-303A","https://www.atkinsrotary.com/80-85-Rx7-Distributor-Cap-8245-24-310B-9U.html","html","secondary"),
 src("src-atkins-dist","Atkins Rotary - 81-85 RX-7 Rebuilt Distributor (N249-18-200A, NLA)","web","PT014 rebuilt unit, fitment","https://www.atkinsrotary.com/81-85-Rx7-Distributor-N249-18-200A-NLA.html","html","secondary"),
 src("src-mazdatrix-ign","Mazdatrix - Coils, Igniters, Distributor Parts","web","PT013/PT015/PT256/PT258 listings and prices","https://mazdatrix.com/product-category/ignition-2/coils-igniters-distributor-parts/","html","secondary"),
 src("src-mazdatrix-rotor","Mazdatrix - Ignition Rotor, all rotary 80-85 (8245-24-303A)","web","PT016 genuine rotor, price","https://mazdatrix.com/product/ign-rotor-all-rotary-80-85/","html","secondary"),
 src("src-mazdatrix-igniter","Mazdatrix - Ignition Igniter used, RX-7 81-85 style","web","PT258 used tested igniter","https://mazdatrix.com/product/ign-igniter-used-rx7-81-85-style/","html","secondary"),
 src("src-wrenchmonkey-lx642","The Wrench Monkey - Standard Motor Products LX-642 Ignition Control Module","web","PT258 replacement ratings and interchange","https://www.thewrenchmonkey.ca/brands/standard-motor-products/lx642","html","secondary"),
 src("src-rockauto-jr87","RockAuto - Standard Motor Products JR87 distributor rotor","web","PT016 replacement construction and interchange","https://www.rockauto.com/en/moreinfo.php?pk=46521&cc=1192250&pt=7136","html","secondary"),
 src("src-ebay-yd306","eBay product - YEC YD306 distributor cap for Mazda 824524310B","web","PT015 replacement","https://www.ebay.com/p/1129563398","html","tertiary"),
 src("src-wrenchmonkey-br8eq14","The Wrench Monkey - NGK BR8EQ-14 spark plug","web","PT019 NGK stock number","https://www.thewrenchmonkey.ca/brands/ngk/br8eq14","html","secondary"),
]
json.dump(dict(parts=parts,specs=specs,terminals=terms,sources=sources,cad=[]),open(P,"w"),indent=1)
print(len(parts),len(specs),len(terms),len(sources))
