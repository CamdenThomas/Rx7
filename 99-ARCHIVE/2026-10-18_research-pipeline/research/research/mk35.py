import json
OUT='/tmp/claude-1000/-home-crash-docs-storage-Rx7/acf76826-620d-44e5-9317-8ed93a3e1a01/scratchpad/research/engine-35.json'
S=[]
def sp(part,cat,item,value,unit,src,page,conf='primary',applies='',note=''):
    S.append(dict(part=part,category=cat,item=item,value=value,unit=unit,source=src,page=page,confidence=conf,applies=applies,note=note))
T38='S-038'
# PT001
sp('PT001','Engine','Exhaust port timing','opens 75 deg BBDC, closes 38 deg ATDC','',T38,'T:1',note='1985 manual S-002 p.1-3 gives the same for the 12A.')
sp('PT001','Engine','Engine oil grade (1982 Technical Data)','API SD or SE','',T38,'T:2',note='The 1980 and 1985 manuals add SF.')
sp('PT001','Engine','Engine oil viscosity by outside temperature','above -10 C (15 F): 20W-40 or 20W-50; -25 to 30 C (-13 to 86 F): 10W-30; above -25 C (-13 F): 10W-40 or 10W-50; below -20 C (-4 F): 5W-20; below 0 C (32 F): 5W-30','',T38,'T:2')
sp('PT001','Engine','Tension bolts, number fitted','17 (16 x 1015-10-451B plus 1 x 1015-10-452A), each with seal washer 0839-10-455','',  'S-005','fig 1040A-1, EC-027-25 to EC-027-27',note='Torque is already recorded. S-002 p.1-47 (1985, other-car wording): renew the sealing washers at overhaul, oil the threads, tighten gradually in the sequence shown; the 12A has no bolt No. 11.')
# PT003
sp('PT003','Engine','Oil filter type','Full flow, cartridge','',T38,'T:2')
sp('PT003','Engine','Oil filter relief (bypass) valve opening pressure','80-120 (11-17)','kPa (psi)',T38,'T:2',note='1985 manual S-002 p.2-4 gives 100 kPa (14 psi) for the 12A.')
sp('PT003','Capacities','Oil held in the filter','0.3 (0.32 US qt)','L',  'S-002','p.2-4',applies='other-car',note='1985 12A figure; no 1982 source gives it.')
sp('PT003','Engine','Filter fitting','Oil the rubber seal, screw on hand tight, then about 1/8 turn more with a band-type wrench (a chain wrench can deform the filter)','',  'S-002','p.2-5',applies='other-car',note='The 1985 text heads this "12B engine", evidently the 12A; 1985 wording.')
sp('PT003','Engine','Replacement FRAM PH3593A: thread','M20x1.5','',  'src-rockauto-fram-ph3593a','RockAuto more-info page',conf='secondary',note='The filter linked on the part row; describes the replacement, check it fits the 1982 filter body.')
sp('PT003','Engine','Replacement FRAM PH3593A: outside diameter','3.016','in','src-rockauto-fram-ph3593a','RockAuto more-info page',conf='secondary')
sp('PT003','Engine','Replacement FRAM PH3593A: height','3.390','in','src-rockauto-fram-ph3593a','RockAuto more-info page',conf='secondary')
sp('PT003','Engine','Replacement FRAM PH3593A: gasket ID / OD / thickness','2.125 / 2.422 / 0.203','in','src-rockauto-fram-ph3593a','RockAuto more-info page',conf='secondary',note='Silicone anti-drainback valve.')
# PT004
sp('PT004','Electrical','Mounting position','Screwed into the rear housing','',  'S-002','p.2-5',applies='other-car',note='1985 manual; check on the car.')
sp('PT004','Electrical','Thread into the engine','1/8 in BSP (not NPT)','',  'src-rx7club-sender-thread','post by Jeff20B',conf='secondary',note='Forum statement, not measured; an NPT aftermarket sender needs a BSP-to-NPT adapter. Check on the car.')
sp('PT004','Electrical','Gauge check: resistance put in place of the sender for each reading','0 psi: open circuit; first mark: 196.7; 60 psi: 141.2; 110 psi: 102.6','ohm','S-002','p.15-20 to 15-21',applies='other-car',note='1985 combination meter (scale to 110 psi) checked with checker 49 0839 285 on the BrY lead; indication error allowed is twice the needle width; if the gauge reads right the sender is at fault. The 1982 gauge scale is not recorded; check.')
sp('PT004','Electrical','Oil pressure test','Remove the sender and fit oil pressure gauge 49 0187 280 in its hole; engine warm','',  'S-002','p.2-5',applies='other-car',note='Pressures to expect are already recorded on the engine.')
# PT005 none
# PT060
sp('PT060','Engine','Replacement Atkins ARE115: contents','3 mm cross-section O-ring kit: water jacket seals, Viton rotor O-rings, dowel pin O-rings, rear stationary gear seal, front cover O-ring, front and rear main seals, distributor O-ring, tension bolt seals','',  'src-atkins-are115','product page',conf='secondary',note='Atkins lists it against Mazda 1757-23-040.')
sp('PT060','Engine','Fitting the rotor housing sealing rubbers','Vaseline (never grease) on new O-rings and sealing rubbers; the wider white line of the inner sealing rubber faces the combustion chamber; seam at the position shown; do not stretch; fit the protector behind the inner sealing rubber at overhaul','',  'S-002','p.1-44 and 1-46',applies='other-car')
# housings
for pid,name,w in (('PT063','Front housing','40 (1.575)'),('PT062','Intermediate housing','50 (1.969)'),('PT064','Rear housing','60 (2.362)')):
    sp(pid,'Engine','Width, standard',w,'mm (in)',T38,'T:1')
    sp(pid,'Engine','Distortion (warp) limit','0.04 (0.0016)','mm (in)',T38,'T:1',note='S-038 prints "0.40 mm (0.0016 in)"; the inch figure and S-002 p.1-31 give 0.04 mm. Checked with a straight edge.')
    sp(pid,'Engine','Wear limit, rotor sliding surface (stepped wear by side seal)','0.10 (0.0039)','mm (in)',T38,'T:1',note='S-002 p.1-31: dial indicator on gauge body 49 0727 570; outside the oil seal tracing mark.')
    sp(pid,'Engine','Stepped wear limit inside the oil seal tracing mark / by the oil seal','0.01 (0.0004) / 0.02 (0.0008)','mm (in)','S-002','p.1-32',applies='other-car')
