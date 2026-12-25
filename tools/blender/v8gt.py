"""Early eighties 5.3-litre V8 fastback, with the deep apron and driving lights.
See carkit.py for the Blender command.
"""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grand_touring import *

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.305,.76,.347,.235,.201
WIDTH = Curve((-2.332,.813),(-2.321,.846),(-2.27,.867),(-1.97,.886),
              (-1.382,.913),(-1.138,.9145),(-.594,.891),(.332,.882),(.85,.892),
              (1.387,.911),(1.834,.899),(2.056,.876),(2.107,.855),(2.118,.829))
WING = Curve((-2.332,.881),(-2.319,.896),(-2.28,.884),(-2.152,.864),
             (-1.751,.878),(-1.246,.897),(-.651,.891),(.236,.88),
             (.558,.885),(.891,.888),(1.349,.884),(1.767,.851),
             (1.995,.809),(2.085,.773),(2.118,.749))
CENTRE = Curve((-2.332,.901),(-2.315,.916),(-2.26,.9),(-2.012,.857),
               (-1.02,.873),(.526,.875),(1.25,.871),(1.725,.852),
               (1.948,.832),(2.078,.806),(2.118,.781))
# Stepped droop at each end of the familiar broad-shouldered radiator aperture.
GRILLE = [(.0,.744),(.373,.744),(.394,.738),(.429,.71),(.512,.697),
          (.539,.678),(.545,.643),(.541,.581),(.52,.555),(.472,.55),(0,.55)]
VENT = [(.484,.708),(.804,.709),(.883,.641),(.534,.625)]


def section(y,level=None):
    w,h,d = WIDTH(y),WING(y),CENTRE(y)
    low = .177+.143*smooth(-1.575,-2.323,y)+.036*smooth(1.575,2.1,y)
    # A roll under the doors which progressively disappears in the apron.
    chin = smooth(1.661,1.982,y)
    a = w-.121+.084*chin
    b = w-.058+.037*chin
    hip = h-.232
    z = lambda t: low+t*(hip-low)
    # In plan view the sides of the bulge pull together towards the nose.
    dome = .107*smooth(.527,.782,y)*smooth(1.831,1.738,y)
    shoulder = .362-.055*smooth(.662,1.73,y)
    cutback = .023*smooth(1.689,2.118,y)
    pts = [(0,low),(a-.083,low),(a-.017,low+.011),(a,low+.033),
           (b,z(.32)),(w-.026+.014*chin,z(.506)),(w-.009,z(.716)),
           (w,z(.984)),(w-.004,h-.156),(w-.015,h-.104),(w-.032,h-.051),
           (w-.052,h-.021),(w-.074,h-.008),(w-.101,h),(w-.128,h+.002),
           (.647,h-.003),(.568,.45*h+.55*d-.013),(.504,d-.011-cutback),
           (.444,d-.011-cutback),(.407,d-.008),(.384,d-.004),
           (shoulder,d),(shoulder-.019,d+.055*dome),(shoulder-.03,d+.179*dome),
           (shoulder-.043,d+.657*dome),(shoulder-.057,d+.793*dome),
           (shoulder-.081,d+.876*dome),(.153,d+.956*dome+.003),(0,d+dome+.006)]
    if level:
        pts = [pts[i] for i in ([0,3,6,8,11,14,18,21,25,28] if level=="far" else [0,3,7,12,21,26,28])]
    return [(x,y,z) for x,z in pts]


def radiator():
    return rounded(mirror_x(GRILLE),.016,3)


