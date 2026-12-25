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
TOP = Curve((BACK,.884),(-1.973,.926),(-1.932,.965),(-1.853,.96),
            (-1.259,.925),(-.395,.912),(.847,.895),(1.319,.838),
            (1.787,.765),(2.011,.722),(FRONT,.704))


def belt(y):
    # The long break in the flank is also the top of both bumpers.
    return .598-.022*y


def nose(x,z):
    return FRONT-.038*x*x-.236*(z-.543)-.193*smooth(.527,.228,z)


def hatch(x,z):
    return BACK+.025*x*x+.182*(z-.653)+.134*smooth(.563,.274,z)


def project(x,y,z):
    return (x,y+(nose(x,z)-FRONT)*smooth(1.61,FRONT,y)
              +(hatch(x,z)-BACK)*smooth(-1.624,BACK,y),z)


def section(y):
    x,h = WIDTH(y),TOP(y)
    bottom = .182+.111*smooth(-1.381,-1.876,y)+.106*smooth(1.461,1.874,y)
    crease = belt(y)
    skirt = smooth(-.777,-1.05,y)*smooth(-1.925,-1.711,y)
    # The flank has three planes, a folded-in sill, an out-turned
    # lower door, then flat metal reaching to a crisp chamfered shoulder.
    low = bottom + (.315-bottom)*.79
    head = smooth(1.476,2.073,y)
    return [(0,bottom),(x-.167,bottom),(x-.124,bottom+.009),(x-.108,low),
            (x-.087,.298),(x-.064,.304),(x-.06,.311),(x-.057,.318),
            (x-.041+.028*skirt,.407),(x-.02+.015*skirt,crease-.104),
            (x-.006+.003*skirt,crease-.033),(x-.003,crease-.015),
            (x-.002,crease-.008),(x,crease),(x-.001,crease+.009),
            (x-.002,crease+.021),(x-.008,h-.094),(x-.013,h-.074),
            (x-.016,h-.068),(x-.052,h-.042),(x-.091,h-.016),
            (x-.098,h-.012),(x-.111,h-.01),(x-.126,h-.008),
            (x-.138,h-.004),(.519,h+.006),(.379,h+.01-.006*head),
            (.217,h+.013-.008*head),(0,h+.016-.01*head)]


