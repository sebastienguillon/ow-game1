"""First-series five-door 1.1 GL. See carkit.py for build instructions.
Dimensions from L'Expert Automobile, 205 essence, section 1.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcars import *

AXLE, TRACK, RADIUS = 1.21,.6625,.281
# Side elevation. The tail continues the C pillar down to the tops of
# the lamps. There is no separate horizontal deck below the rear screen.
HEIGHT = Curve((-1.742,.682),(-1.727,.737),(-1.626,.853),(-1.58,.878),(-1.41,.886),
               (-.811,.879),(.214,.862),(.74,.853),(.981,.823),(1.389,.757),
               (1.592,.718),(1.724,.686),(1.77,.67),(1.789,.65))
WIDTH = Curve((-1.742,.734),(-1.725,.752),(-1.658,.769),(-1.329,.776),(-.415,.781),
              (.674,.777),(1.321,.766),(1.674,.754),(1.763,.742),(1.789,.732))


def section(y):
    h,w = HEIGHT(y),WIDTH(y)
    bottom = .178+.148*smooth(-1.183,-1.742,y)+.115*smooth(1.234,1.66,y)
    line = .573-.013*y
    r = .031-.012*smooth(1.3,1.77,y)
    half = [(0,bottom),(w-.116,bottom),(w-.086,bottom+.006),(w-.069,bottom+.022),
            (w-.065,bottom+.05),(w-.054,bottom+.064),(w-.041,bottom+.08),
            (w-.027,bottom+.107),(w-.01,line-.075),(w-.006,line-.039),
            (w-.004,line-.014),(w-.001,line-.005),(w,line),
            (w-.004,line+.009),(w-.007,line+.025)]
    for t in (.248,.493,.731,1):
        half.append((w-.007-.019*t*t,line+.025+(h-r-line-.025)*t))
    for a in np.linspace(0,math.pi/2,6)[1:]:
        half.append((w-.026-r*(1-math.cos(a)),h-r*(1-math.sin(a))))
    # Folded shoulders flank the slightly raised centre of the bonnet.
    edge = half[-1][0]
    for t in (.052,.106,.157,.171,.192,.213,.255,.32,.412,.544,.66,.82,1):
        dy = .021*t*(2-t)+.014*smooth(.157,.217,t)*smooth(.69,.933,y)
        dy -= .017*smooth(1.66,1.789,y)*smooth(.17,.462,t)
        half.append((edge*(1-t),h+dy-.004*math.exp(-((t-.074)/.039)**2)))
    return half


def end_y(x,z,sign):
    if sign>0:
        return 1.789-.085*x*x-.355*max(0,z-.46)-.096*smooth(.423,.211,z)
    return -1.742+.054*x*x+.086*smooth(.434,.238,z)+.08*max(0,z-.63)


def form(x,y,z):
    front = smooth(1.234,1.789,y)
    rear = smooth(-1.34,-1.742,y)
    return x,y+(end_y(x,z,1)-1.789)*front+(end_y(x,z,-1)+1.742)*rear,z


def shell(parts):
    stations = [-1.742,-1.737,-1.727,-1.709,-1.688,-1.664,-1.634,-1.61,
                *np.linspace(-1.57,1.639,55),1.69,1.724,1.752,1.77,1.782,1.789]
    # The five-door rear arch has a long flat arc. Its leading edge sits
    # directly beneath the rear door shut line.
    front = [(AXLE+.326,.227),(AXLE+.332,.327)]
    front += [(AXLE+.332*math.cos(a),.327+.299*math.sin(a)**.835)
              for a in np.linspace(0,math.pi,33)[1:]]
    front.append((AXLE-.332,.227))
    rear = [(-.872,.223),(-.88,.331)]
    rear += [(-AXLE+.33*math.cos(a),.331+.255*math.sin(a)**.681)
             for a in np.linspace(0,math.pi,31)[1:]]
    rear += [(-1.54,.241)]
    wells = [(front,.455),(rear,.455)]
    floor = [(-1.248,.708),(-.89,.275),(.537,.275),(.709,1.03),(-1.248,1.03)]
    skin = pressing(stations,section,form,wells,floor,.657,parts)
    trim = []
    for path,tub in wells:
        trim.append(flare(skin,path,[(-.004,-.013),(-.004,.008),(.004,.012),
                                     (.016,.012),(.021,.009),(.04,-.002)]))
    for edge in [[(.726,.858),(.775,.772),(.8,.668),(.803,.541),(.795,.395),(.776,.243)],
                 [(-.222,.863),(-.21,.707),(-.193,.527),(-.195,.348),(-.21,.245)],
                 [(-1.212,.877),(-1.186,.824),(-1.117,.687),(-1.054,.592)]]:
        trim.append(ribbon(skin,SIDE_R,smooth_line(edge,5),.0048,TRIM,.002,step=.016))
    # A pressed crease parallels the thin black rubbing strip.
    for lo,hi in [(-1.008,-.196),(-.186,.796),(.811,.932)]:
        edge = [(y,.586-.013*y) for y in np.linspace(lo,hi,13)]
        trim.append(ribbon(skin,SIDE_R,edge,.021,TRIM,.004,step=.039,crown=.004))
    trim.append(ribbon(skin,SIDE_R,[(-.843,.226),(.86,.226)],.014,PAINT,.003,crown=.005))
    trim.append(ribbon(skin,SIDE_R,[(-.838,.248),(.851,.248)],.007,TRIM,.003,crown=.002))
    for y,z in [(-.106,.766),(-1.012,.785)]:
        line = rounded([(y-.066,z-.022),(y+.068,z-.022),(y+.076,z+.029),(y-.078,z+.029)],.012,3)
        trim.append(patch("cup",skin,SIDE_R,line,TRIM,.003,.021))
        x = SIDE_R.shoot(skin,(y,z))[0].x
        trim.append(box((x+.009,y,z+.009),(.021,.139,.028),TRIM,.008,3,rot=(0,-.116,0)))
        trim.append(box((x+.018,y,z+.003),(.004,.118,.004),RIM,.001))
    p,n,_ = SIDE_R.shoot(skin,(-.137,.704))
    trim.extend([turned([(-.003,.016),(.004,.016),(.007,.012),(.007,0)],14,CHROME,p,n),
                 tube([p+n*.008+Vector((0,0,dz)) for dz in (-.007,.007)],.002,TRIM,5)])
    p,n,_ = SIDE_R.shoot(skin,(.927,.713))
    trim.append(turned([(-.003,.019),(.006,.02),(.013,.014),(.015,0)],14,AMBER,p,n))
    trim.append(ribbon(skin,FROM_TOP,[(.633,.799),(.641,1.014),(.64,1.269),
                                       (.631,1.505),(.62,1.653)],.005,TRIM,.002,step=.015))
    for x in np.linspace(.075,.514,23):
        trim.append(ribbon(skin,FROM_TOP,[(x,.843),(x,.91)],.008,TRIM,.002))
    parts.extend(trim+mirrored(trim))
    return skin


EAVE = Curve((-1.632,.847),(-1.507,.96),(-1.331,1.121),(-1.126,1.297),(-1.027,1.335),
             (-.957,1.341),(-.562,1.347),(-.066,1.342),(.094,1.332),(.182,1.308),
             (.282,1.24),(.528,1.046),(.779,.841))
EDGE = [-1.632,-1.507,-1.331,-1.126,-1.027,-.957,-.562,-.066,.094,.182,.282,.528,.779]
WINDOWS = [
    [(.649,.889,.012),(.182,1.251,.08),(.092,1.292,.063),(-.306,1.295,.009),(-.192,.902,.012)],
    [(-.278,.906,.009),(-.379,1.297,.014),(-.908,1.292,.058),(-.971,1.255,.047),
     (-1.159,.963,.038),(-1.142,.926,.021)]]
SCREENS = [(1,.779,.137,.804,.081,.039,.772,.563,.034),
           (-1,-1.632,-1.027,.766,.046,.039,.716,.544,.048)]


def side(y,z):
    h = z-.861
    taper = .051*smooth(-1.017,-1.644,y)+.032*smooth(.221,.774,y)
    return Vector((.721-.234*h-.108*h*h-taper,y,z))


def crown(u):
    return .029*(1-.641*u*u-.359*u**6)


def cabin(parts,panes=None):
    def tuck_frame(parts,s,_screen):
        if s<0:
            # Tuck the return below the glass inside the sloping hatch.
            # The panel below the wiper is a single continuous pressing.
            for o in parts:
                if o.name.startswith("pillars"):
                    for v in o.data.vertices:
                        v.co.y += .079*smooth(.88,.793,v.co.z)*smooth(-1.45,-1.62,v.co.y)

    greenhouse(parts,panes,EDGE,[-1.027,-.957,-.562,-.066,.094,.137],WINDOWS,SCREENS,
               side,EAVE,crown,False,tuck_frame)
    trim = []
    # Rear quarter glass and the slanted central post.
    post = [side(-.842-.013*t,.915+.374*t) for t in np.linspace(0,1,7)]
    if panes is None:
        trim.append(tube([post[0],post[-1]],.011,TRIM,4))
        parts.extend(trim+mirrored(trim))
        return
    trim += [tube(post,.012,TRIM,6),
             tube([side(-.224-.125*t,.86+.468*t) for t in np.linspace(0,1,10)],.0034,TRIM,5),
             tube([side(y,z) for y,z in resample([(-1.212,.877),(-1.225,.932),(-1.21,.986),
                                                   (-1.024,1.287),(-.986,1.33)],.023,False)],.0034,TRIM,5)]
    for a,b in [((.707,.873),(-.217,.886)),((-.244,.886),(-1.179,.909))]:
        trim.append(tube([side(*p) for p in resample([a,b],.043,False)],.009,TRIM,6))
    # Small triangular sail mounts, with rectangular black door mirrors.
    poly = [(.637,.884),(.509,.99),(.464,.884)]
    trim += [curved_panel(poly,[],lambda y,z:side(y,z)+Vector((.008,0,0)),(-1,0,0),False,TRIM),
             tube([(.682,.498,.914),(.776,.479,.913),(.815,.491,.93)],.022,TRIM,7),
             box((.84,.49,.949),(.161,.075,.103),TRIM,.026,4,rot=(0,0,-.265),taper=(.95,.96)),
             box((.83,.454,.949),(.141,.012,.082),REFLECTOR,.005,2,rot=(0,0,-.265))]
    parts.extend(trim+mirrored(trim))
    # The fuel cap sits high in the right rear pillar on the five-door.
    p = side(-1.376,.929)
    n = (1,-.143,.276)
    parts += [turned([(-.006,.054),(.007,.054),(.009,.049),(.009,0)],24,CHROME,p,n),
              turned([(.008,.042),(.016,.039),(.015,0)],24,TRIM,p,n),
              turned([(.015,.012),(.018,0)],12,RIM,p,n)]
    parts += [turned([(-.008,.02),(.015,.017),(.021,0)],14,TRIM,(0,.032,1.361),(0,0,1)),
              tube([(0,.032,1.379),(0,-.489,1.571)],.0027,RIM,6)]


def fascia(x,z,s,depth):
    # The indicators wrap around onto the wing.
    turn = (.046 if s>0 else .058)*max(0,(abs(x)-.683)/.087)**2
    return Vector((x,end_y(x,z,s)+s*(depth-turn),z))


def lens(poly,s,material,n):
    """Convex trapezoidal lamp with vertical refracting flutes."""
    rows = []
    for i,t in enumerate(np.linspace(0,1,n*2+1)):
        a = Vector(poly[0]).lerp(Vector(poly[1]),t)
        b = Vector(poly[3]).lerp(Vector(poly[2]),t)
        row = []
        for u in (0,.081,.27,.39,.56,.73,.941,1):
            x,z = a.lerp(b,u)
            # Fine prisms over a domed centre, with a bright shoulder
            # around the parabolic reflector on the main beam.
            d = .018+.004*4*u*(1-u)+.005*4*t*(1-t)+.00092*(i%2)
            if material==LAMP:
                d += .011*math.exp(-((t-.463)**2*17+(u-.48)**2*6))
            row.append(fascia(x,z,s,d))
        rows.append(row)
    obj = sheet(rows,material,(0,-s,0))
    if material==LAMP:
        # The milky prisms on alternating ribs scatter the light of the
        # centre bowl. Their outer clear neighbours retain the reflections.
        obj.data.materials.append(mat(PLATE))
        obj.data.materials.append(mat(HEAD))
        bands = len(rows[0])-1
        for p in obj.data.polygons:
            rib,zone = divmod(p.index,bands)
            if rib%2==1 and zone not in (0,bands-1):
                p.material_index = 1
            if (zone==3 and 21<=rib<29) or (rib%4==1 and 1<zone<5):
                p.material_index = 2
    finish(obj,6)
    return obj


def panel(poly,s,material,depth,step=.038):
    v,f,_ = fill(poly,step)
    o = make("bezel",[fascia(x,z,s,depth) for x,z in v],f,material)
    if sum(p.normal.y*p.area for p in o.data.polygons)*s<0:
        o.data.flip_normals()
    thicken(o,depth+.003)
    return o


def nose(parts):
    # Three chamfered slats, flush-mounted between the fluted lamps.
    grille = rounded([(-.417,.512),(.417,.512),(.446,.658),(-.446,.658)],.009,3)
    parts.append(panel(grille,1,TRIM,.006))
    for z in (.534,.579,.624):
        w = .411+(z-.512)*.186
        parts.append(sheet([[fascia(x,z+h,1,d) for x in np.linspace(-w,w,19)]
                            for h,d in [(-.013,.007),(-.012,.02),(-.008,.024),
                                        (.007,.024),(.014,.019),(.014,.007)]],PAINT,(0,-1,0)))
    for x in np.linspace(-.377,.377,19):
        parts.append(tube([fascia(x,z,1,.008) for z in (.517,.651)],.0023,CABIN,5))
    # A small black centre boss with an original bright inlay.
    boss = rounded([(-.047,.514),(.047,.514),(.052,.639),(.044,.657),
                    (-.044,.657),(-.052,.639)],.012,4)
    parts.append(panel(boss,1,TRIM,.031,.023))
    for line in [[(-.031,.602),(.003,.638),(.026,.617),(-.009,.577),(-.028,.544)],
                 [(-.024,.613),(-.008,.604),(.015,.581),(.032,.545)],
                 [(-.024,.567),(-.028,.59),(.007,.603),(.029,.585)],
                 [(-.038,.536),(-.019,.539)],[(.016,.538),(.033,.538)]]:
        parts.append(tube([fascia(x,z,1,.035) for x,z in line],.005,CHROME,7))
    trim = []
    frame = rounded([(.398,.504),(.761,.505),(.737,.687),(.423,.673)],.009,4)
    trim += [panel(frame,1,TRIM,.012,.018),
             tube([fascia(x,z,1,.014) for x,z in resample(frame,.019)],.005,TRIM,6,True)]
    light = [(.408,.513),(.679,.515),(.662,.675),(.434,.662)]
    trim += [lens(light,1,LAMP,26),lens([(.685,.515),(.759,.515),(.736,.679),(.668,.675)],1,AMBER,10),
             tube([fascia(x,z,1,.019) for x,z in resample(light,.018)],.0035,REFLECTOR,6,True)]
    parts.extend(trim+mirrored(trim))
    parts.extend(number_plate(Vector((0,1.885,.393)),False,TRIM,PLATE,(.487,.105),TRIM,"5826 QA 75"))


def tail(parts,skin):
    # Tall ribbed applique which fills the gap from lens to lens.
    outline = rounded([(-.603,.547),(.603,.547),(.599,.72),(-.599,.72)],.012,3)
    parts.append(panel(outline,-1,TRIM,.008))
    for z in np.linspace(.562,.701,7):
        parts.append(sheet([[fascia(x,z+h,-1,d) for x in np.linspace(-.598,.598,21)]
                            for h,d in [(-.007,.008),(-.002,.016),(.004,.017),(.009,.008)]],SEAT,(0,1,0)))
    parts += [turned([(0,.03),(.021,.03),(.025,.025),(.023,0)],16,TRIM,(0,-1.747,.605),(0,-1,0)),
              turned([(0,.013),(.003,.011),(.003,0)],12,CHROME,(0,-1.772,.605),(0,-1,0))]
    for x,width,title in [(-.422,.24,"S E R I E   1"),(.366,.12,"205"),(.501,.086,"GL")]:
        parts += [box((x,-1.761,.662),(width,.008,.036),TRIM,.003),
                  lettering(title,(x,-1.766,.662),True,RIM,.036)]
    trim = []
    frame = rounded([(.59,.543),(.773,.546),(.76,.719),(.594,.719)],.013,3)
    trim += [panel(frame,-1,TRIM,.012,.019),
             lens([(.6,.554),(.648,.554),(.65,.622),(.601,.622)],-1,REFLECTOR,6),
             lens([(.602,.628),(.656,.628),(.656,.711),(.601,.711)],-1,TAIL,7),
             lens([(.654,.554),(.695,.554),(.696,.711),(.655,.711)],-1,TAIL,6),
             lens([(.699,.554),(.763,.554),(.756,.711),(.699,.711)],-1,AMBER,10)]
    trim.append(ribbon(skin,FROM_BACK,[(.591,.716),(.602,.752),(.653,.849)],
                       .0045,TRIM,.002,step=.013))
    parts.extend(trim+mirrored(trim))
    parts.extend(number_plate(Vector((0,-1.795,.345)),True,TRIM,PLATE,(.487,.11),TRIM,"5826 QA 75"))
    for s in SIDES:
        parts += [box((s*.371,-1.778,.349),(.146,.029,.065),TRIM,.011),
                  box((s*.371,-1.793,.349),(.124,.012,.05),TAIL,.005)]
    parts += [tube([(-.412,-1.524,.25),(-.467,-1.67,.24),(-.467,-1.788,.225)],.022,RIM,14),
              turned([(0,.02),(.001,0)],14,TRIM,(-.467,-1.788,.225),(0,-1,-.156))]


def bumper(s,coarse):
    # Deep textured bumper. Loft inset contours so the lower valance
    # rolls under both corners without creases or a projecting lip.
    y,z = (1.89,.51) if s>0 else (-1.815,.551)
    half = [(0,y),(.402,y-s*.014),(.627,y-s*.034),(.714,y-s*.054),
            (.762,y-s*.097),(.778,y-s*.164),(.777,y-s*.246),(.773,s*1.531)]
    path = mirror_x(half[::-1])
    path = [Vector(p) for p in path] if coarse else smooth_line(path,3)
    section = [(0,.13),(0,.036),(-.008,.012),(-.022,.003),(-.043,0),
               (-.051,.002),(-.06,.009),(-.067,.006),(-.078,.003),(-.11,.007),
               (-.126,.013),(-.133,.024),(-.136,.032),(-.14,.029),(-.168,.034),
               (-.211,.064),(-.232,.105),(-.232,.171)]
    if coarse:
        section = [(0,.12),(0,0),(-.136,.014),(-.231,.118)]
    vs,fs,n = [],[],len(path)
    for j,(h,depth) in enumerate(section):
        for i,p in enumerate(path):
            end = smooth(.066,.293,abs(p.y-y))
            vs.append((p.x*(1-depth*.61),p.y-s*depth*(1-end)+s*.047*end*smooth(-.1,-.232,h),z+h))
            if i:
                a,b = j*n+i,(j+1)%len(section)*n+i
                fs.append([a-1,a,b,b-1])
    fs.extend([[j*n+i for j in range(len(section))] for i in (0,n-1)])
    return solid(make("bumper",vs,fs,TRIM))


def bumpers(parts):
    front = bumper(1,False)
    parts += [front,bumper(-1,False)]
    skin = Skin(front)
    for x in (.438,-.438):
        line = rounded([(x-.118,.309),(x+.118,.309),(x+.122,.364),(x-.122,.364)],.016,4)
        parts.append(patch("air inlet",skin,FROM_FRONT,line,CABIN,.004,.018))
        for z in (.322,.336,.35):
            parts.append(ribbon(skin,FROM_FRONT,[(x-.111,z),(x+.111,z)],.006,TRIM,.009))


def interior(parts):
    seating(parts,.321,-.085,.447,-.814,False)
    parts += [box((0,.537,.701),(1.308,.337,.191),CABIN,.051,3),
              box((-.308,.436,.808),(.487,.213,.134),TRIM,.036,3,taper=(.838,.807)),
              box((-.308,.331,.8),(.392,.022,.093),SEAT,.009),
              box((.366,.378,.736),(.471,.032,.085),TRIM,.014,3),
              box((0,.417,.599),(.193,.124,.267),CABIN,.019,3,rot=(-.189,0,0)),
              box((0,-1.336,.816),(1.266,.493,.046),CABIN,.019),
              box((0,.171,1.239),(.218,.033,.077),TRIM,.016,3),
              box((0,.155,1.24),(.2,.006,.064),REFLECTOR,.002),
              tube([(0,.174,1.251),(0,.234,1.303)],.012,TRIM)]
    for x in (-.403,-.219):
        parts += [turned([(0,.042),(.006,.041),(.006,0)],18,TRIM,(x,.318,.805),(0,-1,0)),
                  tube([(x,.309,.805),(x-.027,.309,.816)],.002,PLATE,5)]
    for x in (-.058,.006,.072):
        parts.append(turned([(0,.019),(.021,.019),(.022,0)],12,TRIM,(x,.341,.677),(0,-1,0)))


def traffic(level):
    parts = []
    cabin(parts)
    for s,y,z in [(1,1.89,.391),(-1,-1.815,.345)]:
        parts.append(bumper(s,True))
        parts.append(box((0,y,z),(.489,.012,.108),TRIM))
    for s,w,lo,hi in [(1,.429,.509,.658),(-1,.598,.545,.714)]:
        parts.append(sheet([[fascia(x,z,s,.019) for x in (-w,0,w)] for z in (lo,hi)],TRIM,(0,-s,0)))
    for z in (.534,.579,.624):
        for u in SIDES:
            parts.append(sheet([[fascia(u*x,z+dz,1,.031) for x in (.05,.411)]
                                for dz in (-.013,.013)],PAINT,(0,-1,0)))
    for u in SIDES:
        for s,a,b,lo,hi,m in [(1,.408,.675,.513,.664,LAMP),(1,.675,.757,.514,.672,AMBER),
                                (-1,.589,.697,.551,.712,TAIL),(-1,.699,.762,.55,.711,AMBER)]:
            parts.append(sheet([[fascia(u*x,z,s,.039) for x in (a,b)] for z in (lo,hi)],m,(0,-s,0)))
        parts.append(sheet([[(u*.785,y,z-.013*y) for y in (-.923,.927)] for z in (.572,.599)],
                           TRIM,(-u,0,0)))
        if level=="far":
            parts.append(box((u*.827,.48,.945),(.18,.072,.097),TRIM))
    return parts


def wheel():
    # Shallow pressed dish, small circular recesses at the four bolts,
    # narrow trims and a rolled outer edge with distinct shadow lines.
    profile = [(.066,.172),(.071,.197),(.073,.229),(.069,.252),(.059,.275),
               (.048,.281),(.031,.281),(.026,.275),(.022,.281)]
    tire = profile+[(-x,r) for x,r in reversed(profile)]
    parts = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(tire)],24),
             spin([(.08,0,None),(.079,.031,TRIM),(.071,.034,TRIM),(.055,.037,RIM),
                   (.051,.069,RIM),(.065,.083,ENAMEL),(.071,.094,ENAMEL),
                   (.065,.101,ENAMEL),(.053,.108,RIM)],24),
             vents(.053,.108,.142,8,.37,ENAMEL,.42),
             spin([(.053,.142,None),(.064,.151,ENAMEL),(.067,.157,ENAMEL),
                   (.062,.161,RIM),(.065,.166,TRIM),(.069,.174,CHROME),
                   (-.063,.174,TRIM),(-.063,0,TRIM)],24)]
    for i in range(4):
        _,y,z = polar(0,.054,i*math.pi/2)
        parts.append(spin([(.073,0,None),(.069,.01,RIM),(.059,.011,CHROME),
                           (.056,.014,TRIM),(.05,.016,TRIM)],6,(y,z)))
    for o in parts:
        finish(o,34)
    return join("wheel",parts)


def build():
    parts,panes = [],[]
    skin = shell(parts)
    cabin(parts,panes)
    nose(parts)
    tail(parts,skin)
    bumpers(parts)
    interior(parts)
    for o in parts+panes:
        if not o.data.polygons[0].use_smooth:
            finish(o,34)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("hatch205",AXLE,RADIUS,.145,TRACK,.174,lambda p:p.z>.179,
             lift=.018,far_only=traffic),build)