sp('PT061','Engine','Width, standard','70 (2.7559)','mm (in)',T38,'T:1')
sp('PT061','Engine','Max difference in width','0.06 (0.0024)','mm (in)',T38,'T:1',note='S-002 p.1-34: micrometer at four points; point A against the least of B, C and D. Also check the chromium-plated surface for scoring or flaking.')
# PT065
sp('PT065','Engine','Pressure control valve spring, free length','73.0 (2.874)','mm (in)',T38,'T:2',note='S-038 lists it as the front cover pressure control valve (operating pressure already on the engine); this catalogue plunger, spring and plug are taken to be that valve. Check.')
sp('PT065','Engine','Pressure control valve spring, free length (1985 12A)','69.6 (2.74), spring and cap bolt painted yellow','mm (in)','S-002','p.2-11',applies='other-car',note='Differs from the 1982 figure; the catalogue lists a new spring N231-14-273 from 1983 (EC-028-01).')
# gears / bearings
sp('PT066','Engine','Fitting','Align the slot in the gear flange with the dowel pin in the front housing; main bearing removed and fitted with puller and installer 49 0813 235','',  'S-002','p.1-33',applies='other-car')
sp('PT067','Engine','Fitting','New O-ring with a thin coat of vaseline in the gear groove, sealing agent on the gear flange, slot aligned with the rear housing dowel pin, then tighten the attaching bolts; tool 49 0813 235','',  'S-002','p.1-33 to 1-34',applies='other-car')
for pid in ('PT068','PT069'):
    sp(pid,'Engine','Main bearing clearance, standard','0.04-0.08 (0.0016-0.0031)','mm (in)',T38,'T:1',note='Bearing bore less eccentric shaft main journal diameter.')
    sp(pid,'Engine','Main bearing clearance, wear limit','0.10 (0.0039)','mm (in)',T38,'T:1')
    sp(pid,'Engine','Replacement method','Press out without the adaptor ring; press in with the adaptor ring, bearing lug aligned with the slot in the stationary gear, until the adaptor touches the gear flange; tool 49 0813 235','',  'S-002','p.1-33',applies='other-car')