def shell(parts):
    hull = pressing([BACK,-1.989,-1.979,-1.958,-1.922,-1.883,
                     *np.linspace(-1.825,1.857,55),1.914,1.972,2.012,2.047,2.067,FRONT],section,project)
    skin = Skin(hull)
    # Squared, leaning front arch. The rear opening has a shallower
    # leading cut and a long flat ledge which runs into the bumper.
    arch = [(1.722,.269),(1.704,.391)]
    arch += bend((1.704,.391),(1.575,.627),(1.376,.646),.126,9)
    arch += [(1.374,.646),(1.253,.645)]
    arch += bend((1.253,.645),(1.102,.635),(.95,.341),.122,9)
    arch += [(.941,.312),(.927,.24)]
    skirt = [(-.925,.23),(-.945,.308)]
    skirt += bend((-.945,.308),(-1.057,.469),(-1.322,.475),.09,8)
    skirt += [(-1.374,.475),(-1.729,.478)]
    well = [(-1.675,.134),(-1.673,.57),(-1.611,.659),(-1.041,.659),(-.978,.568),(-.977,.134)]
    cuts = [prism([(-1.146,1.041),(-1.146,.799),(-.91,.307),(.558,.307),
                   (.805,.863),(.806,1.041)],"x",-.677,.677,CABIN)]
    for s in SIDES:
        cuts += [prism([(1.722,.105)]+arch+[(.927,.105)],"x",s*.43,s*1.1,TRIM),
                 prism(skirt+[(-1.727,.1),(-.927,.1)],"x",s*.51,s*1.1,TRIM),
                 prism(well,"x",s*.46,s*.788,TRIM)]
    cut_body(hull,cuts)
    parts.append(hull)
    detail = [rolled_edge(skin,arch,.016,.051),rolled_edge(skin,skirt,.015,.037)]
    for line in [[(.883,.892),(.912,.797),(.929,.591),(.916,.402),(.893,.316)],
                 [(-.161,.9),(-.148,.739),(-.145,.594),(-.152,.454),(-.163,.308)],
                 [(-1.213,.916),(-1.197,.803),(-1.186,.667),(-1.157,.622),
                  (-1.045,.487),(-.973,.393),(-.915,.309)]]:
        detail.append(ribbon(skin,SIDE_R,smooth_line(line,5),.0046,TRIM,.002))
    for a,b in [(-1.957,-1.194),(-1.184,-.151),(-.139,.924),(.935,1.046),(1.617,1.923)]:
        detail.append(ribbon(skin,SIDE_R,[(a,belt(a)),(b,belt(b))],.025,TRIM,.005,crown=.004))
    detail.append(ribbon(skin,SIDE_R,[(-.915,.252),(.919,.252)],.097,PAINT,.004,crown=.001))
    detail.append(ribbon(skin,SIDE_R,[(-.921,.307),(.922,.307)],.006,TRIM,.004,crown=.002))
    for y in (.006,-1.011):
        z = .773-.019*y
        outline = rounded([(y-.076,z-.05),(y+.076,z-.05),(y+.083,z+.032),
                           (y-.084,z+.032)],.013,3)
        p,n,_ = SIDE_R.shoot(skin,(y,z))
        detail += [patch("cup",skin,SIDE_R,outline,VINYL,.003,.016),
                   box(p+Vector((.008,0,.013)),(.022,.151,.038),TRIM,.008,rot=(0,-.076,0)),
                   box(p+Vector((.016,0,-.011)),(.008,.144,.009),CABIN,.004)]
    p,n,_ = SIDE_R.shoot(skin,(-.094,.684))
    detail += [turned([(-.006,.015),(.003,.015),(.008,.011),(.008,0)],14,CHROME,p,n),
               tube([p+Vector((.009,0,dz)) for dz in (-.006,.006)],.002,TRIM,5),
               ribbon(skin,FROM_TOP,[(.699,2.018),(.705,1.867),(.71,1.377),(.719,.961)],
                      .005,TRIM,.002,step=.018)]
    parts.extend(detail+mirrored(detail))
    filler = rounded([(-1.803,.68),(-1.628,.68),(-1.628,.796),(-1.803,.796)],.014,3)
    parts.append(ribbon(skin,SIDE_R,filler,.005,TRIM,.002,True))
    for y in (.991,1.011,1.031,1.051):
        parts.append(ribbon(skin,FROM_TOP,[(-.633,y),(.633,y)],.008,TRIM,.002))
    return skin


# A crisp break at the end of the almost level roof carries straight
# into the tailgate. The door windows meet at a raked black B pillar.
EAVE = Curve((-1.932,.948),(-1.77,1.02),(-1.44,1.154),
             (-1.122,1.287),(-1.016,1.311),(-.743,1.327),(-.319,1.333),
             (.204,1.328),(.301,1.307),(.476,1.19),(.927,.881))
WINDOWS = [
    [(.819,.88,.009),(.275,1.261,.039),(.227,1.276,.03),(-.248,1.281,.009),(-.115,.9,.009)],
    [(-.199,.902,.009),(-.309,1.281,.009),(-.727,1.27,.022),(-.826,1.205),(-.821,.907,.009)],
    [(-.864,.908,.009),(-.863,1.185,.009),(-1.179,1.009,.013),(-1.164,.915,.009)]]


def side(y,z):
    dz = z-.873
    return Vector((.756-.337*dz-.077*dz*dz-.045*smooth(-1.132,-1.942,y)
                   -.02*smooth(.381,.936,y),y,z))


