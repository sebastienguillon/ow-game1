"""First-series five-door with louvred sail panels. Run as in carkit.py."""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from saloon import *
from classic_wheels import spin, vents

AXLE, TRACK, RADIUS = 1.3275,.691,.293
SEAT_AT = (.346,-.081,.438)
FRONT, BACK = 2.084,-1.993
SIDES = (-1,1)
PLATE_TEXT = "8162 PE 92"
WIDTH = Curve((BACK,.785),(-1.981,.798),(-1.944,.811),(-1.739,.819),
              (-1.327,.826),(-.363,.828),(.828,.829),(1.392,.827),
              (1.916,.819),(2.037,.812),(FRONT,.795))
TOP = Curve((BACK,.825),(-1.98,.858),(-1.944,.89),(-1.836,.918),
            (-1.259,.906),(-.395,.885),(.847,.858),(1.319,.811),
            (1.787,.755),(2.011,.712),(FRONT,.684))


def nose(x,z):
    return FRONT-.054*x*x-.285*(z-.543)-.235*smooth(.527,.228,z)


def hatch(x,z):
    return BACK+.029*x*x+.237*(z-.659)+.104*smooth(.526,.272,z)


def project(x,y,z):
    return (x,y+(nose(x,z)-FRONT)*smooth(1.628,FRONT,y)
              +(hatch(x,z)-BACK)*smooth(-1.624,BACK,y),z)


def section(y):
    x,h = WIDTH(y),TOP(y)
    bottom = .182+.092*smooth(-1.515,BACK,y)+.059*smooth(1.593,FRONT,y)
    crease = .578-.011*y
    skirt = smooth(-.825,-1.048,y)*smooth(-1.943,-1.687,y)
    # Flat flanks break in at the rubbing strip, then fold a second
    # time across the shoulders. The rear wing widens over the tyre.
    return [(0,bottom),(x-.115,bottom),(x-.071,bottom+.011),(x-.056,bottom+.035),
            (x-.052,bottom+.067),(x-.048+.029*skirt,.369),(x-.032+.02*skirt,.433),
            (x-.011+.006*skirt,crease-.054),(x-.002,crease-.005),(x,crease),
            (x-.001,crease+.009),(x-.004,crease+.035),(x-.012,h-.071),
            (x-.014,h-.054),(x-.017,h-.05),(x-.044,h-.026),
            (x-.072,h-.005),(x-.079,h-.002),(x-.097,h),(x-.106,h-.001),
            (x-.126,h-.001),(x-.16,h+.002),(.519,h+.006),(.379,h+.01),
            (.217,h+.013),(0,h+.014)]


