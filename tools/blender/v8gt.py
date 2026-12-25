"""Early eighties 5.3-litre V8 fastback with a faired grille and chin spoiler.
See carkit.py for the Blender command. Distances in metres, nose at +Y.
"""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grand_touring import *
from saloon import pressing, rolled_edge

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.305,.76,.342,.235,.207
REAR, NOSE = -2.332,2.118
WIDTH = Curve((REAR,.806),(-2.307,.839),(-2.239,.859),(-1.986,.889),
              (-1.382,.91),(-.903,.887),(-.255,.872),(.422,.875),(.803,.889),
              (1.305,.904),(1.834,.896),(2.036,.881),(2.101,.863),(NOSE,.825))
# This car has a dipping waist, high rear quarters and a long downward
# sweep from the tops of the front wheelarches to the inset lamps.
WING = Curve((REAR,.884),(-2.302,.894),(-2.178,.886),(-1.895,.906),
             (-1.349,.934),(-.879,.926),(-.267,.895),(.388,.887),
             (.84,.909),(1.21,.913),(1.527,.887),(1.807,.825),
             (2.008,.772),(2.099,.735),(NOSE,.701))
CENTRE = Curve((REAR,.902),(-2.301,.926),(-2.127,.906),(-1.897,.907),
               (-.907,.893),(.476,.883),(.942,.889),(1.267,.869),
               (1.651,.826),(1.918,.788),(2.088,.744),(NOSE,.718))
# The central panel shoulders down on either side, with the driving
# lamps tucked into its two shoulders.
GRILLE = [(0,.69),(.368,.69),(.388,.686),(.408,.67),(.429,.657),
          (.496,.648),(.528,.641),(.545,.615),(.548,.54),(.541,.512),
          (.521,.5),(.494,.496),(0,.496)]
VENT = [(.556,.702),(.938,.702),(.893,.627),(.521,.627)]
MAIN, DRIVING = .697,.324


def project(x,y,z):
    # The outer corners and valances turn away in plan as well as in elevation.
    f = smooth(1.62,NOSE,y)
    r = smooth(-1.83,REAR,y)
    retreat = .05*x*x+.034*(x/.86)**8
    return (x,y-f*(retreat+.028*smooth(.718,.474,z)+.041*smooth(.417,.21,z))
            +r*(.73*retreat+.045*smooth(.88,.52,z)+.048*smooth(.512,.342,z)),z)


def section(y,level=None):
    w,h,d = WIDTH(y),WING(y),CENTRE(y)
    low = .171+.148*smooth(-1.365,-1.876,y)+.027*smooth(-1.88,-2.28,y)+.014*smooth(1.575,2.1,y)
    chin = smooth(1.69,1.98,y)
    hip = .583+.043*smooth(.225,-1.892,y)-.073*chin
    z = lambda t: low+t*(hip-low)
    # Wide and shallow, with rounded shoulders that fade out towards the scuttle.
    dome = .049*smooth(.575,.834,y)*smooth(1.754,1.631,y)
    shoulder = .393-.089*smooth(.64,1.83,y)
    wing = smooth(1.768,NOSE,y)
    pts = [(0,low),(w-.169,low),(w-.114+.067*chin,low+.014),
           (w-.074+.045*chin,low+.056),(w-.048+.029*chin,z(.34)),
           (w-.029+.018*chin,z(.69)),(w-.018+.014*chin,hip-.025),
           (w-.016+.013*chin,hip-.007),(w-.016+.013*chin,hip+.012),
           (w-.004,hip+.066),(w,hip+.086),(w-.009,max(hip+.109,h-.072)),
           (w-.027,h-.033),(w-.046,h-.016),(w-.079,h-.003),(w-.119,h),
           (.669,h-.003),(.606,.61*h+.39*d-.009),(.546,d-.013-.013*wing),
           (.467,d-.012-.012*wing),(.421,d-.009),(.397,d-.005),
           (shoulder,d),(shoulder-.019,d+.055*dome),(shoulder-.038,d+.268*dome),
           (shoulder-.061,d+.684*dome),(shoulder-.079,d+.847*dome),
           (shoulder-.119,d+.942*dome),(.124,d+.97*dome+.004),(0,d+dome+.006)]
    if level:
        ids = [0,3,6,9,11,14,18,22,26,29] if level=="far" else [0,3,8,13,22,27,29]
        return [project(pts[i][0],y,pts[i][1]) for i in ids]
    return pts