def body(parts):
    stations = [-2.332,-2.329,-2.319,-2.291,-2.266,-2.226,-2.166,
                *np.linspace(-2.108,1.689,61),1.723,1.748,1.769,1.792,1.814,1.832,
                1.862,1.914,1.969,2.014,2.056,2.084,2.101,2.112,2.118]
    room = [(-1.519,.247),(.425,.247),(.537,.958),(-1.569,.981)]
    cuts = [prism(room,"x",-.698,.698,CABIN),
            prism(radiator(),"y",2.032,2.26,TRIM),
            prism(rounded([(-.332,.283),(.332,.283),(.332,.445),(-.332,.445)],.034),"y",2.046,2.23,TRIM),
            prism(rounded([(-.38,.586),(.38,.586),(.418,.789),(-.418,.789)],.022),"y",-2.346,-2.303,PAINT)]
    for s in SIDES:
        eye = [(s*.689+.114*math.cos(a),.646+.108*math.sin(a))
               for a in np.linspace(0,math.tau,36,False)]
        lower = [(s*x,z) for x,z in ((.398,.31),(.579,.31),(.579,.433),(.398,.433))]
        cuts.extend([prism(eye,"y",2.006,2.259,TRIM),prism(rounded(lower,.018),"y",2.058,2.223,TRIM),
                     prism(rounded(VENT,.017),"x",s*.824,s*1.1,TRIM)])
    hull,skin = shell(section,stations,AXLE,.393,.366,cuts,parts)
    parts.append(hull)
    # Rim of the wing vent and a satin strake that continues beyond both ends.
    vent = rounded(VENT,.017,4)
    one = [ribbon(skin,SIDE_R,vent,.008,CHROME,.002,True),
           ribbon(skin,SIDE_R,[(.407,.655),(.922,.676)],.017,CHROME,.003,crown=.004)]
    for y in np.linspace(.536,.811,12):
        at = SIDE_R.shoot(skin,(y,.654))[0]
        one.append(box((at.x-.037,y,.671),(.021,.004,.064),CABIN))
    # Shut lines and a countersunk handle with separate lock.
    for seam in [[(.425,.884),(.39,.757),(.369,.512),(.365,.282)],
                 [(-.871,.892),(-.878,.757),(-.839,.56),(-.777,.286)]]:
        one.append(ribbon(skin,SIDE_R,smooth_line(seam,6),.005,TRIM,.002))
    one += [ribbon(skin,SIDE_R,[(-.95,.284),(.948,.284)],.036,CHROME,.004,crown=.01),
            ribbon(skin,SIDE_R,[(-.923,.232),(.916,.232)],.061,TRIM,.004),
            ribbon(skin,FROM_TOP,[(.634,.659),(.637,1.837),(.629,1.905),(.61,1.917),(0,1.921)],
                   .005,TRIM,.002,step=.015),
            ribbon(skin,FROM_TOP,[(.616,-1.981),(.612,-2.303)],.006,TRIM,.002)]
    line = rounded([(-.785,.752),(-.64,.752),(-.647,.796),(-.795,.796)],.017)
    handle = SIDE_R.shoot(skin,(-.713,.776))[0]
    one += [patch("cup",skin,SIDE_R,line,TRIM,.002,.023),
            box(handle+Vector((.012,0,.012)),(.035,.173,.018),CHROME,.008,3)]
    for y,z,r,m in [(-.769,.712,.014,CHROME),(1.91,.713,.015,AMBER)]:
        at,n,_ = SIDE_R.shoot(skin,(y,z))
        one.extend([turned([(-.005,r+.003),(.006,r+.003),(.006,0)],14,TRIM,at,n),
                    turned([(.005,r),(.01,r),(.012,0)],14,m,at,n)])
    parts.extend(one+mirrored(one))
    # The filler is flush with the shoulder behind the rear quarter light.
    at,n,_ = FROM_TOP.shoot(skin,(.739,-1.876))
    parts.extend([turned([(-.009,.061),(.004,.061),(.004,0)],24,TRIM,at,n),
                  turned([(.003,.055),(.008,.053),(.013,.041),(.014,0)],24,CHROME,at,n)])
    for a,b in [(-1.891,-1.536),(.49,.549)]:
        parts.append(patch("shelf",skin,FROM_TOP,[(-.674,a),(.674,a),(.674,b),(-.674,b)],CABIN,.005,.062))


EAVE = Curve((-2.035,.856),(-1.692,.998),(-1.365,1.152),(-1.071,1.255),
             (-.905,1.282),(-.563,1.288),(-.253,1.283),(-.117,1.259),
             (-.019,1.198),(.487,.864))
