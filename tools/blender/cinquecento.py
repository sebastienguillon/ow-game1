"""Little rear-engined two-door with the 1970 Lusso's bumper hoops and folding top.
Run with Blender as in carkit.py. Dimensions from the 500 L handbook, p. 55.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcars import *

AXLE, TRACK, RADIUS = .92, .564, .253
HEIGHT = Curve((-1.492,.468),(-1.48,.546),(-1.427,.651),(-1.36,.71),(-1.295,.755),
               (-1.158,.87),(-1.04,.884),(-.742,.89),(.431,.885),(.593,.865),
               (.805,.843),(1.047,.809),(1.242,.768),(1.305,.744),(1.341,.712),(1.35,.681))
WIDTH = Curve((-1.492,.492),(-1.476,.534),(-1.387,.589),(-1.275,.613),(-.992,.637),
              (-.432,.646),(.162,.651),(.822,.642),(1.164,.632),(1.287,.598),
              (1.33,.566),(1.35,.507))


def section(y):
    w,h = WIDTH(y),HEIGHT(y)
    bottom = .163+.098*smooth(.643,1.35,y)+.061*smooth(-.648,-1.492,y)
    # The sides swell out below the shoulder, then fall away gently to the sill.
    # The upper wings are almost level beneath the domed luggage lid.
    lip = .024*smooth(.535,.816,y)+.046*smooth(-1.006,-1.294,y)
    height = h-bottom
    half = [(0,bottom),(w-.124,bottom),(w-.086,bottom+.008),(w-.064,bottom+.023),
            (w-.046,bottom+.051)]
    for t,dx in [(.258,.027),(.37,.011),(.502,.003),(.587,0),(.654,.002),(.691,.005),
                 (.713,.008),(.731,.014),(.742,.02),(.78,.026),(.823,.032),(.867,.045)]:
        half.append((w-dx,bottom+height*t-.64*lip*t))
    for t,d in [(.084,.067),(.064,.091),(.052,.129),(.042,.166),(.028,.231),
                (.018,.292),(.009,.354),(.004,.419),(.001,.47),(0,w)]:
        u = 1-d/w
        half.append((w-d,h-t*height-lip*smooth(0,.82,u)))
    return half


def form(x,y,z):
    t = smooth(.832,1.35,y)
    q = smooth(-1.061,-1.492,y)
    return x,y-(.137*x*x+.069*smooth(.409,.216,z))*t+(.114*x*x+.04*smooth(.325,.205,z))*q,z


def shell(parts):
    stations = [-1.492,-1.49,-1.485,-1.476,-1.455,-1.427,-1.393,-1.356,-1.305,-1.261,-1.207,
                *np.linspace(-1.155,1.16,44),1.198,1.239,1.27,1.296,1.315,1.33,1.34,1.347,1.35]
    wells = []
    for axle,rise in ((AXLE,.317),(-AXLE,.295)):
        path = [(axle+.282,.204)]
        path.extend((axle+.282*math.cos(a),.258+rise*math.sin(a))
                    for a in np.linspace(0,math.pi,35))
        path.append((axle-.282,.204))
        wells.append((path,.399))
    floor = [(-.982,.725),(-.643,.258),(.456,.258),(.573,1.02),(-.982,1.02)]
    skin = pressing(stations,section,form,wells,floor,.536,parts)
    trim = []
    for path,tub in wells:
        trim.append(flare(skin,path,[(-.004,-.016),(-.003,.014),(.005,.022),(.018,.026),
                                     (.031,.025),(.049,.019),(.074,.006),(.095,-.002)]))
    # One uninterrupted door line down to its low round corners.
    door = [(.548,.827),(.569,.763),(.566,.621),(.55,.365),(.539,.291),(.511,.264),
            (.441,.257),(.046,.257),(-.193,.257),(-.26,.257),(-.325,.281),(-.344,.351),(-.35,.713),(-.361,.838)]
    trim.append(ribbon(skin,SIDE_R,smooth_line(door,5),.0045,TRIM,.0022,step=.017))
    trim.append(ribbon(skin,SIDE_R,[(-.556,.208),(.564,.208)],.019,CHROME,.005,crown=.006))
    point,n,_ = SIDE_R.shoot(skin,(-.252,.771))
    trim += [turned([(-.006,.019),(.009,.02),(.02,.012),(.021,0)],16,CHROME,point,n),
             tube([point+Vector(p) for p in [(0,.106,.011),(.035,.081,.017),(.036,-.02,.015),
                                              (.026,-.036,.01)]],.011,CHROME),
             turned([(-.008,.021),(.005,.021),(.012,.017),(.013,0)],18,CHROME,
                    *SIDE_R.shoot(skin,(1.132,.64))[:2]),
             turned([(.011,.018),(.021,.017),(.027,.009),(.028,0)],18,AMBER,
                    *SIDE_R.shoot(skin,(1.132,.64))[:2])]
    # Luggage lid seams around both sides and down across the brow.
    seam = [(.458,.625),(.472,.679),(.468,.824),(.459,1.083),(.444,1.223),
            (.416,1.275),(.372,1.299),(.21,1.332),(0,1.342)]
    trim.append(ribbon(skin,FROM_TOP,smooth_line(seam,4),.005,TRIM,.002))
    parts.extend(trim+mirrored(trim))
    return skin


EAVE = Curve((-1.144,.841),(-1.098,.944),(-1.045,1.04),(-.924,1.157),(-.807,1.219),
             (-.675,1.253),(-.506,1.27),(-.27,1.279),(.023,1.272),(.167,1.255),
             (.259,1.232),(.309,1.198),(.422,1.048),(.572,.84))
EDGE = [-1.144,-1.098,-1.045,-.924,-.807,-.675,-.506,-.27,.023,.167,.259,.309,.422,.572]
WINDOWS = [
    [(.473,.905,.051),(.268,1.183,.071),(.174,1.215,.072),(-.282,1.239,.082),(-.319,.906,.038)],
    [(-.385,.907,.052),(-.347,1.237,.073),(-.626,1.217,.118),(-.79,1.163,.086),
     (-.944,1.02,.104),(-1.001,.911,.083)]]
SCREENS = [(1,.572,.259,.482,.084,.043,.436,.552,.083),
           (-1,-1.144,-.675,.67,.031,.208,.574,.46,.088)]


def side(y,z):
    h = z-.873
    return Vector((.582-.178*h-.203*h*h-.048*smooth(-.624,-1.194,y)-.021*smooth(.223,.58,y),y,z))


def crown(u):
    return .039*(1-.452*u*u-.548*u**6)


def vents(parts,s,screen):
    if s>0:
        return
    # The scoop directly under the rear light feeds a row of vertical slots.
    for x in np.linspace(-.473,.473,37):
        parts.append(sheet([[screen(x+u,v)+Vector((0,-.003,.004)) for u in (-width,width)]
                            for v,width in [(.044,.002),(.05,.006),(.123,.006),(.129,.002)]],
                           CABIN,(0,1,-1)))
    for v in (.018,.153):
        parts.append(tube([screen(x,v) for x in np.linspace(-.526,.526,28)],.003,TRIM,5))


def cabin(parts,panes=None):
    greenhouse(parts,panes,EDGE,[-.675,-.506,-.27,.023,.167,.259],WINDOWS,SCREENS,
               side,EAVE,crown,True,vents)
    # Closed fabric sunroof raised on two transverse bows, with rolled edges.
    def canvas(u,y):
        r = (y+.568)/.768
        z = EAVE(y)
        p = u*.349/side(y,z).x
        return Vector((.349*u,y,z+crown(p)+.009+.003*math.sin(2*math.pi*r)**2))
    us = np.linspace(-1,1,5 if panes is None else 15)
    ys = np.linspace(-.568,.2,4 if panes is None else 17)
    cloth = sheet([[canvas(u,y) for u in us] for y in ys],TRIM,(0,0,-1))
    parts.append(cloth)
    if panes is None:
        return
    thicken(cloth,.009)
    for y in (-.568,.2):
        parts.append(tube([canvas(u,y) for u in us],.007,CABIN))
    for s in SIDES:
        parts.append(tube([canvas(s,y) for y in ys],.005,CABIN))
    divider = [side(.183+.039*t,.907+.298*t) for t in np.linspace(0,1,8)]
    trim = [tube(divider,.012,TRIM),tube([pt+Vector((.01,0,0)) for pt in divider],.006,CHROME)]
    parts.extend(trim+mirrored(trim))
    # The driver's round mirror sits on a small foot below the quarter-light.
    parts += [tube([(-.594,.36,.83),(-.655,.36,.871),(-.68,.342,.937)],.009,CHROME),
              turned([(-.033,.009),(-.02,.046),(-.007,.06),(.003,.06),(.004,.055),(.002,0)],
                     24,CHROME,(-.683,.338,.944),(.272,-1,.056)),
              turned([(.005,.054),(.006,0)],24,REFLECTOR,(-.683,.338,.944),(.272,-1,.056))]


def face(parts,skin):
    trim = []
    # Convex headlamps in deep chrome cups, with independent sidelights.
    for z,x,r,colour in [(.568,.47,.091,LAMP),(.423,.49,.044,ENAMEL)]:
        p = FROM_FRONT.shoot(skin,(x,z))[0]-Vector((0,.012,0))
        axis = (.096,1,.057)
        trim += [turned([(-.036,r),(.009,r),(.016,r*.94),(.016,0)],28,TRIM,p,axis),
                 turned([(.002,r),(.021,r),(.029,.94*r),(.029,.865*r),(.021,.84*r)],28,CHROME,p,axis),
                 turned([(.021,.86*r),(.032,.772*r),(.041,.482*r),(.043,0)],32,colour,p,axis)]
    # A thin horizontal spear instead of a badge across the smooth nose.
    trim.append(ribbon(skin,FROM_FRONT,[(0,.554),(.169,.555),(.27,.562)],.012,CHROME,.008,crown=.006))
    # Separate amber and red lenses sit in a pinched chrome surround.
    outline = rounded([(.474,.366),(.56,.366),(.542,.57),(.444,.57)],.019,4)
    trim += [patch("tail",skin,FROM_BACK,outline,TRIM,.007,.018),
             ribbon(skin,FROM_BACK,outline,.012,CHROME,.012,True,.016,.005)]
    for v0,v1,mat_id in [(.375,.429,TAIL),(.437,.497,TAIL),(.504,.562,AMBER)]:
        line = [(x-.119*(z-.366),z) for x,z in [(.48,v0),(.551,v0),(.551,v1),(.48,v1)]]
        trim.append(patch("lens",skin,FROM_BACK,rounded(line,.009,3),mat_id,.018,.016))
    seam = [(0,.36),(.332,.361),(.441,.375),(.423,.563),(.418,.679),(.44,.843)]
    trim.append(ribbon(skin,FROM_BACK,smooth_line(seam,6),.005,TRIM,.002,step=.012))
    # Two opposed banks of louvres on the opening engine cover.
    for z in np.linspace(.728,.822,9):
        trim.append(ribbon(skin,FROM_BACK,[(.119,z),(.36,z-.005)],.0095,TRIM,.0025,step=.018))
    parts.extend(trim+mirrored(trim))
    lock,n,_ = FROM_BACK.shoot(skin,(0,.807))
    parts += [turned([(-.009,.02),(.011,.017),(.012,0)],18,CHROME,lock,n),
              tube([lock,lock+n*.024+Vector((0,0,-.041))],.009,CHROME),
              box((0,-1.488,.557),(.204,.067,.048),CHROME,.023,4,taper=(.81,.92))]
    for z in (.376,.528):
        parts.append(box((0,-1.49,z),(.241,.031,.007),CHROME,.003))
    parts += [box((0,-1.496,.451),(.246,.009,.155),TRIM,.004),
              lettering("3481",(0,-1.502,.484),True,PLATE,.087),
              lettering("JF 75",(0,-1.502,.417),True,PLATE,.081)]


def bumpers(parts):
    for s,y,z in [(1,1.415,.337),(-1,-1.555,.31)]:
        half = [(0,y),(.317,y-s*.017),(.542,y-s*.039),(.614,y-s*.069),(.642,y-s*.111),
                (.637,y-s*.201)]
        path = smooth_line(mirror_x(half[::-1]),4)
        profile = [(z+dz,d) for dz,d in [(.033,.035),(.028,.008),(.018,.001),(-.01,0),
                                          (-.029,.007),(-.034,.029)]]
        parts.append(rail(path,profile,CHROME,s*1.1))
        for side_sign in SIDES:
            parts.append(box((side_sign*.369,y-s*.056,z),(.028,.106,.043),TRIM,.006))
    hoop = [(0,1.441,.441),(.239,1.432,.441),(.296,1.422,.425),(.324,1.425,.353),
            (.35,1.417,.289),(.489,1.385,.282),(.614,1.345,.288),(.663,1.285,.333)]
    parts.append(tube(smooth_line(mirror_x(hoop[::-1]),4),.013,CHROME,10))
    rear = [(.331,-1.48,.316),(.332,-1.557,.271),(.362,-1.553,.342),(.44,-1.536,.351),
            (.57,-1.516,.352),(.61,-1.494,.407),(.636,-1.421,.424),(.639,-1.317,.412),
            (.642,-1.286,.321),(.589,-1.298,.313)]
    guard = [tube(smooth_line(rear,4),.013,CHROME,10)]
    parts.extend(guard+mirrored(guard))
    parts.extend(number_plate(Vector((0,1.427,.297)),False,TRIM,PLATE,(.413,.094),label="3481 JF 75"))
    parts += [tube([(-.233,-1.235,.231),(-.334,-1.405,.207),(-.331,-1.515,.187)],.018,RIM,12),
              turned([(0,.016),(.002,0)],12,TRIM,(-.331,-1.515,.187),(0,-1,-.16))]


def interior(parts):
    seating(parts,.263,-.04,.415,-.614,True)
    parts += [box((0,.48,.72),(1.113,.196,.188),CABIN,.047,3),
              box((0,.401,.765),(1.052,.065,.088),VINYL,.026,3),
              box((-.262,.361,.795),(.324,.116,.107),TRIM,.027,3),
              box((-.262,.301,.795),(.285,.008,.072),ENAMEL,.003),
              box((-.262,.296,.796),(.24,.006,.02),TRIM,.002),
              box((0,.241,1.153),(.171,.025,.065),ENAMEL,.012,3),
              box((0,.229,1.154),(.155,.006,.047),RIM,.002),
              tube([(0,.248,1.238),(0,.243,1.155)],.007,CHROME)]
    for x in (.035,.108,.184,.259):
        parts.append(turned([(-.01,.012),(.011,.011),(.012,0)],12,TRIM,(x,.368,.758),(0,-1,0)))


def traffic(level):
    # Only the main pressing and glass go through automatic reduction. Re-form
    # the pillars, sunroof and brightwork from their original stations.
    parts = []
    cabin(parts)
    for s,y,z in [(1,1.413,.337),(-1,-1.553,.31)]:
        half = [(0,y),(.411,y-s*.019),(.608,y-s*.043),(.646,y-s*.114),(.64,y-s*.194)]
        path = [Vector(p) for p in mirror_x(half[::-1])]
        parts.append(rail(path,[(z+.034,.046),(z+.034,0),(z-.034,0),(z-.034,.046)],CHROME,s*1.1))
    parts += [box((0,1.423,.299),(.417,.012,.101),TRIM),
              box((0,-1.507,.451),(.25,.012,.16),TRIM)]
    for s in SIDES:
        parts.append(turned([(0,.093),(.031,.091),(.048,0)],12,LAMP,(s*.47,1.317,.567),(s*.14,1,.06)))
        parts.append(turned([(0,.043),(.016,0)],8,ENAMEL,(s*.49,1.345,.421),(s*.14,1,.06)))
        parts.append(sheet([[(s*x,y,z) for x in (a,b)] for z,y,a,b in
                            [(.364,-1.492,.476,.569),(.492,-1.478,.454,.552)]],
                           TAIL,(0,1,0)))
        parts.append(sheet([[(s*x,y,z) for x in (a,b)] for z,y,a,b in
                            [(.492,-1.478,.454,.552),(.566,-1.454,.447,.538)]],AMBER,(0,1,0)))
        parts.append(sheet([[(s*x,y,z) for x in (.116,.36)] for z,y in
                            [(.726,-1.361),(.823,-1.24)]],CABIN,(0,1,-1)))
        if level=="far":
            parts.append(tube([side(.183,.905),side(.222,1.207)],.009,CHROME,4))
    if level=="far":
        parts.append(tube([(-.33,1.421,.31),(-.29,1.432,.437),(.29,1.432,.437),(.33,1.421,.31)],
                          .014,CHROME,4))
    return parts


def build():
    parts,panes = [],[]
    skin = shell(parts)
    cabin(parts,panes)
    face(parts,skin)
    bumpers(parts)
    interior(parts)
    for o in parts+panes:
        finish(o,38)
    return join("body",parts),join("glass",panes),steel_wheel(RADIUS,.125,.162,True)


if __name__ == "__main__":
    run(Spec("cinquecento",AXLE,RADIUS,.125,TRACK,.162,lambda p:p.z>.164,
             lift=.018,far_only=traffic,disc=ENAMEL),build)
