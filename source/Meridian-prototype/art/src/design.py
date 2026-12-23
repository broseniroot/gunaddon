"""Meridian: original low-poly exterior for a fictional Minecraft prop; unitless model space."""
from shapes import *
rig=json.loads((Path(__file__).with_name('rig_anchors.json')).read_text())
def start(name):
    d=Design(name,name=='sever24');entry=rig[name]
    for b in entry['bones']:d.b[b['name']]=dict(b)
    for k,lab,c,m,prio,only in entry['keep']:
        c={k1:v for k1,v in c.items()if k1!='uv'};arr=d.b[k].setdefault('cubes',[]);d.labels[k,len(arr)]=lab;arr.append(c);d.parts.append((k,lab,c,m,prio,only))
    return d
def octrim(d,k,name,start,end,ch,rx,ry,mat,wall=.39,sel=None,tail=None,rev=0):
    # A faceted hollow frame for the game art; varying length of the brow creates the characteristic side profile.
    coord=[(-.61,1),(.61,1),(1,.55),(1,-.55),(.61,-1),(-.61,-1),(-1,-.55),(-1,.55)]
    for i in (range(8)if sel is None else sel):
        j=(i+1)%8;a=np.array([coord[i][0]*rx,(coord[i][1]*ry),0]);b=np.array([coord[j][0]*rx,coord[j][1]*ry,0]);mid=(a+b)/2;t=(b-a);ll=np.linalg.norm(t);t=t/ll;stretch=end if tail is None else tail[i]
        xx=t;zz=np.array([0.,0.,1.]);yy=np.cross(zz,xx);al=to_euler(np.stack([xx,yy,zz],axis=1))
        d.cube(k,name+' facet %02d'%(i+1),d.pt(mid[0],mid[1]+ch,(start+stretch)/2),S*np.array([ll+.055,wall,abs(stretch-start)+.005]),mat if isinstance(mat,str)else mat[i],al)
def oct_transition(d,k,lab,s0,s1,h,rx0,ry0,rx1,ry1,mat,wall=.42):
    # Decorative canted shells between two octagonal cross sections; no functional internals.
    poly=[(-.61,1),(.61,1),(1,.55),(1,-.55),(.61,-1),(-.61,-1),(-1,-.55),(-1,.55)]
    for i in range(8):
        j=(i+1)%8
        a=d.pt(poly[i][0]*rx0,h+poly[i][1]*ry0,s0);b=d.pt(poly[j][0]*rx0,h+poly[j][1]*ry0,s0)
        c=d.pt(poly[i][0]*rx1,h+poly[i][1]*ry1,s1);e=d.pt(poly[j][0]*rx1,h+poly[j][1]*ry1,s1)
        lo=(a+b)/2;hi=(c+e)/2;zz=(lo-hi)/np.linalg.norm(hi-lo);xx=((b-a)+(e-c));xx-=zz*np.dot(xx,zz);xx/=np.linalg.norm(xx);yy=np.cross(zz,xx)
        d.cube(k,lab+' facet %02d'%(i+1),(lo+hi)/2,[max(np.linalg.norm(b-a),np.linalg.norm(e-c))+.022,wall*S,np.linalg.norm(hi-lo)+.018],mat if isinstance(mat,str)else mat[i],to_euler(np.stack([xx,yy,zz],axis=1)))
