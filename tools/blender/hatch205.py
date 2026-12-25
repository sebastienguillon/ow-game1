"""First-series five-door 1.1 GL. See carkit.py for build instructions.
Dimensions from L'Expert Automobile, 205 essence, section 1.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcars import *

AXLE, TRACK, RADIUS = 1.21,.6625,.281
HEIGHT = Curve((-1.742,.723),(-1.733,.751),(-1.698,.794),(-1.598,.849),(-1.54,.861),
               (-.811,.867),(.214,.852),(.74,.838),(.981,.817),(1.389,.755),(1.592,.714),
               (1.738,.681),(1.771,.669),(1.789,.649))
WIDTH = Curve((-1.742,.71),(-1.725,.736),(-1.658,.761),(-1.329,.771),(-.415,.781),
              (.674,.777),(1.321,.766),(1.674,.752),(1.763,.728),(1.789,.69))


def section(y):
    h,w = HEIGHT(y),WIDTH(y)
    bottom = .178+.096*smooth(-.904,-1.742,y)+.039*smooth(1.524,1.789,y)
    line = .542-.016*y
    r = .056-.015*smooth(1.3,1.77,y)
    half = [(0,bottom),(w-.116,bottom),(w-.083,bottom+.004),(w-.066,bottom+.021),
            (w-.057,bottom+.052),(w-.048,bottom+.067),(w-.037,bottom+.084),
            (w-.024,bottom+.124),(w-.008,line-.076),(w-.003,line-.029),(w,line-.003),
            (w,line),(w-.003,line+.006),(w-.005,line+.014)]
    for t in (.248,.493,.731,1):
        half.append((w-.005-.017*t*t,line+.014+(h-r-line-.014)*t))
    for a in np.linspace(0,math.pi/2,7)[1:]:
        half.append((w-.022-r*(1-math.cos(a)),h-r*(1-math.sin(a))))
    # A shallow raised pressing either side of the bonnet centre.
    edge = half[-1][0]
    for t in (.052,.113,.161,.204,.254,.32,.412,.544,.66,.82,1):
        dy = .018*t*(2-t)+.008*smooth(.163,.237,t)*smooth(.686,1.054,y)
        half.append((edge*(1-t),h+dy-.004*math.exp(-((t-.074)/.048)**2)))
    return half


def end_y(x,z,sign):
    if sign>0:
        return 1.789-.091*x*x-.271*max(0,z-.46)-.124*smooth(.423,.211,z)
    return -1.742+.046*x*x+.081*smooth(.434,.238,z)+.034*max(0,z-.63)


def form(x,y,z):
    front = smooth(1.234,1.789,y)
    rear = smooth(-1.34,-1.742,y)
    return x,y+(end_y(x,z,1)-1.789)*front+(end_y(x,z,-1)+1.742)*rear,z


def shell(parts):
    stations = [-1.742,-1.737,-1.727,-1.709,-1.688,-1.664,-1.634,-1.61,
                *np.linspace(-1.57,1.639,55),1.69,1.724,1.752,1.77,1.782,1.789]
    wells = []
    for axle,rise,power in [(AXLE,.353,.869),(-AXLE,.303,.671)]:
        lip = [(axle+.327,.226)]
        lip.extend((axle+.329*math.cos(a),.28+rise*math.sin(a)**power) for a in np.linspace(0,math.pi,33))
        lip.append((axle-.327,.226))
        wells.append((lip,.455))
    floor = [(-1.248,.708),(-.89,.275),(.537,.275),(.709,1.03),(-1.248,1.03)]
    skin = pressing(stations,section,form,wells,floor,.657,parts)
    trim = []
    for path,tub in wells:
        trim.append(flare(skin,path,[(-.004,-.013),(-.004,.012),(.006,.017),(.016,.017),
                                     (.031,.011),(.047,.004),(.056,-.002)]))
    # Front door follows the windscreen, rear door wraps around the tub.
    for edge in [[(.727,.833),(.775,.772),(.8,.668),(.803,.541),(.795,.395),(.776,.243)],
                 [(-.238,.846),(-.208,.707),(-.191,.527),(-.198,.348),(-.213,.245)],
                 [(-1.28,.859),(-1.259,.804),(-1.187,.678),(-1.109,.611),(-.951,.559),
                  (-.889,.493),(-.836,.37),(-.812,.246)]]:
        trim.append(ribbon(skin,SIDE_R,smooth_line(edge,5),.0048,TRIM,.002,step=.016))
    # The slim black rub strip sits in the return of the long horizontal crease.
    for lo,hi in [(-.941,-.197),(-.185,.795),(.81,.939)]:
        edge = [(y,.519-.016*y) for y in np.linspace(lo,hi,13)]
        trim.append(ribbon(skin,SIDE_R,edge,.035,TRIM,.006,step=.039,crown=.006))
        trim.append(ribbon(skin,SIDE_R,[(y,z+.005) for y,z in edge],.005,RIM,.013))
    trim.append(ribbon(skin,SIDE_R,[(-.843,.226),(.86,.226)],.015,TRIM,.003,crown=.004))
    for y,z in [(-.105,.742),(-1.025,.761)]:
        line = rounded([(y-.067,z-.029),(y+.068,z-.029),(y+.079,z+.033),(y-.078,z+.033)],.015,3)
        trim.append(patch("cup",skin,SIDE_R,line,TRIM,.003,.021))
        x = SIDE_R.shoot(skin,(y,z))[0].x
        trim.append(box((x+.009,y,z+.016),(.021,.146,.032),TRIM,.008,3,rot=(0,-.116,0)))
        trim.append(box((x+.018,y,z+.008),(.004,.118,.004),RIM,.001))
    p,n,_ = SIDE_R.shoot(skin,(-.137,.681))
    trim.extend([turned([(-.003,.016),(.004,.016),(.007,.012),(.007,0)],14,CHROME,p,n),
                 tube([p+n*.008+Vector((0,0,dz)) for dz in (-.007,.007)],.002,TRIM,5)])
    p,n,_ = SIDE_R.shoot(skin,(.927,.695))
    trim.append(turned([(-.003,.019),(.006,.02),(.013,.014),(.015,0)],14,AMBER,p,n))
    trim.append(ribbon(skin,FROM_TOP,[(.633,.799),(.641,1.014),(.64,1.269),
                                       (.631,1.505),(.62,1.653)],.005,TRIM,.002,step=.015))
    for x in np.linspace(.075,.514,23):
        trim.append(ribbon(skin,FROM_TOP,[(x,.843),(x,.91)],.008,TRIM,.002))
    parts.extend(trim+mirrored(trim))
    return skin


EAVE = Curve((-1.618,.837),(-1.525,.934),(-1.331,1.099),(-1.126,1.265),(-1.052,1.317),
             (-.957,1.332),(-.562,1.341),(-.066,1.338),(.067,1.329),(.157,1.295),
             (.276,1.212),(.528,1.01),(.753,.815))
EDGE = [-1.618,-1.525,-1.331,-1.126,-1.052,-.957,-.562,-.066,.067,.157,.276,.528,.753]
WINDOWS = [
    [(.614,.872,.025),(.152,1.237,.088),(.041,1.281,.068),(-.289,1.287,.014),(-.198,.878,.012)],
    [(-.288,.88,.012),(-.371,1.287,.014),(-.895,1.285,.035),(-.972,1.254,.044),
     (-1.186,.945,.047),(-1.157,.9,.025)]]
SCREENS = [(1,.753,.13,.79,.081,.052,.748,.568,.049),
           (-1,-1.618,-1.052,.762,.058,.067,.691,.542,.061)]


def side(y,z):
    h = z-.841
    taper = .068*smooth(-.997,-1.625,y)+.038*smooth(.221,.751,y)
    return Vector((.722-.269*h-.127*h*h-taper,y,z))


def crown(u):
    return .035*(1-.641*u*u-.359*u**6)


def cabin(parts,panes=None):
    greenhouse(parts,panes,EDGE,[-1.052,-.957,-.562,-.066,.067,.13],WINDOWS,SCREENS,
               side,EAVE,crown,False)
    trim = []
    # Rear quarter glass and the slanted central post.
    post = [side(-.837-.022*t,.889+.397*t) for t in np.linspace(0,1,7)]
    if panes is None:
        trim.append(tube([post[0],post[-1]],.011,TRIM,4))
        parts.extend(trim+mirrored(trim))
        return
    trim += [tube(post,.012,TRIM,6),
             tube([side(-.238-.091*t,.846+.477*t) for t in np.linspace(0,1,10)],.0034,TRIM,5),
             tube([side(y,z) for y,z in resample([(-1.28,.854),(-1.306,.91),(-1.267,.994),
                                                   (-1.062,1.289),(-1.024,1.316)],.023,False)],.0034,TRIM,5)]
    for a,b in [((.707,.854),(-.231,.863)),((-.244,.863),(-1.185,.883))]:
        trim.append(tube([side(*p) for p in resample([a,b],.043,False)],.009,TRIM,6))
    # Small triangular sail mounts, with rectangular black door mirrors.
    poly = [(.618,.873),(.451,1.002),(.423,.871)]
    trim += [curved_panel(poly,[],lambda y,z:side(y,z)+Vector((.008,0,0)),(-1,0,0),False,TRIM),
             tube([(.682,.498,.914),(.776,.479,.913),(.815,.491,.93)],.022,TRIM,7),
             box((.84,.49,.949),(.161,.075,.103),TRIM,.026,4,rot=(0,0,-.265),taper=(.95,.96)),
             box((.83,.454,.949),(.141,.012,.082),REFLECTOR,.005,2,rot=(0,0,-.265))]
    parts.extend(trim+mirrored(trim))
    # The fuel cap sits high in the right rear pillar on the five-door.
    p = side(-1.432,.897)
    n = (1,-.143,.276)
    parts += [turned([(-.006,.054),(.007,.054),(.009,.049),(.009,0)],24,CHROME,p,n),
              turned([(.008,.042),(.016,.039),(.015,0)],24,TRIM,p,n),
              turned([(.015,.012),(.018,0)],12,RIM,p,n)]
    parts += [turned([(-.008,.02),(.015,.017),(.021,0)],14,TRIM,(0,.032,1.361),(0,0,1)),
              tube([(0,.032,1.379),(0,-.489,1.571)],.0027,RIM,6)]


def fascia(x,z,s,depth):
    # The indicators wrap around onto the wing.
    turn = .056*max(0,(abs(x)-.663)/.102)**2
    return Vector((x,end_y(x,z,s)+s*(depth-turn),z))


def lens(poly,s,material,n):
    """Convex trapezoidal lamp with vertical refracting flutes."""
    rows = []
    for i,t in enumerate(np.linspace(0,1,n*2+1)):
        a = Vector(poly[0]).lerp(Vector(poly[1]),t)
        b = Vector(poly[3]).lerp(Vector(poly[2]),t)
        row = []
        for u in (0,.081,.37,.73,.941,1):
            x,z = a.lerp(b,u)
            d = .027+.004*4*u*(1-u)+.005*4*t*(1-t)+.00085*(i%2)
            row.append(fascia(x,z,s,d))
        rows.append(row)
    obj = sheet(rows,material,(0,-s,0))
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
    # Three body-colour slats, pitched forward over the black radiator.
    grille = rounded([(-.408,.489),(.408,.489),(.45,.659),(-.45,.659)],.009,3)
    parts.append(panel(grille,1,TRIM,.005))
    for z in (.514,.562,.61):
        w = .391+(z-.49)*.234
        parts.append(sheet([[fascia(x,z+h,1,d) for x in np.linspace(-w,w,19)]
                            for h,d in [(-.013,.009),(-.012,.025),(-.007,.032),
                                        (.008,.032),(.014,.028),(.014,.009)]],PAINT,(0,-1,0)))
    for x in np.linspace(-.377,.377,19):
        parts.append(tube([fascia(x,z,1,.008) for z in (.497,.651)],.0023,CABIN,5))
    trim = []
    frame = rounded([(.392,.483),(.75,.488),(.729,.69),(.43,.664)],.012,4)
    trim += [panel(frame,1,TRIM,.019,.018),
             tube([fascia(x,z,1,.023) for x,z in resample(frame,.019)],.006,TRIM,6,True)]
    light = [(.404,.496),(.675,.502),(.655,.671),(.439,.653)]
    trim += [lens(light,1,LAMP,25),lens([(.681,.502),(.746,.502),(.722,.68),(.661,.671)],1,AMBER,10),
             tube([fascia(x,z,1,.028) for x,z in resample(light,.029)],.0035,REFLECTOR,6,True)]
    parts.extend(trim+mirrored(trim))
    # Sloped lower air dam. Slim openings extend past the number plate.
    intake = rounded([(-.502,.281),(.502,.281),(.56,.397),(-.56,.397)],.021,3)
    parts.append(panel(intake,1,TRIM,.014))
    for z in (.303,.334,.365):
        w = .499+(z-.283)*.455
        parts.append(sheet([[fascia(x,z+dz,1,d) for x in np.linspace(-w,w,19)]
                            for dz,d in [(-.009,.014),(0,.03),(.005,.028),(.012,.014)]],CABIN,(0,-1,.3)))
    parts.extend(number_plate(Vector((0,1.831,.344)),False,TRIM,PLATE,(.491,.108),RIM,"5826 QA 75"))


def tail(parts,skin):
    # Black ribbed rear appliqué across the hatch between the early vertical lenses.
    outline = rounded([(-.587,.522),(.587,.522),(.579,.692),(-.579,.692)],.012,3)
    parts.append(panel(outline,-1,TRIM,.007))
    for z in np.linspace(.536,.677,7):
        parts.append(sheet([[fascia(x,z+h,-1,d) for x in np.linspace(-.58,.58,21)]
                            for h,d in [(-.007,.008),(-.002,.016),(.004,.017),(.009,.008)]],CABIN,(0,1,0)))
    parts += [turned([(0,.03),(.021,.03),(.025,.025),(.023,0)],16,TRIM,(0,-1.747,.603),(0,-1,0)),
              turned([(0,.013),(.003,.011),(.003,0)],12,CHROME,(0,-1.772,.603),(0,-1,0))]
    trim = []
    frame = rounded([(.584,.517),(.759,.517),(.746,.701),(.578,.695)],.014,3)
    trim += [panel(frame,-1,TRIM,.022,.019),
             lens([(.593,.529),(.656,.529),(.651,.596),(.591,.595)],-1,REFLECTOR,7),
             lens([(.591,.602),(.651,.603),(.647,.686),(.588,.684)],-1,TAIL,7),
             lens([(.661,.529),(.749,.531),(.737,.687),(.653,.686)],-1,AMBER,9)]
    trim.append(ribbon(skin,FROM_BACK,[(0,.711),(.484,.71),(.564,.71),(.582,.725),(.606,.789),
                                         (.621,.849)],.005,TRIM,.002,step=.013))
    parts.extend(trim+mirrored(trim))
    parts.extend(number_plate(Vector((0,-1.761,.338)),True,TRIM,PLATE,(.491,.109),RIM,"5826 QA 75"))
    parts += [box((-.396,-1.712,.336),(.141,.037,.063),TRIM,.013),
              box((-.396,-1.732,.336),(.126,.012,.049),TAIL,.005),
              tube([(-.412,-1.524,.25),(-.467,-1.67,.24),(-.467,-1.767,.225)],.022,RIM,14),
              turned([(0,.02),(.001,0)],14,TRIM,(-.467,-1.767,.225),(0,-1,-.156))]


def bumpers(parts):
    # A fine anodised strip follows the rubber sections right around the corners.
    for s,y,z in [(1,1.885,.443),(-1,-1.81,.464)]:
        half = [(0,y),(.357,y-s*.009),(.654,y-s*.033),(.737,y-s*.063),(.771,y-s*.113),
                (.781,y-s*.191),(.777,y-s*.274),(.774,s*1.536)]
        path = smooth_line(mirror_x(half[::-1]),3)
        profile = [(z+h,d) for h,d in [(.053,.102),(.055,.041),(.05,.014),(.041,.004),(.011,0),
                                        (-.008,0),(-.042,.008),(-.055,.019),(-.058,.084)]]
        parts += [rail(path,profile,TRIM,s*1.25),rail(path,[(z+h,d) for h,d in
                  [(-.004,.003),(-.004,-.004),(.007,-.004),(.007,.003)]],RIM,s*1.25)]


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
    for s,y,z in [(1,1.886,.443),(-1,-1.81,.464)]:
        path = [Vector(p) for p in mirror_x([(.778,s*1.536),(.78,y-s*.123),(.705,y-s*.048),
                                             (.454,y-s*.019),(0,y)])]
        parts.append(rail(path,[(z+.056,.123),(z+.056,0),(z-.054,0),(z-.054,.123)],TRIM,s*1.31))
        parts.append(box((0,y-s*.042,.339),(.489,.012,.108),TRIM))
    for s,w,lo,hi in [(1,.429,.484,.653),(-1,.598,.522,.694)]:
        parts.append(sheet([[fascia(x,z,s,.019) for x in (-w,0,w)] for z in (lo,hi)],TRIM,(0,-s,0)))
    for z in (.514,.562,.61):
        parts.append(sheet([[fascia(x,z+dz,1,.039) for x in (-.411,0,.411)]
                            for dz in (-.013,.013)],PAINT,(0,-1,0)))
    for u in SIDES:
        for s,a,b,lo,hi,m in [(1,.408,.675,.494,.662,LAMP),(1,.675,.749,.501,.671,AMBER),
                                (-1,.589,.664,.528,.692,TAIL),(-1,.664,.748,.528,.692,AMBER)]:
            parts.append(sheet([[fascia(u*x,z,s,.039) for x in (a,b)] for z in (lo,hi)],m,(0,-s,0)))
        parts.append(sheet([[(u*.785,y,z-.016*y) for y in (-.923,.927)] for z in (.498,.529)],
                           TRIM,(-u,0,0)))
        if level=="far":
            parts.append(box((u*.827,.48,.945),(.18,.072,.097),TRIM))
    return parts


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
    return join("body",parts),join("glass",panes),steel_wheel(RADIUS,.145,.174,False)


if __name__ == "__main__":
    run(Spec("hatch205",AXLE,RADIUS,.145,TRACK,.174,lambda p:p.z>.179,
             lift=.018,far_only=traffic),build)