def shell(parts):
    hull = pressing([BACK,-1.989,-1.979,-1.958,-1.922,-1.883,
                     *np.linspace(-1.825,1.857,55),1.914,1.972,2.012,2.047,2.067,FRONT],section,project)
    skin = Skin(hull)
    # Squared, leaning front arch. The rear opening has a shallower
    # leading cut and a long flat ledge which runs into the bumper.
    arch = [(1.736,.275),(1.717,.391)]
    arch += bend((1.717,.391),(1.559,.655),(1.376,.665),.103,7)
    arch += [(1.374,.665),(1.253,.664)]
    arch += bend((1.253,.664),(1.074,.656),(.931,.373),.118,7)
    arch += [(.948,.384),(.933,.247)]
    skirt = [(-.933,.226)]
    skirt += bend((-.933,.226),(-1.071,.433),(-1.267,.441),.118,9)
    skirt += [(-1.374,.442),(-1.723,.446)]
    well = [(-1.675,.134),(-1.673,.57),(-1.611,.659),(-1.041,.659),(-.978,.568),(-.977,.134)]
    cuts = [prism([(-1.146,1.041),(-1.146,.799),(-.91,.307),(.558,.307),
                   (.805,.863),(.806,1.041)],"x",-.677,.677,CABIN)]
    for s in SIDES:
        cuts += [prism([(1.734,.105)]+arch+[(.924,.105)],"x",s*.43,s*1.1,TRIM),
                 prism(skirt+[(-1.727,.1),(-.927,.1)],"x",s*.51,s*1.1,TRIM),
                 prism(well,"x",s*.46,s*.789,TRIM)]
    cut_body(hull,cuts)
    parts.append(hull)
    detail = [rolled_edge(skin,arch,.018,.042),rolled_edge(skin,skirt,.014,.032)]
    for line in [[(.879,.854),(.915,.76),(.934,.586),(.912,.391),(.887,.271)],
                 [(-.171,.868),(-.156,.747),(-.142,.58),(-.137,.417),(-.145,.27)],
                 [(-1.213,.901),(-1.198,.797),(-1.178,.639),(-1.149,.566),
                  (-1.016,.428),(-.919,.322),(-.896,.262)]]:
        detail.append(ribbon(skin,SIDE_R,smooth_line(line,5),.005,TRIM,.002))
    for a,b in [(-1.932,1.024),(1.634,1.892)]:
        detail.append(ribbon(skin,SIDE_R,[(a,.584-.011*a),(b,.584-.011*b)],.033,TRIM,.006,crown=.006))
    detail.append(ribbon(skin,SIDE_R,[(-.912,.218),(.917,.218)],.085,TRIM,.005,crown=.004))
    for y in (.013,-1.014):
        z = .767-.02*y
        outline = rounded([(y-.076,z-.049),(y+.076,z-.049),(y+.083,z+.032),
                           (y-.084,z+.032)],.013,3)
        p,n,_ = SIDE_R.shoot(skin,(y,z))
        detail += [patch("cup",skin,SIDE_R,outline,VINYL,.003,.016),
                   box(p+Vector((.008,0,.013)),(.024,.158,.046),TRIM,.008,rot=(0,-.076,0)),
                   box(p+Vector((.016,0,-.011)),(.008,.144,.009),CABIN,.004)]
    p,n,_ = SIDE_R.shoot(skin,(-.094,.685))
    detail += [turned([(-.006,.015),(.003,.015),(.008,.011),(.008,0)],14,CHROME,p,n),
               tube([p+Vector((.009,0,dz)) for dz in (-.006,.006)],.002,TRIM,5),
               ribbon(skin,FROM_TOP,[(.696,2.004),(.712,1.867),(.72,1.377),(.733,.963)],
                      .005,TRIM,.002,step=.018)]
    parts.extend(detail+mirrored(detail))
    filler = rounded([(-1.823,.669),(-1.643,.669),(-1.643,.796),(-1.823,.796)],.014,3)
    parts.append(ribbon(skin,SIDE_R,filler,.005,TRIM,.002,True))
    for y in (.991,1.011,1.031,1.051):
        parts.append(ribbon(skin,FROM_TOP,[(-.633,y),(.633,y)],.008,TRIM,.002))
    return skin


EAVE = Curve((-1.872,.91),(-1.747,.972),(-1.389,1.132),(-1.107,1.259),
             (-1.013,1.293),(-.719,1.314),(-.371,1.327),(.198,1.321),
             (.309,1.292),(.455,1.195),(.912,.845))
WINDOWS = [
    [(.807,.883,.009),(.275,1.258,.054),(.194,1.273,.04),(-.256,1.276,.012),(-.138,.893,.009)],
    [(-.213,.894,.01),(-.327,1.278,.01),(-.794,1.265,.042),(-.886,1.206),(-.879,.907,.009)],
    [(-.916,.907,.01),(-.923,1.18,.009),(-1.175,1.006,.018),(-1.162,.913,.009)]]


def side(y,z):
    dz = z-.879
    return Vector((.756-.324*dz-.081*dz*dz-.053*smooth(-1.123,-1.879,y)-.013*smooth(.362,.91,y),y,z))