CAB = Canopy((-1.932,-1.016,.298,.927),EAVE,side,.035,(.061,.014),WINDOWS)


def cabin(parts,panes,skin):
    CAB.build(parts,panes)
    # Rising waist and blacked-out B pillar. A pair of slender guides
    # splits the rear door into dropping glass and a fixed quarter light.
    detail = [tube([side(y,.884-.017*y)+Vector((.002,0,0)) for y in np.linspace(-1.195,.838,34)],
                   .012,TRIM,6),
              panel([(-.113,.895),(-.246,1.285),(-.315,1.285),(-.203,.893)],
                    lambda y,z:side(y,z)+Vector((.006,0,0)),(-1,0,0),TRIM,.042),
              tube([side(-.842-.016*(z-.91),z)+Vector((.008,0,0)) for z in np.linspace(.907,1.194,6)],.012,TRIM,6)]
    # Short ducts stamped in the broad C pillar below the roof break.
    vent = rounded([(-1.218,.918),(-1.716,.925),(-1.799,.995),(-1.224,1.002)],.009,3)
    detail.append(panel(vent,lambda y,z:side(y,z)+Vector((.004,0,0)),(-1,0,0),VINYL,.038))
    for i in range(4):
        z = .923+.019*i
        rows = [[side(y,z+t)+Vector((depth,0,0)) for y in np.linspace(-1.717-.018*i,-1.217,10)]
                for t,depth in [(-.004,.005),(0,.014),(.006,.013),(.01,.005)]]
        detail.append(sheet(rows,PAINT,(-1,0,-.2)))
        detail.append(tube([side(y,z+.01)+Vector((.005,0,0)) for y in
                            np.linspace(-1.717-.018*i,-1.217,10)],.0024,TRIM,5))
    detail.append(tube([side(y,z)+Vector((.009,0,0)) for y,z in
                        [(-1.215,.911),(-1.213,.967),(-1.219,1.024),(-.744,1.292)]],.0025,TRIM,5))
    parts.extend(detail+mirrored(detail))
    # Close the returns where the C pillar meets the tailgate extrusion.
    for s in SIDES:
        path = [side(y,EAVE(y)) for y in (-1.84,-1.879,-1.916,-1.932)]
        parts.append(sheet([[(s*(p.x+dx),p.y,p.z+dz) for p in path]
                            for dx,dz in [(-.019,-.005),(.008,-.012),(.021,-.078)]],
                           PAINT,(-s,1,-1)))
    # A single trapezoidal mirror over the front quarter.
    parts += [panel([(.581,.875),(.834,.87),(.599,1.022)],
                    lambda y,z:Vector((-.006-side(y,z).x,y,z)),(1,0,0),TRIM,.032),
              tube([(-.727,.712,.925),(-.858,.642,.963)],.022,TRIM),
              box((-.876,.634,.994),(.182,.072,.113),TRIM,.018,3,rot=(0,0,.209)),
              box((-.867,.599,.995),(.158,.008,.094),REFLECTOR,.003,rot=(0,0,.209))]
    # Single central pantograph and rear wiper.
    for s,c,w in [(1,.318,.541),(-1,.256,.433)]:
        path = [CAB.screen(s,c+t,.123+.115*t)+Vector((0,s*.01,.01)) for t in np.linspace(-w,w,15)]
        pivot = CAB.screen(s,-.117,.02)
        parts += [tube(path,.009,TRIM,6),
                  tube([pivot,path[3]+Vector((0,s*.009,.019)),path[7]+Vector((0,s*.012,.008))],.008,TRIM,6),
                  turned([(-.008,.021),(.021,.017),(.021,0)],12,TRIM,pivot,(0,s,1))]
    for a,b in [(-1.857,-1.122),(.754,.905)]:
        parts.append(patch("shelf",skin,FROM_TOP,[(-.646,a),(.646,a),(.646,b),(-.646,b)],CABIN,.005,.073))
    parts += [turned([(-.005,.019),(.017,.014),(.021,0)],12,TRIM,(0,.241,1.351),(0,.1,1)),
              tube([(0,.241,1.365),(0,-.259,1.584)],.0027,RIM,6)]