def rifle():
    d=start('polaris');bx=d.box;rod=d.rod
    # 01 · An uninterrupted chine over ONE broad, true tapering void. No mesh fills it from the opposite side.
    rod('pad','Rear rake · charcoal elastomer',1.26,-10.22,4.07,2.32,4.30,2.60,'rubber')
    rod('pad','Heel outer bumper',.82,-10.03,3.75,2.52,3.67,1.02,'ribber')
    rod('pad','Heel angled toe',.77,-10.10,3.18,-11.21,4.03,1.29,'black')
    rod('stock','Long raised deck',3.94,1.08,25.32,1.49,3.76,2.43,'body')
    rod('stock','Chine rising into receiver',23.75,1.21,31.40,1.96,3.70,2.19,'body')
    rod('stock','Single chord, rear section',2.97,-10.39,10.23,-10.05,3.69,2.73,'panel')
    rod('stock','Single chord, long forward diagonal',9.93,-10.09,25.66,-2.32,3.90,3.12,'body')
    rod('stock','Acute forward join',23.63,-3.30,29.12,-2.10,3.97,2.42,'edge')
    rod('stock','Solid comb heel reinforcement',3.32,-9.52,4.53,-.26,3.19,1.04,'steel')
    rod('cheek','Asymmetric raised cheek spine',5.34,2.73,21.74,2.93,3.83,1.52,'cheek')
    rod('cheek','Comb forward bevel',21.32,2.71,23.98,2.25,3.22,.75,'poly')
    rod('cheek','Caldera top insert',6.47,3.52,19.54,3.68,3.05,.26,'check')
    for side in (-1,1):
        x=side*1.67
        rod('stock','Copper in return edge',10.66,-10.27,19.17,-6.01,.17,.28,'copper',side*2.105)
        rod('stock','Diagonal reinforcing shoulder',9.82,-10.79,24.88,-3.40,.49,1.39,'edge',side*1.82)
        rod('stock','Long triangular aperture inner chamfer',8.87,-9.12,21.44,-2.94,.64,.45,'lip',side*1.69)
        rod('stock','Heel lower gunwale',3.20,-11.40,10.08,-11.02,.51,.47,'steel',side*1.79)
        rod('stock','Ice-cut inner bevel',5.38,.04,19.64,.50,.40,.49,'lip',side*1.61)
        bx('stock','Stock panel datum',11.81,16.82,.90,2.15,.13,'ruler',side*1.94,priority=True)
        rod('pad','Tonal rubber check welt',1.75,-8.98,3.85,.82,.28,.42,'ribber',side*2.15)
    for n in range(4):
        rod('pad','Shallow heel band',1.57+.53*n,-9.6+2.3*n,2.66+.53*n,-9.+2.3*n,4.37,.40,'ribber')
    rod('stock','Single cloth loop / outer',4.81,-10.88,7.10,-12.08,.62,.49,'cloth_tab',.72,.88)
    rod('stock','Single cloth loop / return',7.04,-12.10,8.56,-10.52,.62,.39,'cloth_tab',.88,.72)
    # 02 · A short reverse-raked handhold referencing the angled rear frame instead of an unrelated stock silhouette.
    rod('grip','Main palm bridge',28.1,-3.62,23.89,-12.49,3.73,3.05,'poly')
    rod('grip','Grip angled heel',23.97,-12.38,23.02,-14.13,3.89,3.31,'rubber')
    rod('grip','Palm lip',22.50,-14.18,25.02,-13.08,4.10,.72,'steel')
    for side in (-1,1):
        rod('grip','Grip pad inset',26.72,-6.26,24.03,-12.24,.17,1.97,'check',side*1.91)
        rod('grip','Short lower pad piping',25.66,-10.35,24.53,-12.42,.19,.26,'lip',side*1.98)
    rod('guard','Loop: first return',34.48,-3.67,33.71,-7.45,1.78,.91,'panel')
    rod('guard','Loop: lower edge',33.65,-7.55,28.72,-8.04,1.67,.90,'steel')
    rod('guard','Loop: curved back lip',28.7,-7.99,27.89,-6.39,1.61,.8,'panel')
    rod('guard','Decorative empty curved tab',31.8,-4.16,31.18,-6.05,.62,.46,'silver')
    # 03 · Layered replaceable map/serial tile, convex receiver collar, copper datum under the top line.
    bx('chassis','Through-spine center',25.65,50.93,-4.44,1.20,4.02,'body')
    bx('chassis','Observatory upper ledge',27.05,49.25,1.54,2.26,3.72,'edge')
    bx('chassis','Split ledge over shutter',31.42,43.95,.73,1.5,1.52,'black')
    bx('chassis','Aft angular shoulder',26.35,33.72,.79,2.05,3.70,'panel')
    bx('chassis','Fore angular shoulder',42.34,51.45,.79,2.26,3.85,'panel')
    rod('chassis','Main deck lower bevel',29.47,-4.10,35.81,-5.51,4.10,1.12,'panel')
    bx('chassis','Lower main floor',35.4,46.53,-5.93,-4.10,3.95,'panel')
    rod('chassis','Forward angular cheek',46.12,-5.50,52.76,-3.68,4.07,.96,'edge')
    bx('chassis','Recess around removable chart',30.18,49.86,-4.59,.92,4.29,'black')
    for side in (-1,1):
        # This is the single inset graphic surface: a map cartridge, not a decal pasted across unrelated parts.
        bx('chassis','Replaceable cartography cartridge',30.71 if side<0 else 31.02,48.38,-4.27,.39,.24,'atlasplate' if side<0 else 'atlassign',x=side*2.23,priority=True)
        rod('chassis','Cartridge tapered aft lug',29.82,-2.69,31.09,-.22,.28,1.14,'steel',x1=side*2.22)
        rod('chassis','Cartridge offset fore heel',48.06,-3.85,49.44,-1.68,.34,1.29,'edge',x1=side*2.21)
        rod('chassis','Canted upper copper datum',29.43,1.81,38.13,1.91,.18,.23,'copper',x1=side*1.93)
        bx('chassis','Hairline break in copper',39.25,40.15,1.81,2.04,.16,'copper',x=side*1.95)
        for si,hi in [(30.99,-3.71),(48.02,-.05),(27.5,-.80),(49.38,-3.06)]:
            d.pinX('marks','Inset pin',side*2.38,si,hi,.29,'screw')
    # One smooth sight bridge; no repeated fence of rail teeth.
    bx('chassis','Optic deck front',39.77,47.60,2.18,2.81,2.68,'black')
    bx('chassis','Optic deck rear',31.52,37.80,2.18,2.81,2.68,'black')
    for si in (32.4,35.7,41.4,45.3):bx('chassis','Interrupted deck lug',si,si+1.13,2.75,2.97,2.48,'steel')
    # Upper shoulder plates form a canted, two-level solid around the compact map cartouche.
    for sign in (-1,1):
        rod('chassis','Aft chamfered pauldron',25.25,-1.99,29.25,1.27,1.12,2.55,'armorface',sign*1.48)
        rod('chassis','Fore pauldron primary angular facet',46.89,1.62,53.97,.82,1.15,2.52,'armorface',sign*1.84)
        rod('chassis','Pauldron tapered lower end',48.20,.35,53.20,-2.69,.99,1.72,'body',sign*2.08)
        rod('chassis','Rear graphic high bevel',27.02,.42,30.55,1.90,.70,.63,'ceramic',sign*1.71)
        rod('chassis','Lower map escutcheon shoulder',31.6,-4.87,38.02,-5.18,.79,.72,'steel',sign*2.06)
        rod('chassis','Offset map escutcheon toe',40.96,-5.19,48.08,-4.58,.72,.65,'edge',sign*2.05)
        rod('chassis','Thin forward shoulder break',49.22,1.54,51.59,1.27,.31,.42,'ceramic',sign*2.53)
    # 04 · Magazine as a visible cartridge-shaped volume with dropped diagonal heel, subdued tally.
    bx('mag','Detachable field magazine',36.0,44.54,-13.52,-5.1,3.25,'magazine',rot=[-4,0,0])
    rod('mag','Chamfered magazine toe',35.6,-12.87,39.35,-14.09,3.37,1.05,'heel')
    rod('mag','Low angled footer',39.05,-14.19,44.57,-14.00,3.47,.88,'rubber')
    for side in (-1,1):
        bx('mag','Recess with etched tally',37.86,43.40,-11.97,-7.04,.12,'magmap',side*1.68,rot=[-4,0,0],priority=True)
        rod('mag','Diagonal base accent',37.31,-11.77,42.58,-12.78,.24,.36,'edge',side*1.68)
    # 05 · Wedge I: an open trapezoidal bay, thick at its shoulder. Genuine through-space, not painted dark slots.
    bx('fore','First upper wing',48.83,64.91,.09,2.90,5.07,'body')
    rod('fore','First wing lower lifting edge',48.50,-4.79,63.74,-2.81,4.66,2.00,'panel')
    bx('fore','Aft wedge heel',49.0,55.61,-4.40,1.85,4.98,'armorface')
    rod('fore','Angled blade through bay',58.00,-3.60,61.12,1.07,4.41,1.67,'armorface')
    rod('fore','Forward climbing facet',63.48,-2.87,66.50,1.74,4.38,1.96,'body')
    for side in (-1,1):
        xx=side*2.37
        rod('fore','First lower chamfer light',50.51,-5.38,63.50,-3.57,.42,.48,'edge',side*2.14)
        rod('fore','Upper chine of first wedge',49.49,2.63,63.98,2.61,.51,.48,'edge',xx)
        rod('fore','Copper step underline',51.84,1.71,59.56,1.70,.19,.25,'copper',side*2.50)
        bx('fore','Anonymous survey sector label',49.86,53.92,-1.68,.68,.16,'num',xx+side*.13,priority=True)
        rod('fore','Long upper strike face',52.07,2.60,63.67,2.59,.61,.96,'armorface',side*2.40)
        rod('fore','Aft upper shoulder declination',48.66,2.42,52.11,2.79,.66,.78,'edge',side*2.34)
        rod('fore','Trailing surfaces center rim',52.63,-4.30,58.95,-3.52,.46,.57,'edge',side*2.27)
        rod('fore','First bay leading canted cut',55.92,-2.96,56.93,.41,.44,.75,'panel',side*2.24)
    # Wedge II: a visibly lower and narrower nose; one long diagonal open window and angular fork.
    bx('fore','Step collar on upper line',63.80,68.57,.98,2.35,3.93,'panel')
    bx('fore','Second upper wedge line',67.12,78.10,.40,1.80,3.15,'steel')
    rod('fore','Second lower chine',65.31,-2.56,77.98,-1.32,3.64,1.14,'panel')
    rod('fore','Second wing tail skew',69.49,-2.10,71.82,.99,3.15,1.05,'body')
    rod('fore','Second wing spear shoulder',76.79,-1.54,79.49,1.12,3.25,1.15,'brushed')
    rod('fore','Single inset return on nose',77.31,1.43,80.07,.82,2.90,.46,'lip')
    for side in (-1,1):
        rod('fore','Second upper microbevel',67.41,1.76,76.61,1.68,.31,.33,'edge',side*1.49)
        rod('fore','Canted nose paint index',72.15,-2.20,76.51,-1.81,.19,.26,'copper',side*1.79)
    # 06 · Short graphic connector and twin-facet shroud: no long bare unfeatured tube.
    bx('barrel','Short exposed dark neutral',78.64,91.35,-.78,.82,1.52,'brushed')
    bx('barrel','Long flat specular on top',79.06,90.01,.67,.99,1.13,'steel')
    for side in (-1,1):
        rod('barrel','Dark folded external shroud',80.0,-.51,89.81,-.37,.36,.77,'steel',side*.80)
    octrim(d,'brake','Octagonal unit collar',89.23,91.63,.08,1.68,1.78,'edge',.37)
    bx('brake','Front center matte facade',90.7,100.01,-.72,.91,1.62,'black')
    rod('brake','Front canopy rising',90.56,1.12,94.89,1.59,2.94,.79,'brushed')
    bx('brake','Front canopy top',94.58,100.12,1.26,1.98,3.15,'brushed')
    rod('brake','Lower shroud leading lip',90.65,-1.06,95.32,-1.46,2.72,.75,'steel')
    bx('brake','Lower shroud flat tip',95.10,99.94,-1.80,-1.18,2.92,'steel')
    for side in (-1,1):
        rod('brake','Single swept side slot frame',93.02,-1.17,95.35,1.47,.52,1.06,'panel',side*1.62)
        bx('brake','Front inset cheek',98.62,100.03,-1.25,1.27,.48,'panel',side*1.56)
    d.cap('brake','Closed dark game end',100.13,.06,1.34,'black',depth=.14,n=6)
    # 07 · Moving external ornaments and legs stay on the tested v1 pivots with purely cosmetic geometry.
    bx('bolt','Glossy window shutter',32.64,42.53,.60,1.25,1.64,'silver')
    rod('handle','Faceted shutter ornament first',33.8,1.13,32.36,-.58,.59,.59,'steel',-1.02,-2.73)
    rod('handle','Faceted shutter ornament second',32.36,-.58,30.81,-1.61,.72,.75,'silver',-2.73,-3.51)
    d.cube('handle','Faceted shuttle bead',d.pt(-3.64,-1.67,30.65),S*np.array([1.26,1.40,1.95]),'knurl',[-20,16,33])
    bx('bipod_mount','Recessed shared shoe',62.8,65.45,-3.93,-3.22,3.38,'black')
    for sg,k in [(-1,'bipod_L'),(1,'bipod_R')]:
        rod(k,'Slim folded shoulder',64.,-3.69,57.21,-4.40,.81,.83,'panel',sg*1.60,sg*1.98)
        rod(k,'Brushed moving strut',59.03,-4.25,51.48,-5.03,.55,.66,'brushed',sg*1.87,sg*2.09)
        bx(k,'Toe of support',50.90,52.42,-5.48,-4.83,1.02,'rubber',sg*2.09)
    return d