CAB = Canopy((-1.872,-1.028,.309,.912),EAVE,side,.038,(.065,.016),WINDOWS)


def cabin(parts,panes,skin):
    CAB.build(parts,panes)
    # Rising waist and blacked-out B pillar. A pair of slender guides
    # splits the rear door into dropping glass and a fixed quarter light.
    detail = [tube([side(y,.877-.017*y)+Vector((.002,0,0)) for y in np.linspace(-1.195,.838,34)],
                   .012,TRIM,6),
              panel([(-.145,.891),(-.261,1.282),(-.326,1.285),(-.211,.892)],
                    lambda y,z:side(y,z)+Vector((.006,0,0)),(-1,0,0),TRIM,.042),
              tube([side(-.898-.026*(z-.91),z)+Vector((.008,0,0)) for z in np.linspace(.907,1.194,6)],.012,TRIM,6)]
    # Short ducts stamped in the broad C pillar below the roof break.
    vent = rounded([(-1.218,.916),(-1.687,.917),(-1.743,.985),(-1.224,1.002)],.012,3)
    detail.append(panel(vent,lambda y,z:side(y,z)+Vector((.005,0,0)),(-1,0,0),TRIM,.038))
    for i in range(3):
        z = .924+.028*i
        rows = [[side(y,z+t)+Vector((depth,0,0)) for y in np.linspace(-1.69-.018*i,-1.217,10)]
                for t,depth in [(-.005,.009),(.002,.021),(.009,.019),(.013,.005)]]
        detail.append(sheet(rows,PAINT,(-1,0,-.2)))
    parts.extend(detail+mirrored(detail))
    # A single trapezoidal mirror over the front quarter.
    parts += [panel([(.581,.875),(.834,.87),(.599,1.022)],
                    lambda y,z:Vector((-.006-side(y,z).x,y,z)),(1,0,0),TRIM,.032),
              tube([(-.727,.712,.925),(-.858,.642,.963)],.022,TRIM),
              box((-.876,.634,.994),(.182,.072,.113),TRIM,.018,3,rot=(0,0,.209)),
              box((-.867,.599,.995),(.158,.008,.094),REFLECTOR,.003,rot=(0,0,.209))]
    # Single central pantograph and rear wiper.
    for s,c,w in [(1,.426,.413),(-1,.361,.382)]:
        path = [CAB.screen(s,c+t,.123+.115*t)+Vector((0,s*.01,.01)) for t in np.linspace(-w,w,15)]
        pivot = CAB.screen(s,-.117,.02)
        parts += [tube(path,.009,TRIM,6),
                  tube([pivot,path[3]+Vector((0,s*.009,.019)),path[7]+Vector((0,s*.012,.008))],.008,TRIM,6),
                  turned([(-.008,.021),(.021,.017),(.021,0)],12,TRIM,pivot,(0,s,1))]
    for a,b in [(-1.835,-1.122),(.715,.909)]:
        parts.append(patch("shelf",skin,FROM_TOP,[(-.646,a),(.646,a),(.646,b),(-.646,b)],CABIN,.005,.073))
    parts += [turned([(-.005,.019),(.017,.014),(.021,0)],12,TRIM,(0,.241,1.351),(0,.1,1)),
              tube([(0,.241,1.365),(0,-.259,1.584)],.0027,RIM,6)]