def fascia(parts):
    def at(x,z,d=.006):
        return x,nose(x,z)+d,z

    # The unvented nose runs right down to the bumper. The underside of
    # the lip leaves a dark slit across the gap between the lamp frames.
    xs = np.linspace(-.347,.347,15)
    lip = sheet([[at(x,z,d) for x in xs] for z,d in [(.564,.002),(.57,.019),(.575,.021),
                                                       (.603,.023),(.615,.021),(.697,.005),(.713,-.005)]],
                PAINT,(0,-1,0))
    thicken(lip,.013)
    parts += [lip,sheet([[at(x,z,.009) for x in np.linspace(-.791,.791,26)]
                        for z in (.543,.566)],TRIM,(0,-1,0))]
    # A small off-centre pair of bright creases in the painted panel.
    for z in (.629,.651):
        parts.append(tube([at(x,z+dz,.029) for x,dz in
                           [(-.253,-.009),(-.222,.007),(-.198,-.006)]],.0048,CHROME,7))
    frame = rounded([(.349,.55),(.713,.549),(.707,.698),(.351,.7)],.007,3)
    detail = [panel(frame,lambda x,z:at(x,z,.009),(0,-1,0),TRIM,.027),
              tube([at(x,z,.016) for x,z in resample(frame,.031)],.0046,REFLECTOR,6,True)]
    # A convex main bowl behind the vertical prism ribs gives the inner
    # and outer thirds different reflections as the car passes the camera.
    def face(x,z,d):
        bulb = .013*math.exp(-((x-.519)**2*115+(z-.62)**2*274))
        return at(x,z,.015+d+bulb)
    light = lens(face,[(.356,.557),(.358,.693)],[(.704,.557),(.699,.69)],LAMP,.007,31)
    light.data.materials.append(mat(HEAD))
    # Milky central prism facets scatter light through the Fresnel ribs
    # while the perimeter remains reflective in daytime.
    for p in light.data.polygons:
        rib,band = divmod(p.index,5)
        if (rib%2==1 and 0<band<4) or (band==2 and 26<=rib<=32):
            p.material_index = 1
    detail.append(light)
    for z in (.567,.679):
        detail.append(tube([face(x,z,.007) for x in np.linspace(.361,.699,17)],.0014,REFLECTOR,5))
    # Square amber corners sit one step below the tops of the lights.
    detail.append(panel([(.708,.552),(.795,.552),(.794,.648),(.708,.648)],
                        lambda x,z:at(x,z,.009),(0,-1,0),TRIM,.027))
    detail.append(lens(lambda x,z,d:at(x,z,.015+d),
                       [(.715,.555),(.713,.644)],[(.792,.558),(.789,.644)],AMBER,.006,8))
    for z in (.552,.648):
        detail.append(tube([at(.713,z,.012),at(.793,z,.012),at(.811,z,-.006),
                            at(.821,z,-.104)],.004,TRIM,5))
    detail.append(sheet([[(x,nose(x,z)+d,z) for x,d in
                           [(a,.016),(.804,.014),(.815,-.003),(.824,-w)]]
                         for z,a,w in [(.557,.792,.129),(.593,.79,.121),(.645,.789,.105)]],AMBER,(-1,-1,0)))
    parts.extend(detail+mirrored(detail))