def optic():
    d=start('sever24');bx=d.box;rod=d.rod
    for ss in (-7.21,3.98):
        bx('mount','Twin separated shoe',ss-1.42,ss+1.42,-.12,.64,3.83,'black')
        rod('mount','Flying facet buttress',ss-.71,.52,ss+.33,2.14,2.78,.98,'panel')
        bx('mount','Faceted saddle',ss-1.41,ss+1.64,1.66,2.89,3.62,'steel')
        bx('mount','Cosmetic socket touching shell',ss-1.13,ss+1.37,2.75,3.52,2.98,'panel')
    # One flattened octagonal capsule flanked by a recessed split cheek, not a widening trumpet.
    shell=['panel','edge','body','steel','black','steel','body','edge']
    oct_transition(d,'tube','Raked ocular cap',-15.71,-13.76,6.4,2.33,2.15,2.76,2.40,'rubber')
    oct_transition(d,'tube','Canted ocular shoulder',-13.78,-10.51,6.4,2.76,2.40,2.49,1.91,shell)
    octrim(d,'tube','Rear integrated prism',-10.55,-6.31,6.4,2.49,1.91,shell,.56)
    oct_transition(d,'tube','Central collar rake',-6.37,-3.47,6.4,2.49,1.91,3.38,2.99,['edge','armorface','armorface','body','panel','body','armorface','edge'],.47)
    octrim(d,'tube','Instrument central octagonal collar',-3.49,-.99,6.4,3.41,3.05,['steel','brushed','panel','steel','black','steel','panel','brushed'],.47)
    oct_transition(d,'tube','Central collar descending break',-1.01,1.34,6.4,3.38,3.00,2.53,2.08,shell,.46)
    octrim(d,'tube','Forward integrated prism',1.31,5.93,6.4,2.53,2.08,shell,.47)
    oct_transition(d,'tube','Angular visor intake',5.90,9.47,6.4,2.53,2.08,3.27,2.78,['edge','armorface','steel','steel','panel','steel','steel','armorface'],.45)
    octrim(d,'tube','Threshold around face',9.36,10.01,6.4,3.31,2.78,['edge','brushed','steel','steel','panel','steel','steel','brushed'],.40)
    # Unequal lengths create a real projecting brow with a recessed lens even in black silhouette.
    octrim(d,'tube','Angular extended impact brow',9.75,14.19,6.4,3.49,2.92,['panel','edge','panel','steel','steel','steel','panel','edge'],.49,tail=(14.68,14.10,12.80,11.73,11.45,11.73,12.80,14.10))
    for sg in (-1,1):
        bx('tube','Floating side inset',-10.45,-6.81,5.59,6.99,.15,'scopechart',sg*2.53,priority=True)
        bx('tube','Central collar varnish inlay',-3.03,-1.24,5.42,7.19,.16,'prism_mark',sg*3.48,priority=True)
        rod('tube','Offset copper datum',1.91,7.09,5.39,7.09,.15,.23,'copper',sg*2.59)
        rod('tube','Leading corner inset',9.85,7.48,12.71,7.48,.16,.27,'ceramic',sg*3.52)
    bx('front_glass','Survey amber face',9.55,9.69,6.4-2.62,6.4+2.62,6.25,'front_glass',only=('north',))
    bx('rear_glass','Dark recessed ocular',-15.18,-15.04,6.4-2.20,6.4+2.20,4.45,'back_glass',only=('south',))
    bx('objective_lid','Stowed broad dust flap',7.55,10.73,3.17,3.44,3.55,'rubber')
    bx('ocular_lid','Stowed rear dust flap',-15.32,-13.31,3.71,3.93,2.79,'rubber')
    # Low field dial breaks the straight roof at a single point; no tower of scope rings.
    bx('dial','Low asymmetric hood control',-5.00,-.42,8.66,9.20,2.31,'steel',x=-.50)
    bx('dial','Inclined thumb paddle',-4.70,-1.81,9.15,9.68,1.75,'knurl',x=-.63,rot=[-8,0,0])
    bx('dial','Fine copper top index',-3.39,-3.0,9.65,9.73,.81,'copper',x=-.62)
    bx('dial','Offset top insert',-3.08,-1.29,9.46,9.68,1.83,'ceramic',x=-.24)
    # Existing rig and game lens layers are already transformed. Translate only freshly drawn optic decoration.
    for k,b in d.b.items():
        if k in ('mount','division','ocular_ring','ocular_scope'):continue
        for c in b.get('cubes',[]):
            c['origin'][1]=round(c['origin'][1]-.62*1.15,5)
            if 'pivot'in c:c['pivot'][1]=round(c['pivot'][1]-.62*1.15,5)
    return d