def fascia(parts):
    def at(x,z,d=.006):
        return x,nose(x,z)+d,z

    # The unvented bonnet folds down between the lamps. All the air
    # comes through the narrow lower slit and the large bumper opening.
    xs = np.linspace(-.349,.349,15)
    lip = sheet([[at(x,z,d) for x in xs] for z,d in [(.542,.001),(.573,.024),(.68,.012),(.699,-.003)]],
                PAINT,(0,-1,0))
    thicken(lip,.013)
    parts += [lip,sheet([[at(x,z) for x in np.linspace(-.779,.779,26)] for z in (.506,.545)],TRIM,(0,-1,0))]
    frame = rounded([(.343,.529),(.714,.528),(.704,.687),(.356,.692)],.009,3)
    detail = [panel(frame,lambda x,z:at(x,z,.009),(0,-1,0),TRIM,.027),
              tube([at(x,z,.018) for x,z in resample(frame,.032)],.006,REFLECTOR,6,True),
              lens(lambda x,z,d:at(x,z,.019+d),[(.352,.536),(.365,.683)],[(.707,.535),(.697,.679)],
                   LAMP,.009,25),
              lens(lambda x,z,d:at(x,z,.017+d),[(.718,.539),(.711,.634)],[(.793,.539),(.787,.634)],
                   AMBER,.006,8),
              sheet([[(x,nose(x,z)+d,z) for x,d in [(a,.018),(.806,.014),(.822,-.005),(.826,-w)]]
                     for z,a,w in [(.539,.793,.129),(.59,.79,.121),(.634,.787,.106)]],AMBER,(-1,-1,0))]
    parts.extend(detail+mirrored(detail))


def tail(parts):
    def at(x,z,d=.009):
        return x,hatch(x,z)-d,z

    # Pressed recess between the six-cell clusters. A folded lip over
    # the number plate follows the slope of the rear glass.
    xs = [-.545,-.519,-.503,*np.linspace(-.485,.485,19),.503,.519,.545]
    folded = sheet([[at(x,z,d-(d+.012)*smooth(.483,.545,abs(x))) for x in xs]
                    for z,d in [(.729,-.004),(.748,.053),(.768,.053),(.804,.027),(.831,-.012)]],
                   PAINT,(0,1,-.4))
    parts += [folded,
              box((0,-2.023,.792),(.069,.034,.073),TRIM,.007,rot=(.262,0,0)),
              turned([(-.005,.019),(.007,.017),(.007,0)],14,CABIN,(0,-2.04,.79),(0,-1,.21)),
              box((0,-2.012,.648),(.442,.062,.105),TRIM,.016)]
    parts.extend(number_plate(Vector((0,-2.048,.648)),True,TRIM,PLATE,(.487,.112),label=PLATE_TEXT))
    panel_edge = rounded([(.504,.541),(.787,.541),(.785,.754),(.504,.754)],.012,3)
    detail = [panel(panel_edge,at,(0,1,0),TRIM,.037),
              tube([at(x,z,.015) for x,z in resample(panel_edge,.04)],.005,TRIM,5,True)]
    for a,b,lo,hi,m in [(.513,.587,.551,.745,TAIL),(.591,.783,.551,.643,TAIL),
                        (.591,.692,.647,.745,REFLECTOR),(.697,.782,.647,.745,AMBER)]:
        detail.append(lens(lambda x,z,d:at(x,z,.016+d),[(a,lo),(a,hi)],[(b,lo),(b,hi)],m,.006,9))
    for lo,hi,m in [(.55,.643,TAIL),(.647,.745,AMBER)]:
        detail.append(sheet([[(x,hatch(x,z)+d,z) for x,d in [(.782,-.016),(.805,-.008),(.819,.014),(.826,.089)]]
                             for z in (lo,hi)],m,(-1,1,0)))
    parts.extend(detail+mirrored(detail))
    parts += [tube([(-.531,-1.724,.244),(-.532,-1.969,.238),(-.559,-2.062,.212)],.024,RIM,14),
              turned([(0,.022),(.002,.022),(.002,0)],14,TRIM,(-.559,-2.062,.212),(-.22,-1,-.236))]