WINDOWS = [[(.374,.9,.026),(-.089,1.203,.053),(-.185,1.239,.068),
            (-.839,1.239,.016),(-.846,.904,.019)],
           [(-.895,.906,.021),(-.89,1.235,.018),(-1.047,1.207,.035),
            (-1.29,1.115,.067),(-1.312,1.003,.061),(-1.267,.941,.055),(-1.17,.92,.035)]]


def side(y,z):
    dz = z-.882
    return Vector((.754-.266*dz-.189*dz*dz-.026*smooth(-.89,-1.99,y),y,z))


def crown(u):
    return .039*(1-.59*u*u-.41*u**6)


def roof(y,u):
    z = EAVE(y)
    return Vector((u*side(y,z).x,y,z+crown(u)))


def forward(u,t):
    p = roof(.487-.604*t,u)
    p.y += .101*(1-u*u)*(1-t)
    p.z -= .037*(1-u*u)*(1-t)
    return p


def backlight(u,t):
    p = roof(-2.035+.964*t,u)
    p.y -= .035*(1-u*u)*(1-t)
    p.z -= .04*(1-u*u)*(1-t)
    return p


def cabin(parts,panes,level=None):
    detail = level is None
    one = []
    glass = []
    if detail:
        # Form a single curved pressing containing both side windows.
        outline = [(y,EAVE(y)) for y in np.linspace(-2.035,.487,45)]+[(.487,.843),(-2.035,.843)]
        panel = prism(outline,"x",-.027,0,PAINT)
        cut(panel,[prism(rounded(line,.028,5),"x",-.065,.08,TRIM) for line in WINDOWS])
        bm = bmesh.new()
        bm.from_mesh(panel.data)
        bmesh.ops.triangulate(bm,faces=bm.faces)
        bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.112],cuts=2)
        for v in bm.verts:
            v.co.x += side(v.co.y,v.co.z).x
        bm.to_mesh(panel.data)
        bm.free()
        one.append(panel)
        for line in WINDOWS:
            side_window(one,glass,line,side,True)
        edge = [side(y,EAVE(y)-.009) for y in np.linspace(-1.422,.473,31)]
        one += [tube(edge,.008,CHROME,6),tube([side(y,.893) for y in np.linspace(-1.206,.453,23)],.006,CHROME,6),
                tube([side(-.872,z)+Vector((.006,0,0)) for z in np.linspace(.901,1.249,8)],.011,CHROME,8),
                tube([side(.162,.896),side(.12,1.069)],.008,CHROME,6)]
        one += [box((.767,.217,.892),(.139,.15,.035),TRIM,.016,3),
                tube([(.811,.224,.888),(.859,.217,.953),(.893,.22,.977)],.014,CHROME,8),
                box((.924,.217,1.004),(.179,.081,.114),PAINT,.036,4,rot=(0,.051,-.23)),
                box((.919,.183,1.002),(.174,.032,.109),TRIM,.015,3,rot=(0,.051,-.23)),
                box((.913,.166,1.002),(.151,.013,.087),REFLECTOR,.006,2,rot=(0,.051,-.23))]
        parts += [tube([(0,-.106,1.279),(0,-.128,1.185)],.008,TRIM),
                  box((0,-.142,1.187),(.205,.038,.071),TRIM,.016,3),
                  box((0,-.163,1.187),(.183,.009,.054),RIM,.004)]
        panes.extend(glass+mirrored(glass))
    else:
        # Keep the original panes. Connect their edges to the roof, with
        # slight overlap round their seals instead of a second layer of glass.
        upper = [(-1.264,1.085),(-1.051,1.192),(-.872,1.223),
                 (-.186,1.226),(-.09,1.19),(.316,.914),(.376,.886)]
        lower = [(-1.264,.97),(-1.17,.933),(-.865,.917),(.377,.912)]
        one.extend([sheet([[side(y,z) for y,z in row] for row in [
                    [(-2.035,.853),(-1.722,.856),(-1.32,.865),(-1.171,.856)],
                    [(-1.699,1.005),(-1.467,1.12),(-1.263,1.104),(-1.164,.932)]]],PAINT,(-1,0,0)),
                    sheet([[side(y,z) for y,z in upper],
                           [side(y,EAVE(y)) for y in (-1.487,-1.071,-.872,-.186,-.117,.375,.487)]],PAINT,(-1,0,0)),
                    sheet([[side(y,.856) for y,z in lower],[side(y,z) for y,z in lower]],PAINT,(-1,0,0)),
                    sheet([[side(y,z) for y in (-.899,-.835)] for z in (.9,1.24)],CHROME,(-1,0,0))])
        if level == "far":
            one += [box((.914,.215,1),(.172,.084,.106),PAINT),
                    tube([(.744,.24,.867),(.901,.209,.976)],.022,CHROME,4)]
    parts.extend(one+mirrored(one))
    cap = sheet([[roof(y,u) for u in np.linspace(-1,1,19 if detail else 7)]
                 for y in np.linspace(-1.071,-.117,17 if detail else 5)],PAINT,(0,0,-1))
    parts.append(cap)
    if detail:
        thicken(cap,.019)
    windscreen(parts,panes,forward,PAINT,1,detail,True)
    windscreen(parts,panes,backlight,PAINT,-1,detail)