def radiator():
    return rounded(mirror_x(GRILLE),.009,3)


def body(parts):
    stations = [REAR,-2.328,-2.313,-2.292,-2.252,-2.208,-2.168,
                *np.linspace(-2.128,1.559,64),1.613,1.649,1.679,1.718,1.754,1.781,
                1.799,1.819,1.852,1.904,1.967,2.014,2.056,2.084,2.101,2.112,NOSE]
    hull = pressing(stations,section,project)
    skin = Skin(hull)
    room = [(-1.556,.247),(.425,.247),(.537,.958),(-1.574,.981)]
    cuts = [prism(room,"x",-.698,.698,CABIN),
            prism(radiator(),"y",1.995,2.26,TRIM),
            prism(rounded([(-.374,.253),(.374,.253),(.374,.425),(-.374,.425)],.025),"y",1.94,2.23,TRIM),
            prism(rounded([(-.803,.541),(.803,.541),(.82,.693),(-.82,.693)],.037),"y",-2.45,-2.186,PAINT)]
    one = []
    for axle in (-AXLE,AXLE):
        # Distinct pressed flare and a rolled return into the wheel tub.
        arch = [(axle+.439,.117),(axle+.409,.242)]
        arch += [(axle+.396*math.cos(a),.334+.371*math.sin(a))
                 for a in np.linspace(0,math.pi,35)]
        arch += [(axle-.409,.242),(axle-.439,.117)]
        for s in SIDES:
            cuts.append(prism(arch,"x",s*.493,s*1.1,TRIM))
        one.append(rolled_edge(skin,arch,.013,.055))
    for s in SIDES:
        eye = [(s*MAIN+.116*math.cos(a),.608+.112*math.sin(a))
               for a in np.linspace(0,math.tau,40,False)]
        lower = [(s*x,z) for x,z in ((.451,.282),(.631,.282),(.631,.397),(.451,.397))]
        cuts.extend([prism(eye,"y",1.93,2.259,PAINT),prism(rounded(lower,.022),"y",1.943,2.223,TRIM),
                     prism(rounded(VENT,.015),"x",s*.817,s*1.1,TRIM)])
    cut_body(hull,cuts)
    parts.append(hull)
    # The side cove narrows towards the rear, with a bright blade across the intake.
    one.extend([ribbon(skin,SIDE_R,rounded(VENT,.013,4),.007,RIM,.002,True),
                ribbon(skin,SIDE_R,[(.493,.663),(.978,.663)],.018,CHROME,.005,crown=.005)])
    for y in np.linspace(.565,.88,12):
        at = SIDE_R.shoot(skin,(y,.654))[0]
        one.append(box((at.x-.037,y,.665),(.021,.004,.079),CABIN))
    for seam in [[(.404,.886),(.42,.764),(.425,.523),(.389,.272)],
                 [(-.855,.905),(-.866,.824),(-.824,.692),(-.778,.331),(-.774,.272)]]:
        one.append(ribbon(skin,SIDE_R,smooth_line(seam,6),.005,TRIM,.002))
    one += [ribbon(skin,SIDE_R,[(-.884,.269),(.889,.269)],.073,RIM,.005,crown=.006),
            ribbon(skin,SIDE_R,[(-.89,.302),(.889,.302)],.012,CHROME,.011),
            ribbon(skin,SIDE_R,[(-.884,.197),(.883,.197)],.058,TRIM,.004),
            ribbon(skin,FROM_TOP,[(.683,.66),(.678,1.756),(.674,1.832),(.652,1.864),(.615,1.874),(0,1.881)],
                   .005,TRIM,.002,step=.015),
            ribbon(skin,FROM_TOP,[(.656,-1.84),(.616,-2.276),(.61,-2.306)],.006,TRIM,.002)]
    line = rounded([(-.79,.786),(-.658,.786),(-.653,.824),(-.805,.824)],.018)
    handle = SIDE_R.shoot(skin,(-.72,.806))[0]
    one += [patch("cup",skin,SIDE_R,line,TRIM,.002,.023),
            box(handle+Vector((.012,0,.013)),(.032,.174,.017),CHROME,.008,3)]
    lock,n,_ = SIDE_R.shoot(skin,(-.773,.743))
    one.extend([turned([(-.005,.014),(.006,.014),(.006,0)],14,CHROME,lock,n),
                turned([(.005,.007),(.009,.007),(.012,0)],14,TRIM,lock,n)])
    at = SIDE_R.shoot(skin,(1.839,.66))[0]
    one.extend([box(at,(.024,.084,.031),CHROME,.01,3),
                box(at+Vector((.009,0,0)),(.022,.079,.027),AMBER,.01,3)])
    parts.extend(one+mirrored(one))
    at,n,_ = FROM_TOP.shoot(skin,(.743,-1.913))
    parts.extend([turned([(-.009,.061),(.004,.061),(.004,0)],24,TRIM,at,n),
                  turned([(.003,.055),(.008,.053),(.013,.041),(.014,0)],24,CHROME,at,n)])
    for a,b in [(-1.776,-1.57),(.49,.558)]:
        parts.append(patch("shelf",skin,FROM_TOP,[(-.674,a),(.674,a),(.674,b),(-.674,b)],CABIN,.005,.062))