def bumper(s,coarse=False):
    y = 2.1495 if s>0 else -2.0805
    half = [(0,y),(.603,y-s*.014),(.784,y-s*.028),(.822,y-s*.053),
            (.833,y-s*.116),(.835,y-s*.29),(.833,y-s*.425)]
    path = mirror_x(half[::-1])
    path = [Vector(p) for p in path] if coarse else smooth_line(path,3)
    section = [(.528,.118),(.528,.009),(.519,0),(.478,.003),(.469,.012),
               (.417,.015),(.409,.007),(.381,.01),(.357,.021),(.274,.105),(.273,.156),(.527,.151)]
    if coarse:
        section = [(.527,.142),(.527,0),(.376,.016),(.279,.131)]
    # Loft complete horizontal contours. A perpendicular offset would
    # fold the deep returns over themselves around the tight corners.
    vs,fs,n = [],[],len(path)
    for j,(z,d) in enumerate(section):
        for i,p in enumerate(path):
            end = smooth(.106,.425,abs(p.y-y))
            inset = d*(1-.98*end)
            vs.append((p.x*(1-d*.58),p.y-s*inset+s*.065*end*smooth(.424,.275,z),z))
            if i:
                a,b = j*n+i,(j+1)%len(section)*n+i
                fs.append([a-1,a,b,b-1])
    fs.extend([[j*n+i for j in range(len(section))] for i in (0,n-1)])
    return solid(make("bumper",vs,fs,PAINT))


def bumpers(parts):
    front = bumper(1)
    parts += [front,bumper(-1)]
    skin = Skin(front)
    opening = rounded([(-.629,.359),(.629,.359),(.589,.283),(-.589,.283)],.017,4)
    parts.append(patch("air inlet",skin,FROM_FRONT,opening,TRIM,.004,.021))
    for z in (.296,.321,.345):
        parts.append(tube([FROM_FRONT.shoot(skin,(x,z))[0]+Vector((0,.009,0)) for x in np.linspace(-.596,.596,21)],
                          .004,CABIN,5))
    for s in SIDES:
        line = rounded([(s*.297,.414),(s*.763,.414),(s*.759,.466),(s*.295,.466)],.009,3)
        parts.append(ribbon(skin,FROM_FRONT,line,.006,VINYL,.004,True,.024))
    parts.extend(number_plate(Vector((0,2.142,.439)),False,TRIM,PLATE,(.494,.106),label=PLATE_TEXT))


def interior(parts):
    seats(parts,SEAT_AT,3)
    steering(parts,SEAT_AT,[-1.956])
    # Satellite switch pods either side of the rolling speedometer.
    brow = rounded([(-.625,.706),(-.603,.888),(-.129,.888),(-.032,.705)],.023,3)
    display = rounded([(-.532,.753),(-.523,.847),(-.198,.847),(-.173,.753)],.014,3)
    parts += [box((0,.533,.719),(1.345,.354,.197),CABIN,.034),
              prism(brow,"y",.34,.619,CABIN),prism(display,"y",.333,.343,TRIM),
              box((-.422,.33,.801),(.112,.009,.041),ENAMEL,.003),
              box((.253,.351,.731),(.522,.014,.078),TRIM,.006),
              tube([(0,.282,1.316),(0,.264,1.207)],.01,TRIM),
              box((0,.259,1.21),(.216,.026,.064),TRIM,.01),
              box((0,.246,1.21),(.194,.006,.052),RIM,.002)]
    for x in (-.589,-.131):
        parts.append(box((x,.311,.798),(.068,.103,.15),TRIM,.011))
        for i in range(4):
            parts.append(box((x,.256,.755+.024*i),(.052,.014,.017),CABIN,.004))
    for z in (.71,.729,.748):
        parts.append(box((.252,.341,z),(.498,.012,.008),CABIN,.002))