def bumper(sign,detail):
    y,z = (2.209,.495) if sign>0 else (-2.425,.481)
    half = [(.916,y-sign*.447),(.93,y-sign*.246),(.927,y-sign*.143),
            (.903,y-sign*.078),(.839,y-sign*.049),(.66,y-sign*.034),(0,y)]
    path = [Vector(p) for p in mirror_x(half)]
    if detail:
        path = smooth_line(path,4)
        section = [(z+h,d) for h,d in [(.031,.102),(.035,.046),(.029,.012),(.021,.001),
                                         (.007,0),(-.016,.005),(-.029,.026),(-.029,.094)]]
    else:
        section = [(z+.027,.09),(z+.026,0),(z-.031,0)]
    return rail(path,section,CHROME,1.35*sign)


def headlight(x,y,r):
    at = (x,y,.646)
    aim = (0,1,0)
    # Turned reflector with a polished stepped rim, and ribs in the outer lens.
    parts = [turned([(-.099,r),(-.018,r+.005),(-.007,r+.006),(.002,r+.004),
                     (.008,r),(.009,r-.008),(.003,r-.012)],32,CHROME,at,aim),
             turned([(-.007,r-.008),(.007,r-.011),(.015,r*.775),(.022,r*.53),
                     (.024,r*.31),(.026,0)],32,LAMP,at,aim)]
    for u in np.linspace(-.75,.75,11):
        path = []
        for v in np.linspace(-1,1,6):
            h = v*math.sqrt(.715-u*u)
            path.append((x+r*u,y+.0275-.0225*(h*h+u*u),.646+r*h))
        parts.append(tube(path,.0013,REFLECTOR,4))
    return parts


def face(parts):
    # The central blanking panel sits behind the two supplementary driving lamps.
    rim = radiator()
    parts.extend([prism(rim,"y",2.029,2.044,PAINT),
                  tube([(x,2.12,z) for x,z in resample(rim,.055)],.009,CHROME,7,True),
                  bumper(1,True)])
    one = headlight(.689,2.078,.098)+headlight(.337,2.137,.099)
    for z in np.linspace(.322,.417,6):
        one.append(box((.487,2.073,z),(.164,.019,.004),CABIN))
    one.extend([box((.707,2.124,.406),(.176,.043,.076),CHROME,.015,3),
                box((.672,2.148,.406),(.091,.018,.056),AMBER,.008,2),
                box((.749,2.147,.406),(.052,.018,.056),REFLECTOR,.008,2),
                box((.597,2.179,.483),(.043,.106,.166),TRIM,.019,3)])
    parts.extend(one+mirrored(one))
    # The chin runs right out to the corners and carries a stainless edge.
    path = smooth_line(mirror_x([(.879,1.738),(.889,1.9),(.898,2.023),(.874,2.105),
                                 (.765,2.139),(0,2.153)]),4)
    parts += [rail(path,[(.228,.106),(.217,.012),(.205,0),(.191,.004),(.187,.135)],PAINT,1.21),
              rail(path,[(.207,.007),(.205,-.004),(.199,-.005),(.197,.006)],CHROME,1.21)]
    plate(parts,2.101,.36,"4361 PA 92")