EAVE = Curve((-1.842,.884),(-1.669,.969),(-1.316,1.117),(-1.062,1.215),
             (-.798,1.279),(-.49,1.297),(-.222,1.292),(-.102,1.272),
             (-.022,1.218),(.473,.866))
WINDOWS = [[(.359,.909,.014),(-.125,1.236,.03),(-.207,1.253,.046),
            (-.81,1.244,.017),(-.779,.939,.014)],
           [(-.826,.943,.015),(-.855,1.24,.018),(-1.036,1.186,.042),
            (-1.223,1.111,.055),(-1.204,.968,.051),(-1.111,.96,.03)]]


def side(y,z):
    dz = z-.891
    return Vector((.772-.385*dz-.202*dz*dz-.075*smooth(-.918,-1.873,y),y,z))


def roof(y,u):
    z = EAVE(y)
    return Vector((u*side(y,z).x,y,z+.042*(1-.59*u*u-.41*u**6)))


def forward(u,t):
    p = roof(.473-.575*t,u)
    p.y += .121*(1-u*u)*(1-t)
    p.z -= .028*(1-u*u)*(1-t)
    return p


def backlight(u,t):
    p = roof(-1.842+1.044*t,u)
    p.y -= .044*(1-u*u)*(1-t)
    p.z -= .015*(1-u*u)*(1-t)
    return p


def cabin(parts,panes,level=None):
    detail = level is None
    one,glass = [],[]
    # A short upright quarter light and a long tapered C pillar. The lower
    # edge of the chrome surround climbs towards the top of the rear wing.
    outline = [(y,EAVE(y)) for y in np.linspace(-1.842,.473,49 if detail else 12)]
    outline += [(.473,.848),(-1.842,.848)]
    panel = prism(outline,"x",-.022 if detail else -.008,0,PAINT)
    cut(panel,[prism(rounded(line,.023,5 if detail else 1),"x",-.065,.08,TRIM) for line in WINDOWS])
    bm = bmesh.new()
    bm.from_mesh(panel.data)
    bmesh.ops.triangulate(bm,faces=bm.faces)
    if not detail:
        # Traffic glass is opaque, so only the exterior pressing can be seen.
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.x<.9],context='FACES')
    else:
        bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.113],cuts=2)
    for v in bm.verts:
        v.co.x += side(v.co.y,v.co.z).x
    bm.to_mesh(panel.data)
    bm.free()
    one.append(panel)
    if detail:
        for line in WINDOWS:
            side_window(one,glass,line,side,True)
        edge = [side(y,EAVE(y)-.009) for y in np.linspace(-1.411,.466,31)]
        one += [tube(edge,.007,CHROME,6),
                tube([side(-.801-.037*t,.93+.326*t)+Vector((.008,0,0))
                      for t in np.linspace(0,1,7)],.009,CHROME,8),
                tube([side(.12,.918),side(.078,1.093)],.009,CHROME,6)]
        # Small polished mirrors on a low stalk rising from the door.
        one += [box((.778,.187,.901),(.116,.095,.019),CHROME,.008,2),
                tube([(.811,.189,.897),(.834,.187,.926),(.856,.19,.958)],.012,CHROME,8),
                box((.875,.191,.989),(.14,.077,.096),CHROME,.021,3,rot=(0,.051,-.23)),
                box((.869,.163,.989),(.132,.031,.087),TRIM,.014,3,rot=(0,.051,-.23)),
                box((.864,.146,.989),(.118,.011,.078),REFLECTOR,.005,2,rot=(0,.051,-.23))]
        parts += [tube([(0,-.106,1.279),(0,-.128,1.185)],.008,TRIM),
                  box((0,-.142,1.187),(.205,.038,.071),TRIM,.016,3),
                  box((0,-.163,1.187),(.183,.009,.054),RIM,.004)]
        panes.extend(glass+mirrored(glass))
    elif level=="far":
        one += [box((.871,.19,.989),(.141,.077,.095),CHROME),
                tube([(.778,.19,.894),(.863,.195,.964)],.017,CHROME,4)]
    parts.extend(one+mirrored(one))
    cap = sheet([[roof(y,u) for u in np.linspace(-1,1,19 if detail else 7)]
                 for y in np.linspace(-.798,-.102,17 if detail else 4)],PAINT,(0,0,-1))
    parts.append(cap)
    if detail:
        thicken(cap,.019)
    windscreen(parts,panes,forward,PAINT,1,detail,True)
    windscreen(parts,panes,backlight,PAINT,-1,detail)