def wheel():
    # Pale full-face trims with eight deep oblong openings and recessed
    # bolt holes. The outer lip fits inside the moulded bead of the tyre.
    tire = [(.064,.179),(.074,.195),(.079,.207),(.082,.222),(.0825,.239),
            (.074,.269),(.067,.287),(.049,.293),(.029,.293),(.025,.286),(.021,.293)]
    profile = tire+[(-x,r) for x,r in tire[::-1]]
    out = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(profile)],24),
           spin([(.087,0,None),(.086,.045,ENAMEL),(.081,.081,ENAMEL),(.08,.106,ENAMEL)],24),
           vents(.08,.106,.157,8,.456,ENAMEL,.52),
           spin([(.08,.157,None),(.078,.168,ENAMEL),(.073,.174,ENAMEL),(.071,.175,TRIM),
                 (.071,.178,TRIM),(.071,.182,ENAMEL),(.063,.187,ENAMEL),(-.064,.187,TRIM),
                 (-.064,0,TRIM)],24)]
    for a in np.linspace(0,math.tau,4,False):
        out.append(spin([(.085,0,None),(.085,.012,TRIM),(.087,.016,TIRE),
                         (.089,.018,ENAMEL),(.081,.022,ENAMEL)],10,(.057*math.cos(a),.057*math.sin(a))))
    return out


def distant(level):
    parts = CAB.distant()+[bumper(1,True),bumper(-1,True)]
    if level=="tiny":
        # The thin scuttle can fold down to a single inverted triangle
        # after decimation. Preserve the broad, planar bonnet highlight.
        rows = []
        for y,rise in [(.89,.025),(.969,.036),(1.441,.034),(1.817,.021),(2.004,.003)]:
            rows.append([(x,y,TOP(y)+rise-.044*(x/.741)**4) for x in (-.741,-.542,0,.542,.741)])
        parts.append(sheet(rows,PAINT,(0,0,-1)))
    for y,z,w,h,m in [(2.153,.441,.246,.054,TRIM),(-2.054,.651,.248,.055,TRIM)]:
        parts.append(sheet([[(x,y,a) for x in (-w,w)] for a in (z-h,z+h)],m,(0,-y,0)))
    parts.append(sheet([[(x,y-.025*x*x,z) for x in (-w,0,w)]
                        for y,z,w in [(2.047,.29,.587),(2.122,.351,.626)]],TRIM,(0,-1,0)))
    for s in SIDES:
        parts += [sheet([[(s*x,nose(x,z)+.034,z) for x in (a,b)] for z,a,b in
                         [(.53,.348,.713),(.687,.356,.701)]],LAMP,(0,-1,0)),
                  sheet([[(s*x,nose(x,z)+d,z) for x,d in [(.716,.033),(.823,.021),(.83,-.12)]]
                         for z in (.54,.632)],AMBER,(-s,-1,0)),
                  sheet([[(s*.839,y,.584-.011*y+d) for y in (-1.93,1.004)] for d in (-.017,.017)],
                        TRIM,(-s,0,0)),
                  sheet([[side(y,z)*Vector((s,1,1))+Vector((s*.015,0,0)) for y in (-1.705,-1.217)]
                         for z in (.923,.982)],TRIM,(-s,0,0))]
        for a,b,lo,hi,m in [(.505,.788,.551,.647,TAIL),(.505,.59,.647,.748,TAIL),
                             (.59,.697,.647,.748,REFLECTOR),(.697,.788,.647,.748,AMBER)]:
            pts = [(a,-.031),(b,-.031)]
            if b>.78:
                pts += [(.827,-.006),(.83,.092)]
            parts.append(sheet([[(s*x,hatch(x,z)+d,z) for x,d in pts] for z in (lo,hi)],m,(-s,1,0)))
    parts += [box((-.85,.635,.995),(.196,.082,.107),TRIM),
              box((-.766,.663,.945),(.159,.066,.042),TRIM)]
    return parts


def build():
    parts,panes = [],[]
    skin = shell(parts)
    cabin(parts,panes,skin)
    fascia(parts)
    tail(parts)
    bumpers(parts)
    interior(parts)
    return assemble(parts,panes,wheel())


if __name__ == "__main__":
    run(Spec("bx",AXLE,RADIUS,.165,TRACK,.187,replace_trim,lift=.016,far_only=distant,disc=ENAMEL),build)