def tail(parts):
    parts.append(bumper(-1,True))
    # Raised lip across the boot, rolled towards the recessed lock panel.
    lip = sheet([[(u*w,y+.016*u*u,z-.017*u*u-.031*u**12) for u in np.linspace(-1,1,25)]
                 for y,z,w in [(-2.247,.887,.795),(-2.311,.917,.817),(-2.338,.919,.827),
                               (-2.349,.907,.831),(-2.341,.877,.834),(-2.328,.864,.834)]],
                PAINT,(0,1,-1))
    thicken(lip,.011)
    parts.extend([lip,turned([(-.013,.018),(.012,.017),(.016,0)],16,CHROME,(0,-2.307,.687),(0,-1,0)),
                  box((0,-2.342,.414),(.548,.116,.18),TRIM,.026,3)])
    one = [box((.622,-2.345,.68),(.359,.043,.142),CHROME,.018,3),
           box((.622,-2.363,.68),(.348,.023,.13),TRIM,.011,2)]
    for x,w,m in ((.495,.078,REFLECTOR),(.583,.089,AMBER),(.713,.155,TAIL)):
        one.append(box((x,-2.375,.68),(w,.024,.113),m,.011,3))
        for u in np.linspace(x-.4*w,x+.4*w,7):
            one.append(box((u,-2.388,.68),(.004,.003,.091),m))
    one += [box((.622,-2.393,.478),(.046,.095,.148),TRIM,.016,3)]
    one += exhaust(.561,-2.406,.306)
    parts.extend(one+mirrored(one))
    plate(parts,-2.407,.368,"4361 PA 92")


def traffic(level):
    # The broad shut-off panel, four optics, and both chrome blades survive
    # down to the last level without relying on the fate of loose trim pieces.
    stations = [-2.332,-2.205,-1.57,-1.125,-.265,.55,.887,1.443,1.77,1.82,2.058,2.118]
    hull,_ = shell(lambda y: section(y,level),stations,AXLE,.393,.366,[])
    parts = [hull,bumper(1,False),bumper(-1,False)]
    cabin(parts,None,level)
    parts += [sheet([[(x,2.125,z) for x in (-w,w)] for z,w in
                     [(.55,.53),(.698,.535),(.745,.395)]],PAINT,(0,-1,0))]
    if level=="far":
        parts.append(tube([(x,2.13,z) for x,z in mirror_x(GRILLE)],.013,CHROME,4,True))
    for y,z in [(2.133,.353),(-2.407,.367)]:
        parts.append(sheet([[(x,y,h) for x in (-.248,.248)] for h in (z-.061,z+.061)],TRIM,(0,-y,0)))
    one = []
    for x in (.337,.689):
        one.append(turned([(0,.097),(.016,0)],12,LAMP,(x,2.136,.646),(0,1,0)))
    one.append(sheet([[(x,-2.351,z) for x in (.451,.796)] for z in (.61,.741)],TAIL,(0,1,0)))
    if level=="far":
        one += [sheet([[(x,-2.356,z) for x in (.456,.581)] for z in (.61,.741)],AMBER,(0,1,0)),
                sheet([[(x,2.127,z) for x in (.639,.778)] for z in (.367,.453)],AMBER,(0,-1,0)),
                sheet([[(.89,y,z) for y,z in row] for row in [VENT[:2],VENT[3:1:-1]]],TRIM,(-1,0,0)),
                box((.832,0,.27),(.02,1.832,.036),CHROME)]
    parts.extend(one+mirrored(one))
    return parts


def build():
    parts,panes = [],[]
    body(parts)
    cabin(parts,panes)
    face(parts)
    tail(parts)
    cockpit(parts,.374,-.196,.438,False)
    parts += [box((0,-1.122,.451),(1.29,.462,.137),SEAT,.062,3),
              box((0,-1.388,.667),(1.318,.177,.419),SEAT,.069,3,rot=(.325,0,0))]
    return assemble(parts,panes,alloy(RADIUS,TIRE_W,LIP,False))


if __name__ == "__main__":
    run(Spec("v8gt",AXLE,RADIUS,TIRE_W,TRACK,LIP,lambda p: True,lift=.016,far_only=traffic),build)