def bumper(sign,detail):
    y,z = (2.183,.447) if sign>0 else (-2.372,.468)
    half = [(.888,y-sign*.395),(.914,y-sign*.28),(.918,y-sign*.171),
            (.909,y-sign*.109),(.871,y-sign*.075),(.763,y-sign*.057),
            (.626,y-sign*.043),(.358,y-sign*.015),(0,y)]
    if not detail:
        half = [half[i] for i in (0,2,4,6,8)]
    path = [Vector(p) for p in mirror_x(half)]
    if detail:
        path = smooth_line(path,3)
        profile = [(z+h,d) for h,d in [(.028,.156),(.029,.053),(.023,.016),(.013,.003),
                                         (0,0),(-.012,.003),(-.022,.028),(-.023,.151)]]
    else:
        profile = [(z+.028,.141),(z+.026,0),(z-.025,0)]
    return rail(path,profile,CHROME,1.35*sign)


def headlight(x,y,r,z):
    at = (x,y,z)
    aim = (0,1,0)
    # The outer lamps sit well back in their painted nacelles. The inner
    # pair have cylindrical chrome shells and stand just ahead of the grille.
    parts = [turned([(-.093,r),(-.018,r+.005),(-.007,r+.006),(.002,r+.004),
                     (.008,r),(.009,r-.008),(.003,r-.012)],32,CHROME,at,aim),
             turned([(-.007,r-.008),(.007,r-.011),(.015,r*.775),(.022,r*.53),
                     (.024,r*.31),(.026,0)],32,LAMP,at,aim)]
    for u in np.linspace(-.75,.75,13):
        path = []
        for v in np.linspace(-1,1,6):
            h = v*math.sqrt(.715-u*u)
            path.append((x+r*u,y+.0275-.0225*(h*h+u*u),z+r*h))
        parts.append(tube(path,.0013,REFLECTOR,4))
    return parts


def face(parts):
    rim = radiator()
    panel = prism(rim,"y",2.012,2.077,PAINT)
    for v in panel.data.vertices:
        v.co.y -= .053*v.co.x**2
    border = [(x,project(x,NOSE,z)[1]+.003,z) for x,z in resample(rim,.051)]
    parts.extend([panel,tube(border,.009,CHROME,7,True),bumper(1,True)])
    # Shallow concentric bands follow the recess, which falls away at the ends.
    one = headlight(MAIN,2.018,.099,.609)+headlight(DRIVING,2.096,.094,.59)
    for r,offset,m in [(.115,.001,PAINT),(.109,-.027,TRIM)]:
        path = []
        for a in np.linspace(0,math.tau,36,False):
            x,z = MAIN+r*math.cos(a),.608+(r-.004)*math.sin(a)
            path.append((x,project(x,NOSE,z)[1]+offset,z))
        one.append(tube(path,.006,m,6,True))
    one += [turned([(-.009,.111),(.009,.11),(.011,.096)],32,TRIM,(MAIN,1.995,.609),(0,1,0)),
            box((.325,2.095,.491),(.059,.064,.03),TRIM,.009,2)]
    # Sunken cooling slots and turn signals on the painted apron.
    for z in np.linspace(.27,.406,7):
        parts.append(box((0,1.985,z),(.729,.019,.007),CABIN))
    for z in np.linspace(.295,.385,5):
        one.append(box((.539,1.976,z),(.168,.026,.004),CABIN))
    one.extend([box((.727,2.03,.357),(.159,.06,.067),CHROME,.017,3,rot=(0,0,-.165)),
                box((.706,2.066,.357),(.092,.014,.049),AMBER,.006,2,rot=(0,0,-.165)),
                box((.772,2.056,.357),(.039,.015,.048),REFLECTOR,.006,2,rot=(0,0,-.165))])
    for x in np.linspace(.667,.745,8):
        one.append(box((x,2.074-(x-.706)*.165,.357),(.004,.003,.041),AMBER))
    parts.extend(one+mirrored(one))
    # A tapered chin runs from the leading edge of each wheelarch.
    path = smooth_line(mirror_x([(.785,1.737),(.854,1.819),(.868,1.979),(.852,2.031),
                                 (.798,2.064),(.54,2.09),(0,2.109)]),4)
    parts += [rail(path,[(.205,.099),(.201,.02),(.193,0),(.18,.004),(.173,.15)],PAINT,1.21),
              rail(path,[(.193,.007),(.19,-.003),(.184,-.003),(.183,.006)],RIM,1.21)]
    # Small polished strip on the bonnet lip, above the grille.
    for k in SIDES:
        parts.append(tube([(0,2.009,.781),(k*.035,2.006,.782),(k*.067,2,.785)],.005,CHROME,6))
    plate(parts,2.123,.355,"4361 PA 92")