sp('PT070','Engine','Fitting','Tap in square on a hardwood block, never directly with a hammer; no lubricant or sealant on the outer surface; oil the lip before fitting the flywheel or counterweight','',  'S-002','p.1-40, 1-47, 1-48',applies='other-car',note='The 1985 manual says the rear oil seal sits in the rear stationary gear.')
sp('PT071','Engine','Fitting','New O-ring on the front housing oil passage, gasket 8527-10-641, then tighten the cover bolts; oil the front oil seal','',  'S-002','p.1-51',applies='other-car',note='Gasket number from S-005 EC-027-33.')
sp('PT072','Engine','Fitting','Tap in square on a hardwood block, never directly with a hammer; no lubricant or sealant on the outer surface; oil the lip on assembly','',  'S-002','p.1-40, 1-51',applies='other-car')
sp('PT076','Engine','Oil level','Between the F and L marks','',  'S-002','p.2-5',applies='other-car')
sp('PT077','Engine','Oil pan bolt torque','8-11 (6-8)','N-m (ft-lb)',T38,'T:7',note='S-002 p.2-9: tighten little by little in turn.')
sp('PT077','Engine','Oil pan sealing','Continuous 4-6 mm (0.16-0.24 in) bead of silicone sealer 8527-77-739, ends overlapped; with a gasket, bead under and sealer on top','',  'S-002','p.2-9',applies='other-car',note='The 1982 catalogue lists the same sealant 8527-77-739 in this figure (EC-028-04).')
# eccentric shaft
sp('PT079','Engine','Eccentricity of rotor journal','15.0 (0.5906)','mm (in)',T38,'T:1')
sp('PT079','Engine','Main journal diameter','43 (1.6929)','mm (in)',T38,'T:1')
sp('PT079','Engine','Rotor journal diameter','74 (2.9134)','mm (in)',T38,'T:1')
sp('PT079','Engine','Max run-out','0.06 (0.0024)','mm (in)',T38,'T:1',note='S-002 p.1-39: half the largest dial reading on V-blocks.')
sp('PT079','Engine','End play, standard','0.04-0.07 (0.0016-0.0028)','mm (in)',T38,'T:1',note='Measured with a dial indicator on the flywheel or counterweight after the pulley bolt is torqued (S-002 p.1-50). Set by the spacer.')
sp('PT079','Engine','End play, limit','0.09 (0.0035)','mm (in)',T38,'T:1')
sp('PT080','Engine','Check','Plug, spring and steel ball: look for a weak spring, sticking or a damaged ball','',  'S-002','p.1-39',applies='other-car')
sp('PT081','Engine','Fitting order','Thrust plate chamfer down, then spacer and needle bearing oiled; bearing housing bolted to the front housing; needle bearing, then balance weight with thrust washer','',  'S-002','p.1-49',applies='other-car')
sp('PT082','Engine','Spacer thickness by mark','Z 8.00, V 8.02, Y 8.04, K 8.06, X 8.08','mm','S-002','p.1-50',applies='other-car',note='Lengths match the catalogue sizes in the part note. End play over the limit: lap the spacer on emery on a surface plate or fit a thinner one; under 0.04 mm fit a thicker one.')