def tail(parts):
    def at(x,z,d=.009):
        return x,hatch(x,z)-d,z

    # An unbroken folded edge over the plate, with an inset between the
    # full-depth light clusters. The model designation sits above the lens.
    xs = [-.758,-.736,-.717,*np.linspace(-.69,.69,23),.717,.736,.758]
    folded = sheet([[at(x,z-.041*smooth(.691,.758,abs(x))*smooth(.875,.946,z),
                        d-(d+.008)*smooth(.694,.758,abs(x))) for x in xs]
                    for z,d in [(.816,-.005),(.824,.047),(.834,.048),
                                (.899,.028),(.926,.009),(.946,-.029)]],PAINT,(0,1,-.4))
    parts += [folded,
              box((0,-2.015,.867),(.062,.025,.069),TRIM,.006,rot=(.225,0,0)),
              turned([(-.005,.014),(.007,.013),(.007,0)],14,RIM,(0,-2.03,.864),(0,-1,.21)),
              box((0,-1.993,.735),(.433,.053,.104),TRIM,.014)]
    parts.extend(number_plate(Vector((0,-2.022,.734)),True,TRIM,PLATE,(.487,.11),label=PLATE_TEXT))
    for x,label in [(.59,"14 RE"),(-.59,"SERIE 1")]:
        parts.extend([box((x,-1.995,.86),(.164,.013,.043),TRIM,.004,rot=(.174,0,.026*x)),
                      lettering(label,(x,-2.004,.86),True,RIM,.036)])
    panel_edge = rounded([(.504,.634),(.791,.634),(.79,.824),(.504,.824)],.008,3)
    detail = [panel(panel_edge,at,(0,1,0),TRIM,.033),
              tube([at(x,z,.016) for x,z in resample(panel_edge,.04)],.005,TRIM,5,True)]
    for a,b,lo,hi,m in [(.512,.597,.644,.818,TAIL),(.601,.786,.644,.725,TAIL),
                        (.601,.69,.73,.818,REFLECTOR),(.695,.788,.73,.818,AMBER)]:
        detail.append(lens(lambda x,z,d:at(x,z,.016+d),[(a,lo),(a,hi)],[(b,lo),(b,hi)],m,.006,9))
    for lo,hi,m in [(.644,.725,TAIL),(.73,.818,AMBER)]:
        detail.append(sheet([[(x,hatch(x,z)+d,z) for x,d in [(.784,-.016),(.806,-.008),(.819,.014),(.825,.093)]]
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
    section = [(0,.142),(0,.021),(-.004,.007),(-.015,.001),
               (-.044,.002),(-.054,.005),(-.057,.011),(-.063,.01),
               (-.069,.004),(-.11,.009),(-.121,.012),(-.124,.016),
               (-.131,.012),(-.171,.018),(-.182,.024),(-.23,.063),
               (-.269,.107),(-.277,.134),(-.274,.18)]
    if coarse:
        section = [(0,.141),(0,0),(-.183,.021),(-.274,.124)]
    # The bumper is higher and deeper at the rear. Each return meets
    # the break in the side panel above the rear wheel at the same rake.
    vs,fs,n = [],[],len(path)
    for j,(dz,d) in enumerate(section):
        for i,p in enumerate(path):
            z = belt(p.y)+dz*(1 if s>0 else 1.174)
            end = smooth(.106,.425,abs(p.y-y))
            inset = d*(1-.98*end)
            vs.append((p.x*(1-d*.58),p.y-s*inset+s*.063*end*smooth(.424,.275,z),z))
            if i:
                a,b = j*n+i,(j+1)%len(section)*n+i
                fs.append([a-1,a,b,b-1])
    fs.extend([[j*n+i for j in range(len(section))] for i in (0,n-1)])
    return solid(make("bumper",vs,fs,PAINT))


def bumpers(parts):
    front,back = bumper(1),bumper(-1)
    parts += [front,back]
    skin = Skin(front)
    # Deep black air mouth with recessed vertical fins. The painted lower
    # lip remains visible under the grille from an ordinary eye height.
    opening = rounded([(-.618,.378),(.618,.378),(.577,.298),(-.577,.298)],.014,4)
    parts.append(patch("air inlet",skin,FROM_FRONT,opening,TRIM,.006,.02))
    for z in (.315,.341,.364):
        parts.append(tube([FROM_FRONT.shoot(skin,(x,z))[0]+Vector((0,.012,0)) for x in np.linspace(-.581,.581,21)],
                          .0035,CABIN,5))
    for x in np.linspace(-.546,.546,17):
        parts.append(ribbon(skin,FROM_FRONT,[(x,.306),(x,.371)],.006,CABIN,.009))
    parts.extend(number_plate(Vector((0,2.152,.459)),False,TRIM,PLATE,(.486,.106),label=PLATE_TEXT))
    lip = [(0,-2.067),(.568,-2.052),(.751,-2.037),(.805,-2.014),
           (.825,-1.967),(.831,-1.905),(.832,-1.665)]
    parts.append(tube([(x,y,belt(y)+.003) for x,y in smooth_line(mirror_x(lip[::-1]),3)],.009,TRIM,6))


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
    # Pale convex trims with twelve radial cooling slots and a second
    # ring of recessed fixings, as fitted to the early saloon.
    tire = [(.064,.179),(.074,.195),(.079,.207),(.082,.222),(.0825,.239),
            (.074,.269),(.067,.287),(.049,.293),(.029,.293),(.025,.286),(.021,.293)]
    profile = tire+[(-x,r) for x,r in tire[::-1]]
    out = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(profile)],24),
           spin([(.087,0,None),(.087,.018,ENAMEL),(.085,.023,TRIM),(.086,.025,ENAMEL),
                 (.086,.05,ENAMEL),(.083,.084,ENAMEL),(.083,.099,ENAMEL)],24),
           vents(.083,.099,.156,12,.474,ENAMEL,.42),
           spin([(.083,.156,None),(.08,.167,ENAMEL),(.076,.171,ENAMEL),(.073,.172,TRIM),
                 (.072,.175,RIM),(.071,.181,ENAMEL),(.063,.187,ENAMEL),(-.064,.187,TRIM),
                 (-.064,0,TRIM)],24)]
    for a in np.linspace(0,math.tau,4,False):
        out.append(spin([(.086,0,None),(.087,.012,TRIM),(.088,.015,TIRE),
                         (.09,.017,ENAMEL),(.083,.021,ENAMEL)],10,(.056*math.cos(a),.056*math.sin(a))))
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
    for y,z,w,h,m in [(2.16,.459,.246,.054,TRIM),(-2.039,.735,.248,.055,TRIM)]:
        parts.append(sheet([[(x,y,a) for x in (-w,w)] for a in (z-h,z+h)],m,(0,-y,0)))
    parts.append(sheet([[(x,y-.025*x*x,z) for x in (-w,0,w)]
                        for y,z,w in [(2.076,.30,.577),(2.144,.377,.618)]],TRIM,(0,-1,0)))
    parts.append(sheet([[(x,2.104-.038*x*x,z) for x in (-.355,0,.355)]
                        for z in (.551,.567)],TRIM,(0,-1,0)))
    for s in SIDES:
        parts += [sheet([[(s*x,nose(x,z)+.034,z) for x in (a,b)] for z,a,b in
                         [(.556,.354,.71),(.694,.357,.703)]],LAMP,(0,-1,0)),
                  sheet([[(s*x,nose(x,z)+d,z) for x,d in [(.716,.033),(.823,.021),(.83,-.12)]]
                         for z in (.557,.645)],AMBER,(-s,-1,0)),
                  sheet([[(s*.839,y,belt(y)+d) for y in (-1.93,1.036)] for d in (-.014,.014)],
                        TRIM,(-s,0,0)),
                  sheet([[side(y,z)*Vector((s,1,1))+Vector((s*.015,0,0)) for y in (-1.733,-1.217)]
                         for z in (.923,.982)],VINYL,(-s,0,0))]
        for a,b,lo,hi,m in [(.505,.788,.644,.725,TAIL),(.505,.6,.73,.818,TAIL),
                             (.6,.697,.73,.818,REFLECTOR),(.697,.788,.73,.818,AMBER)]:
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