def tail(parts):
    # The turned-up tail is part of the boot pressing. Beneath the shut
    # line a recessed full-width plinth carries both clusters and the lock.
    parts.extend([bumper(-1,True),
                  box((0,-2.204,.616),(1.608,.092,.15),PAINT,.034,3),
                  turned([(-.009,.022),(.028,.02),(.032,0)],20,CHROME,(0,-2.253,.613),(0,-1,0)),
                  box((0,-2.287,.613),(.004,.004,.018),TRIM),
                  box((0,-2.192,.353),(1.362,.315,.164),TRIM,.074,5,taper=(1.11,1))])
    path = [(x,project(x,REAR,.695)[1]-.003,.695) for x in np.linspace(-.616,.616,21)]
    parts.append(tube(path,.003,TRIM,5))
    one = [tube([(.616,project(.616,REAR,z)[1]-.004,z) for z in (.699,.779,.884,.899)],.003,TRIM,6),
           box((.627,-2.24,.617),(.348,.084,.144),CHROME,.023,3),
           box((.627,-2.278,.617),(.335,.017,.127),TRIM,.008,2)]
    for x,w,m in ((.502,.076,REFLECTOR),(.585,.089,AMBER),(.713,.159,TAIL)):
        one.append(box((x,-2.286,.617),(w,.026,.111),m,.01,3))
        for u in np.linspace(x-.394*w,x+.394*w,7):
            one.append(box((u,-2.3,.617),(.003,.004,.091),m))
        for z in (.591,.632):
            one.append(box((x,-2.299,z),(w-.009,.005,.004),m))
    one += [box((.655,-2.318,.452),(.069,.124,.173),CHROME,.024,3),
            box((.655,-2.38,.447),(.053,.046,.147),TRIM,.022,3),
            box((.397,-2.354,.35),(.146,.038,.091),TRIM,.014),
            box((.397,-2.375,.35),(.117,.012,.07),TAIL,.006),
            box((.278,-2.36,.349),(.034,.027,.059),RIM,.009),
            tube([(0,-2.326,.81),(.032,-2.325,.817),(.064,-2.324,.821)],.006,CHROME,7)]
    one += exhaust(.554,-2.373,.287)
    parts.extend(one+mirrored(one))
    plate(parts,-2.371,.35,"4361 PA 92")