parts=[
 dict(id='PT001',link='https://www.atkinsrotary.com/79-85-12A-Rx7-Master-Rebuild-Kit-ARE150.html',support='',cad='grabcad-full-12-a-rotary-engine',note_add='Housing, rotor and shaft dimensions from the 1982 Technical Data are on the housing and shaft parts.'),
 dict(id='PT003',link='',support='',cad='',note_add='The linked RockAuto filter is FRAM PH3593A.'),
 dict(id='PT004',link='https://www.atkinsrotary.com/81-92-Rx7-Oil-Pressure-Sensor-N201-14-820.html',support='',cad='',note_add='Single-wire resistive sender feeding the dash oil pressure gauge on BrY; Atkins sells N201-14-820 new for 1981-91 RX-7.'),
 dict(id='PT005',link='',support='',cad='',note_add='The 1982 Technical Data gives the same deflection, 15 +/- 2 mm (T:1).'),
 dict(id='PT059',link='https://www.atkinsrotary.com/Rotary-Engine-Parts/Gasket-Kits/79-85-12A-Mazda-Engine-Gasket-Kits/79-85-12A-Rx7-Gasket-Kit-N201-89-100B.html',support='',cad='',note_add='Atkins sells the 81-85 12A engine gasket kit as N201-89-100B; check it against the catalogue number N201-99-100.'),
 dict(id='PT060',link='https://www.atkinsrotary.com/74-85-12A-13B-Rx7-O-Ring-Kit-ARE115.html',support='',cad='',note_add='Atkins ARE115 is sold against Mazda 1757-23-040.'),
 dict(id='PT061',link='',support='',cad='drawing-rx7club-engine-dimensions-12a-13b',note_add=''),
 dict(id='PT062',link='',support='',cad='',note_add=''),
 dict(id='PT063',link='',support='',cad='',note_add=''),
 dict(id='PT064',link='',support='',cad='',note_add=''),
 dict(id='PT065',link='',support='',cad='',note_add='Very likely the front-cover oil pressure control valve (it follows the front cover rows in the catalogue figure, and its spring changed for 1983 as the manuals show); check.'),
 dict(id='PT066',link='https://mazdatrix.com/product/gear-12a-stationary-front-stock/',support='',cad='',note_add='Mazdatrix sells it new (3743-10-500), main bearing not included.'),
 dict(id='PT067',link='',support='',cad='',note_add=''),
 dict(id='PT068',link='https://mazdatrix.com/product-category/engine/engine-bearings/',support='',cad='',note_add='Mazdatrix sells 0820-10-502B new for 1974-92 12A and 13B.'),
 dict(id='PT069',link='https://mazdatrix.com/product-category/engine/engine-bearings/',support='',cad='',note_add='Mazdatrix sells 0820-10-502B new for 1974-92 12A and 13B.'),
 dict(id='PT070',link='https://www.atkinsrotary.com/Rotary-Engine-Parts/Mazda-Rotary-Engine-O-Rings-and-Seals/Mazda-Rotary-Engine-Front-and-Rear-Main-Seals/',support='',cad='',note_add='Atkins sells 1668-10-556A new for 1969-95 RX-7.'),
 dict(id='PT072',link='https://www.atkinsrotary.com/93-95-Rx7-and-04-11-Rx8-Front-Main-Seal-N3R1-10-507.html',support='',cad='',note_add='Atkins lists front main seal N3R1-10-507 for all 1969-2011 rotaries; check it replaces 0820-10-605.'),
 dict(id='PT073',link='',support='',cad='',note_add='The leading (yellow) and trailing (red) marks on the eccentric shaft pulley are read against this pin.'),
 dict(id='PT078',link='https://www.atkinsrotary.com/Oil-Pan-Drain-Plug-HE03-10-404.html',support='',cad='',note_add='Atkins sells HE03-10-404 new, replacing 9951-11-400.'),
 dict(id='PT079',link='',support='',cad='thingiverse-2239231',note_add=''),
]
terms=[
 dict(part='PT004',terminal='signal',function='Oil pressure signal to the gauge',inside='Resistive sender: resistance between the terminal and the body varies with oil pressure',wire='BrY',to='Oil pressure gauge in the combination meter (gauges fed from IG via the 10 A meter fuse on GY)',source='S-001',page='Section C p.16; decoded in meters-ignition-fuelpump.md',note='from S-001; the 1985 manual shows it on connector C-16(F) (S-002 p.15-20); confirm on the car'),
 dict(part='PT004',terminal='body',function='Ground',inside='Sender case, grounded through its thread into the rear housing',wire='',to='Engine ground',source='S-001',page='Section C p.16',note='single-wire sender; confirm on the car'),
]
srcs=[
 dict(key='src-rockauto-fram-ph3593a',title='RockAuto - FRAM PH3593A oil filter, more-info page (1982 RX-7)',kind='web',covers='PT003 replacement filter dimensions',url='https://www.rockauto.com/en/moreinfo.php?pk=56457&cc=1192250&pt=5340',format='html',credibility='secondary',obtained='no',local_path='',note='Thread M20x1.5, gasket, height, OD.'),
 dict(key='src-rx7club-sender-thread',title='RX7Club - Oil pressure sending unit thread size (1st gen)',kind='forum',covers='PT004 thread',url='https://www.rx7club.com/1st-generation-specific-1979-1985-18/oil-pressure-sending-unit-thread-size-596768/',format='html',credibility='tertiary',obtained='no',local_path='',note=''),
 dict(key='src-atkins-oil-pressure-sensor',title='Atkins Rotary - 81-91 RX-7 Oil Pressure Sensor N201-14-820',kind='web',covers='PT004 availability',url='https://www.atkinsrotary.com/81-92-Rx7-Oil-Pressure-Sensor-N201-14-820.html',format='html',credibility='secondary',obtained='no',local_path='',note='124.50 USD, in stock (2026-09).'),
 dict(key='src-atkins-are115',title='Atkins Rotary - 74-85 12A & 13B 3mm O-Ring Kit (ARE115)',kind='web',covers='PT060 contents and cross-reference',url='https://www.atkinsrotary.com/74-85-12A-13B-Rx7-O-Ring-Kit-ARE115.html',format='html',credibility='secondary',obtained='no',local_path='',note='219.95 USD (2026-09).'),
 dict(key='src-atkins-12a-gasket-kits',title='Atkins Rotary - 79-85 12A engine gasket kits',kind='web',covers='PT059, tension bolt washers, install gasket kit',url='https://www.atkinsrotary.com/Rotary-Engine-Parts/Gasket-Kits/79-85-12A-Mazda-Engine-Gasket-Kits/',format='html',credibility='secondary',obtained='no',local_path='',note='N201-89-100B at 372.57 USD; tension bolt washer kit 0839-10-455 at 40.50 USD (2026-09).'),
 dict(key='src-atkins-main-seals',title='Atkins Rotary - Mazda rotary front and rear main seals',kind='web',covers='PT070, PT072',url='https://www.atkinsrotary.com/Rotary-Engine-Parts/Mazda-Rotary-Engine-O-Rings-and-Seals/Mazda-Rotary-Engine-Front-and-Rear-Main-Seals/',format='html',credibility='secondary',obtained='no',local_path='',note='1668-10-556A 14.25 USD; N3R1-10-507 8.00 USD (2026-09).'),
 dict(key='src-mazdatrix-engine-bearings',title='Mazdatrix - engine bearings',kind='web',covers='PT068, PT069',url='https://mazdatrix.com/product-category/engine/engine-bearings/',format='html',credibility='secondary',obtained='no',local_path='',note='0820-10-502B 43.25 USD (2026-09).'),
 dict(key='src-mazdatrix-12a-front-stationary-gear',title='Mazdatrix - Stationary gear 12A, front, stock (3743-10-500)',kind='web',covers='PT066',url='https://mazdatrix.com/product/gear-12a-stationary-front-stock/',format='html',credibility='secondary',obtained='no',local_path='',note='178.69 USD (2026-09).'),
 dict(key='src-atkins-drain-plug',title='Atkins Rotary - Oil pan drain plug HE03-10-404',kind='web',covers='PT078',url='https://www.atkinsrotary.com/Oil-Pan-Drain-Plug-HE03-10-404.html',format='html',credibility='secondary',obtained='no',local_path='',note='4.75 USD; replaces 9951-11-400.'),
]
json.dump(dict(parts=parts,specs=S,terminals=terms,sources=srcs,cad=[]),open(OUT,'w'),indent=1)
print(len(parts),len(S),len(terms),len(srcs))