def traffic(level):
    # Keep the recessed lamps, grille shoulders, valance slots and dark sill
    # at both distances. The glass is carried over by carkit.
    far = level=="far"
    stations = [REAR,-2.208,-1.69,-1.254,-.391,.558,1.076,1.55,1.68,1.815,2.025,NOSE]
    hull,_ = shell(lambda y: section(y,level),stations,AXLE,.397,.311,[])
    parts = [hull,bumper(1,False),bumper(-1,False)]
    cabin(parts,None,level)
    parts += [sheet([[(x,2.117,z) for x in (-w,w)] for z,w in
                     [(.496,.539),(.645,.536),(.69,.396)]],VINYL,(0,-1,0)),
              box((0,2.065,.339),(.748,.022,.171),TRIM),
              box((0,-2.19,.353),(1.286,.305,.154),TRIM)]
    if far:
        parts.append(tube([(x,2.127,z) for x,z in mirror_x(GRILLE)],.011,CHROME,4,True))
    for y,z in [(2.132,.355),(-2.36,.349)]:
        parts.append(sheet([[(x,y,h) for x in (-.232,.232)] for h in (z-.055,z+.055)],
                           TRIM if y>0 else RIM,(0,-y,0)))
    one = [box((.541,2.048,.339),(.175,.021,.111),TRIM)]
    # Keep one normal across each distant lens. A cone picks up the
    # reflection of the sky on just a few facets, splitting the light.
    for x,y,z in [(DRIVING,2.13,.59),(MAIN,2.104,.609)]:
        lens = [(x+.087*math.cos(a),y,z-.087*math.sin(a))
                for a in np.linspace(0,math.tau,12,False)]
        one.append(make("lens",lens,[list(range(len(lens)))],LAMP))
        one.append(turned([(-.012,.104),(0,.087)],12,TRIM,(x,y,z),(0,1,0)))
    one.append(sheet([[(x,-2.306,z) for x in (.466,.79)] for z in (.558,.682)],TAIL,(0,1,0)))
    if far:
        one += [sheet([[(x,-2.311,z) for x in (.456,.625)] for z in (.561,.679)],AMBER,(0,1,0)),
                sheet([[(x,2.062,z) for x in (.663,.796)] for z in (.326,.389)],AMBER,(0,-1,0)),
                sheet([[(.896,y,z) for y,z in row] for row in [VENT[:2],VENT[3:1:-1]]],TRIM,(-1,0,0)),
                box((.837,0,.276),(.021,1.741,.054),CHROME)]
    parts.extend(one+mirrored(one))
    return parts


def wire_alloy():
    # A machined lip and two interlacing rows of angled spokes, with
    # the brake disc visible in the gaps. Each spoke has a folded ridge.
    w = TIRE_W/2
    tire = [(w*.77,LIP-.005),(w*.95,.227),(w,.281),(w*.953,.313),
            (w*.82,.336),(w*.662,RADIUS),(.035,RADIUS),(.03,.336),(.026,RADIUS)]
    tire += [(-x,r) for x,r in reversed(tire)]
    parts = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(tire)],24),
             spin([(.028,0,None),(.028,.128,TRIM),(.024,.141,CABIN),(.017,.168,TRIM),
                   (.069,.171,TRIM),(.083,.175,RIM),(.095,.191,CHROME),
                   (.102,.199,RIM),(.097,.205,CHROME),(-.088,.208,TRIM),(-.087,0,TRIM)],24),
             spin([(.108,0,None),(.108,.025,TRIM),(.11,.028,CHROME),(.108,.034,RIM),
                   (.092,.043,RIM),(.088,.063,RIM),(.077,.071,RIM),(.026,.062,TRIM)],24)]
    for phase in np.linspace(0,math.tau,24,False):
        for s in SIDES:
            rows = []
            for t in (0,.48,1):
                a = phase+s*.24*t
                y,z = math.cos(a),math.sin(a)
                r = .06+.119*t
                width = .005+.005*t
                x = .088-.013*t+s*.004
                rows.append([(x+h,y*r-z*b,z*r+y*b) for b,h in [(-width,-.008),(0,0),(width,-.008)]])
            parts.append(sheet(rows,RIM,(-1,0,0)))
    for a in np.linspace(0,math.tau,5,False):
        centre = (.05*math.cos(a),.05*math.sin(a))
        parts.append(spin([(.101,0,None),(.101,.008,CHROME),(.096,.01,TRIM),(.086,.013,RIM)],6,centre))
    for o in parts:
        finish(o,34)
    return join("wheel",parts)


def build():
    parts,panes = [],[]
    body(parts)
    cabin(parts,panes)
    face(parts)
    tail(parts)
    cockpit(parts,.374,-.196,.438,False)
    parts += [box((0,-1.122,.451),(1.29,.462,.137),SEAT,.062,3),
              box((0,-1.388,.667),(1.318,.177,.419),SEAT,.069,3,rot=(.325,0,0))]
    return assemble(parts,panes,wire_alloy())


if __name__ == "__main__":
    run(Spec("v8gt",AXLE,RADIUS,TIRE_W,TRACK,LIP,lambda p: True,lift=.016,far_only=traffic),build)
