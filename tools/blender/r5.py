"""First series short hatch in three-door and late five-door form. Run as in carkit.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from smallcars import *

AXLE, TRACK, RADIUS = 1.2095, .6415, .279
FRONT, REAR = 1.652, -1.7
# Shoulder at the pressed top of the wing. A narrow, flat facet above
# the sill runs right around both arches and into the bumpers.
BELT = Curve((REAR,.905),(-1.672,.918),(-1.495,.923),(-.98,.915),
             (.05,.901),(.593,.891),(.766,.877),(1.19,.828),
             (1.51,.789),(1.616,.761),(1.643,.749),(FRONT,.737))
WIDTH = Curve((REAR,.653),(-1.697,.672),(-1.683,.695),(-1.66,.714),
              (-1.6,.736),(-1.37,.749),(-.85,.756),(-.22,.759),
              (.613,.756),(1.241,.75),(1.482,.742),(1.577,.735),
              (1.626,.715),(1.642,.698),(1.649,.68),(FRONT,.668))


def section(y,level=None):
    w,h = WIDTH(y),BELT(y)
    tip = smooth(.71,FRONT,y)
    end = smooth(-1.21,REAR,y)
    sill = .199+.097*tip+.053*end
    ledge = .51+.008*tip+.029*end
    # Round off the step up to the bonnet more gently than the fold below.
    roll = .015*tip+.009*end
    half = [(0,sill),(w-.093,sill),(w-.063,sill+.018),(w-.048,sill+.033),
            (w-.046,.314+.044*tip+.026*end),(w-.04,.333+.045*tip+.026*end),
            (w-.009,ledge-.044),(w-.002,ledge-.014),(w,ledge),(w,ledge+.015),
            (w-.004,h-.177),(w-.013,h-.091),(w-.021,h-.055),(w-.032,h-.03),
            (w-.047,h-.015),(w-.067,h-.006),(w-.091,h-.002),(w-.13,h),
            (w-.158,h+.001),(w-.165,h+.005),(w-.191,h+.009),
            (.443,h+.01+.48*roll),(.252,h+.011+.84*roll),(0,h+.012+roll)]
    if not level:
        return half
    return [half[i] for i in ([0,1,5,8,11,13,16,20,23] if level=="far" else [0,1,8,12,16,23])]


def nose_y(x,z):
    return FRONT-.033*x*x-.267*(z-.517)-.064*smooth(.462,.281,z)


def tail_y(x,z):
    return REAR+.062*x*x+.897*max(0,z-.599)+.074*max(0,.485-z)


def form(x,y,z):
    # The number-plate panel follows the same plane as the rear screen,
    # then turns in sharply below the lamps to a vertical lock panel.
    x -= x*.09*smooth(-1.36,-1.59,y)*smooth(.466,.262,z)
    return (x,y+(nose_y(x,z)-FRONT)*smooth(1.269,FRONT,y)
            +(tail_y(x,z)-REAR)*smooth(-.94,REAR,y),z)


def arches():
    # The back wheel opening is almost flat on top, with a much smaller
    # radius at its rear corner. The front crown is level for just 18 cm.
    front = [(1.537,.28),(1.526,.394),(1.498,.506),(1.451,.561),(1.367,.587),
             (1.221,.595),(1.069,.591),(.981,.568),(.925,.506),(.87,.364),(.822,.248)]
    rear = [(-.871,.243),(-.88,.313),(-.892,.399),(-.921,.454),(-.992,.48),
            (-1.162,.486),(-1.348,.485),(-1.453,.47),(-1.49,.429),(-1.511,.337),(-1.527,.264)]
    return [front,rear]


def shell(parts,five):
    stations = [REAR,-1.697,-1.683,-1.66,-1.633,-1.599,-1.55,
                *np.linspace(-1.505,1.482,61),1.515,1.547,1.577,1.603,1.626,1.642,1.649,FRONT]
    paths = [smooth_line(line,4) for line in arches()]
    floor = [(-1.271,.664),(-.987,.331),(.456,.331),(.563,.939),(-1.302,1.08)]
    skin = pressing(stations,section,form,[(p,.45) for p in paths],floor,.657,parts)
    right = []
    for path in paths:
        right.append(flare(skin,path,[(-.004,-.012),(-.003,.009),(.004,.015),(.013,.015),
                                      (.023,.013),(.032,.009),(.049,-.002)]))
    post = -.155 if five else -.43
    front = [(.626,.878),(.671,.806),(.701,.694),(.728,.538),(.716,.373),(.703,.324)]
    middle = [(post,.891),(post+.007,.821),(post+.029,.643),(post+.028,.519),(post+.01,.324)]
    back = [(-1.035,.906),(-1.054,.842),(-1.08,.777),(-.989,.655),(-.881,.487),(-.783,.324)]
    for seam in ([front,middle,back] if five else [front,middle]):
        right.append(ribbon(skin,SIDE_R,smooth_line(seam,4),.005,TRIM,.002))
    sill = [(-.82,.313),(.814,.313)]
    right.extend([ribbon(skin,SIDE_R,[(-.82,.327),(.812,.327)],.006,TRIM,.002),
                  ribbon(skin,SIDE_R,sill,.01,RIM if five else TRIM,.005,crown=.004),
                  ribbon(skin,SIDE_R,[(-.826,.253),(.815,.253)],.098,RIM if five else SEAT,.005,crown=.006),
                  ribbon(skin,SIDE_R,[(-.795,.216),(.802,.216)],.009,CHROME if five else TRIM,.009)])
    if five:
        # Raised stainless upper return, recessed step and drain holes.
        path = [(-.823,.297),(.802,.297)]
        right += [sweep(skin,SIDE_R,path,[(-.07,.007),(-.064,.014),(-.049,.011),(-.037,.018),
                                          (-.019,.011),(-.009,.024),(.005,.023),(.012,.004)],
                        RIM,False),
                  ribbon(skin,SIDE_R,path,.008,CHROME,.026,crown=.002),
                  ribbon(skin,SIDE_R,[(-.821,.282),(.802,.282)],.006,TRIM,.019)]
        for y in (-.799,-.773,.739,.769):
            right.append(turned([(-.002,.008),(.004,.008),(.004,0)],10,TRIM,
                                (.727,y,.24),(1,0,0)))
        for y in (-.032,-.904):
            cup = rounded([(y-.069,.801),(y+.075,.801),(y+.071,.828),(y-.068,.828)],.014)
            right.append(patch("grip",skin,SIDE_R,cup,TRIM,.004,.018))
            pos,n,_ = SIDE_R.shoot(skin,(y,.821))
            right.append(box(pos+n*.018,(.035,.179,.033),TRIM,.012,3))
            if y>-.5:
                right.append(turned([(-.006,.014),(.006,.014),(.01,.009),(.01,0)],14,CHROME,
                                    *SIDE_R.shoot(skin,(y-.025,.753))[:2]))
        for z,m in [(.802,AMBER),(.81,RIM)]:
            for a,b in [(-1.302,-1.092),(-1.067,-.163),(-.145,.653),(.68,1.401)]:
                right.append(ribbon(skin,SIDE_R,[(a,z),(b,z)],.0045,m,.003))
    else:
        right.append(ribbon(skin,SIDE_R,[(-.836,.393),(.863,.393)],.021,TRIM,.005,crown=.003))
        grip = rounded([(post-.02,.72),(post+.037,.733),(post+.056,.846),
                        (post-.011,.841)],.024)
        right.append(patch("grip",skin,SIDE_R,grip,TRIM,.004,.016))
        right += [ribbon(skin,SIDE_R,[(post+.009,.733),(post+.011,.84)],.011,TRIM,.01,crown=.007),
                  turned([(-.005,.014),(.009,.013),(.012,0)],16,CHROME,
                         *SIDE_R.shoot(skin,(post+.018,.688))[:2])]
    # Bonnet shut lines and the paired louvres below the screen.
    right.append(ribbon(skin,FROM_TOP,[(.577,1.581),(.588,1.492),(.612,.848),(.639,.665)],.005,TRIM))
    for j in range(12):
        x = .057+.014*j
        right.append(ribbon(skin,FROM_TOP,[(x,.784),(x,.873)],.0065,TRIM,.002))
    parts.extend(right+mirrored(right))
    parts.append(ribbon(skin,FROM_TOP,[(-.627,.67),(0,.726),(.627,.67)],.004,TRIM,.002))
    # Fuel cap is on the right, behind the trailing edge of the rear arch.
    p,n,_ = SIDE_R.shoot(skin,(-1.496,.577))
    parts.extend([turned([(-.015,.046),(.004,.047),(.017,.041),(.02,.031),(.02,0)],24,TRIM,p,n),
                  turned([(.016,.01),(.022,.01),(.024,0)],12,CHROME,p,n)])
    return skin


# Both cars use the same roof pressing. Move the B pillar forward 27 cm
# on the later body, where the rear side glass also has to wind down.
THREE = [[(.515,.909,.039),(.09,1.284,.051),(-.389,1.304,.038),(-.409,.92,.013)],
         [(-.455,.922,.016),(-.439,1.303,.042),(-.87,1.298,.062),
          (-1.184,.951,.042),(-1.156,.932,.032)]]
FIVE = [[(.514,.91,.034),(.091,1.284,.05),(-.18,1.296,.035),(-.126,.918,.013)],
        [(-.203,.919,.015),(-.244,1.296,.045),(-.731,1.301,.054),
         (-.765,1.285,.035),(-1.007,.929,.027)]]
EAVE = Curve((-1.385,.908),(-1.167,1.146),(-1.014,1.306),(-.98,1.333),
             (-.921,1.347),(-.612,1.36),(-.281,1.359),(.006,1.348),(.105,1.323),
             (.143,1.299),(.317,1.15),(.627,.889))
EDGE = [-1.385,-1.167,-1.014,-.98,-.921,-.612,-.281,.006,.105,.143,.317,.627]
SCREENS = [(1,.627,.105,.674,.083,.012,.637,.565,.064),
           (-1,-1.385,-.98,.594,.036,.055,.548,.498,.079)]


def side(y,z):
    dz = z-.9
    x = .72-.14*dz-.271*dz*dz-.022*smooth(.068,.627,y)-.036*smooth(-.839,-1.39,y)
    return Vector((x,y,z))


def crown(u):
    return .039*(1-.59*u*u-.41*u**6)


def cabin(parts,panes,five):
    light = panes is None
    greenhouse(parts,panes,EDGE,EDGE[3:9],FIVE if five else THREE,SCREENS,side,EAVE,crown,False)
    right = []
    # The extractor sits on the rear-facing bevel above each lamp.
    def back(x,z):
        y = -1.385+.912*(z-.908)
        w = side(y,z).x
        return Vector((w*x,y-.031*(1-x*x)-.012,z))
    right.append(sheet([[back(x,z) for x in (.873,.977)]
                        for z in (.943,1.136,1.273)],VINYL if five else TRIM,(0,1,-1)))
    if not light:
        if not five:
            # Stitched black fabric sunroof, as on the green three-door.
            roof = [(a,b) for a,b in rounded([(-.416,-.763),(.416,-.763),
                                              (.416,-.033),(-.416,-.033)],.072)]
            def roof_point(x,y):
                return Vector((x,y,EAVE(y)+crown(x/side(y,EAVE(y)).x)+.004))
            parts.extend([curved_panel(roof,[],roof_point,(0,0,-1),False,TRIM),
                          tube([roof_point(*p) for p in resample(roof,.057)],.007,TRIM,6,True)])
        for i in range(19):
            z = .956+i*.0167
            right.append(tube([back(x,z)+Vector((0,-.004,.003)) for x in (.89,.963)],
                              .0027,RIM if five else SEAT,5))
        # Cap the top of the doors, trace the drip rail and return the
        # hatch joint over the rear edge of the roof.
        ys = np.linspace(-1.373,.62,36)
        right.append(tube([side(y,.892-.014*y) for y in ys],.009,TRIM,6))
        right.append(tube([side(y,EAVE(y))+Vector((.004,0,.002)) for y in np.linspace(-.98,.624,33)],
                          .007,RIM if five else CHROME,6))
        posts = [(-.162,-.216),(-1.044,-.796)] if five else [(-.43,-.416)]
        for base,top in posts:
            right.append(tube([side(base+t*(top-base),.896+t*.425)+Vector((.002,0,0))
                               for t in np.linspace(0,1,14)],.0026,TRIM,5))
        parts.append(tube([(u*side(-.939,EAVE(-.939)).x,-.939,EAVE(-.939)+crown(u)+.002)
                           for u in np.linspace(-1,1,23)],.003,TRIM,5))
        # An aerial at the scuttle and a single angular wing mirror.
        parts += [tube([(-.268,.748,.901),(-.268,.732,.973),(-.278,.333,1.41)],.003,TRIM,6),
                  box((-.268,.746,.898),(.026,.067,.028),TRIM,.009)]
        parts += [tube([(-.704,.493,.907),(-.749,.509,.937),(-.794,.486,.963)],.013,TRIM),
                  box((-.804,.478,.975),(.145,.065,.103),TRIM,.023,4,rot=(0,.053,.29)),
                  box((-.8,.449,.975),(.123,.014,.081),REFLECTOR,.007,2,rot=(0,.053,.29))]
    parts.extend(right+mirrored(right))


def front_panel(x,z,d):
    return (x,nose_y(x,z)+d,z)


def rear_panel(x,z,d):
    return (x,tail_y(x,z)-d,z)


def panel(x0,x1,z0,z1,depth,m,back=False):
    pos = rear_panel if back else front_panel
    return sheet([[pos(x,z,depth) for x in np.linspace(x0,x1,4)] for z in (z0,z1)],
                 m,(0,1 if back else -1,0))


def lamps(right,skin):
    # The clear lens is a shallow convex pressing. Broad flutes avoid hard
    # steps in the reflected environment on this very small surface.
    rim = rounded([(.398,.523),(.673,.523),(.663,.724),(.406,.724)],.019)
    surround = prism(rim,"y",-.04,.006,TRIM)
    for v in surround.data.vertices:
        x,d,z = v.co
        v.co = front_panel(x,z,d)
    right.extend([surround,tube([front_panel(x,z,.009) for x,z in rim],.005,CHROME,7,True)])
    rows = []
    for i,t in enumerate(np.linspace(0,1,29)):
        row = []
        for u in np.linspace(0,1,9):
            x = .401+.008*u+t*(.269-.016*u)
            z = .527+.194*u
            dome = t*(1-t)*4+u*(1-u)*4
            row.append(front_panel(x,z,.008+.00032*(i%2)+.012*dome))
        rows.append(row)
    pane = sheet(rows,LAMP,(0,-1,0))
    finish(pane,22)
    right.append(pane)
    for row in (3,6,9,20,23,26):
        right.append(tube(rows[row][1:-1],.0012,REFLECTOR,5))

    # Curve the lamp right around the return of the quarter panel. The
    # casing tapers with the wing, which is much narrower above the waist.
    def lens(t,z,depth):
        x = .557+t*(.151-.036*smooth(.71,.91,z))
        p,n,_ = FROM_BACK.shoot(skin,(x,z))
        return p+n*depth

    gasket = sheet([[lens(t,z,.004) for t in np.linspace(0,1,17)]
                    for z in np.linspace(.606,.896,21)],TRIM,(0,1,-1))
    thicken(gasket,.01)
    right.append(gasket)
    for z0,z1,m in [(.612,.77,TAIL),(.775,.89,AMBER)]:
        rows = []
        for u in np.linspace(0,1,12):
            z = z0+(z1-z0)*u
            rows.append([lens(t,z,.008+.009*t*(1-t)+.007*u*(1-u))
                         for t in np.linspace(.044,.959,16)])
        piece = sheet(rows,m,(0,1,-1))
        thicken(piece,.006)
        right.append(piece)
        for t in (.108,.865):
            z = z0+.017 if m==TAIL else z1-.017
            right.append(turned([(-.005,.004),(.002,.004),(.003,0)],8,RIM,
                                lens(t,z,.011),(.09,-1,.89)))


def masks(parts,skin,five):
    right = []
    lamps(right,skin)
    # Two narrow inlets in a single rebate, disappearing under the light units.
    line = rounded([(-.415,.486),(.415,.486),(.408,.552),(-.408,.552)],.012)
    parts.append(patch("air inlet",skin,FROM_FRONT,line,TRIM,.012,.036))
    for z in (.49,.51,.53,.548):
        parts.append(tube([front_panel(x,z,.018) for x in np.linspace(-.407,.407,17)],
                          .005,TRIM if z!=.51 else SEAT,6))
    # Full width rubber strip turns under the main lamps.
    base = rounded([(-.672,.466),(.672,.466),(.668,.521),(-.668,.521)],.009)
    parts.append(patch("air dam",skin,FROM_FRONT,base,TRIM,.012,.026))
    parts.append(tube([front_panel(x,.517,.018) for x in np.linspace(-.662,.662,23)],
                      .0035,RIM,6))
    # Two short strips around a black enamel centre.
    for s in (-1,1):
        parts.append(tube([front_panel(.007*s,.668,.009),front_panel(.027*s,.621,.009),
                           front_panel(.007*s,.591,.009)],.006,CHROME,6))
    parts.append(panel(-.008,.008,.606,.639,.014,TRIM))
    line = [(.548,.899),(.55,.619),(.549,.505),(.524,.489),(0,.488)]
    parts.append(ribbon(skin,FROM_BACK,mirror_x(line),.006,TRIM,.003))
    # Inset rear plate with twin vertical number lamps.
    base = number_plate(Vector((0,0,.752)),True,TRIM,PLATE,(.466,.114),label="2586 JV 92" if five else "5623 NB 75")
    base += [box((k*.27,0,.752),(.073,.051,.108),TRIM,.013,3) for k in SIDES]
    base += [box((k*.241,-.016,.751),(.009,.025,.089),REFLECTOR,.004) for k in SIDES]
    for piece in base:
        for v in piece.data.vertices:
            v.co.y += tail_y(v.co.x,v.co.z)-.019
    parts.extend(base)
    parts.extend([turned([(-.008,.021),(.013,.023),(.017,.017),(.017,0)],18,CHROME,
                         (0,REAR,.581),(0,-1,0)),
                  box((0,REAR-.018,.578),(.003,.004,.015),TRIM,.001)])
    for x,label in [(-.417,"TL" if not five else "TL  5"),(.407,"1100")]:
        parts.append(panel(x-.079,x+.079,.65,.685,.011,TRIM,True))
        text = lettering(label,(x,0,.668),True,PLATE,.028)
        for v in text.data.vertices:
            v.co.y = tail_y(v.co.x,v.co.z)-.014
        parts.append(text)
    parts.extend(right+mirrored(right))


def bumpers(parts,five,level=None):
    for front,s,y in [(True,1,1.726),(False,-1,-1.798)]:
        m = PAINT if five else SEAT
        half = [(.75,1.504 if front else -1.462),(.759,y-s*.169),(.751,y-s*.103),(.728,y-s*.07),
                (.682,y-s*.052),(.594,y-s*.036),(.388,y-s*.016),(0,y)]
        path = [Vector(q) for q in mirror_x(half)]
        if not level:
            path = smooth_line(path,3)
        profile = [(.473,.152),(.466,.013),(.459,.001),(.438,0),(.337,.006),
                   (.304,.022),(.282,.034),(.268,.048),(.26,.061),(.26,.12)]
        if front:
            profile = [(.49,.11),(.487,.012),(.478,.003),(.466,0),(.349,.005),
                       (.279,.021),(.248,.018),(.228,.004),(.211,.013),(.218,.11)]
        if level:
            if level=="tiny":
                path = [path[i] for i in [0,3,5,7,9,11,14]]
            profile = [profile[i] for i in [0,2,5,9]]
        # Blend fore-and-aft moulding depth into the side return. The
        # triangular ends climb the rear wheel rim, clear of the tyre.
        n = len(profile)
        def point(p,z,d):
            bend = smooth(.44,.211,z)
            around = smooth(.617,.754,abs(p.x))
            x = p.x*(1-(.032 if front else .041)*bend)-math.copysign(d*around,p.x)
            reach = smooth(.082,.332 if not front else .223,s*(y-p.y))
            inset = (1-around)*(d+(.004 if front else .012)*bend)
            v = p.y-s*inset+s*(.041 if front else .112)*bend*reach
            return (x,v,z)
        verts = [point(p,z,d) for p in path for z,d in profile]
        faces = [(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i)
                 for a in range(len(path)-1) for i in range(n)]
        faces.extend([list(range(n)),list(range(len(verts)-n,len(verts)))])
        bumper = solid(make("wrap",verts,faces,m))
        if not level:
            for z in np.linspace(.331,.397,5):
                d = .454-z if front else .438-z
                strip = [point(p,z,.058*d-.002) for p in path[2:-2]]
                parts.append(tube(strip,.0042,RIM if five else TRIM,5))
            parts.append(tube([point(p,profile[1][0]+.004,.013) for p in path],.006,TRIM,5))
        parts.append(bumper)
        for k in SIDES:
            if front:
                parts += [box((k*.516,1.705,.385),(.221,.022,.09),TRIM,.008 if not level else 0,
                              rot=(0,0,-k*.087)),
                          box((k*.56,1.719,.385),(.111,.017,.068),AMBER,.007 if not level else 0,
                              rot=(0,0,-k*.087)),
                          box((k*.462,1.726,.385),(.079,.016,.068),REFLECTOR,.007 if not level else 0,
                              rot=(0,0,-k*.087))]
            else:
                parts.append(box((k*.499,-1.782,.359),(.102,.026,.037),TAIL,.006 if not level else 0,
                                 rot=(0,0,k*.094)))
    if not level:
        parts.append(box((0,1.727,.397),(.609,.014,.057),TRIM,.006))
        for x in np.linspace(-.293,.293,13):
            parts.append(box((x,1.736,.396),(.007,.009,.047),SEAT,.003,1))
        parts.extend(number_plate(Vector((0,1.723,.296)),False,TRIM,PLATE,(.466,.103),
                                  label="2586 JV 92" if five else "5623 NB 75"))
    else:
        parts.append(box((0,1.738,.295),(.464,.025,.104),TRIM))


def wheel(five):
    profile = [(.064,.168),(.073,.201),(.074,.236),(.066,.261),(.052,.275),(.038,.279),
               (.023,.279),(.02,.273),(.017,.279)]
    tire = profile+[(-x,r) for x,r in reversed(profile)]
    objs = [spin([(x,z,TIRE if i else None) for i,(x,z) in enumerate(tire)],24),
            spin([(.084,0,None),(.083,.022,TRIM),(.079,.029,CHROME),(.078,.038,ENAMEL),
                  (.072,.041,RIM),(.07,.054,ENAMEL),(.069,.071,ENAMEL),(.061,.081,ENAMEL),
                  (.047,.091,RIM),(.038,.098,ENAMEL)],24),
            vents(.038,.098,.147,9 if five else 8,.713 if five else .577,ENAMEL,.686),
            spin([(.038,.147,None),(.042,.151,RIM),(.064,.161,ENAMEL),
                  (.068,.169,CHROME),(.062,.175,RIM),(-.062,.17,TRIM),(-.062,0,TRIM)],24)]
    for i in range(3):
        _,y,z = polar(0,.058,math.tau*i/3)
        objs.extend([spin([(.084,0,None),(.084,.01,CHROME),(.078,.013,RIM),(.068,.013,TRIM)],6,(y,z)),
                     spin([(.078,.013,None),(.075,.019,TRIM),(.069,.023,ENAMEL)],12,(y,z))])
        if five:
            a = math.tau*i/3
            objs.append(box(polar(.055,.108,a),(.018,.087,.021),ENAMEL,.007,1,rot=(a,0,-.339)))
    if not five:
        objs.append(spin([(.092,0,None),(.091,.027,CHROME),(.085,.04,CHROME),(.076,.043,RIM)],24))
    for o in objs:
        finish(o,34)
    return join("wheel",objs)


def traffic(level,five):
    # Sample the original section curves first, then cut the two distinct
    # wheel wells. Keep the same screen borders and glazing as the full car.
    detail = level=="far"
    stations = [REAR,-1.67,-1.509,-1.273,-.939,.508,.843,1.314,1.592,FRONT]
    if detail:
        stations = sorted(stations+[-1.691,-1.591,-.316,1.162,1.519,1.625,1.648])
    verts,faces = [],[]
    for j,y in enumerate(stations):
        half = section(y,level)
        loop = half+[(-x,z) for x,z in half[-2:0:-1]]
        n = len(loop)
        verts.extend(form(x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                faces.append((a-n,b-n,b,a))
        if j in (0,len(stations)-1):
            # Vertical divisions preserve the rolled top of the tailgate.
            for i in range(1,len(half)):
                k = i-1
                polygon = [k,i,n-i,(n-k)%n]
                faces.append([j*n+p for p in dict.fromkeys(polygon)])
    hull = solid(make("shell",verts,faces,PAINT))
    cuts = []
    for path in arches():
        if not detail:
            path = [path[i] for i in (0,2,3,5,7,8,10)]
        for s in SIDES:
            cuts.append(prism([(path[0][0],.06)]+path+[(path[-1][0],.06)],"x",
                              .458*s,s,TRIM))
    cut(hull,cuts)
    parts = [hull]
    cabin(parts,None,five)
    bumpers(parts,five,level)
    if not five:
        parts.append(sheet([[(x,y,EAVE(y)+crown(x/.605)+.007) for x in (-.413,0,.413)]
                            for y in (-.749,-.392,-.051)],TRIM,(0,0,-1)))
    parts += [panel(-.413,.413,.48,.552,.024,TRIM),
              panel(-.28,.28,.69,.809,.031,TRIM,True)]
    for s in SIDES:
        # Returns bridge the lamp edges to the curved corner of the hatch.
        parts += [sheet([[(s*x,tail_y(x,z)-d,z) for x,d in ((.69,-.013),(.69,-.081))]
                        for z in (.609,.89)],TRIM,(-s,0,0)),
                  sheet([[(s*x,nose_y(x,z)+d,z) for x,d in ((.676,.03),(.676,-.062))]
                         for z in (.526,.727)],TRIM,(-s,0,0)),
                  panel(.394*s,.676*s,.526,.727,.025,LAMP)]
        for z0,z1,m in [(.607,.771,TAIL),(.772,.898,AMBER)]:
            parts.append(sheet([[rear_panel(s*x,z,d) for x,d in
                                 [(.556,.026),(.611,.022),(.662,.013),(.69,-.013)]]
                                for z in (z0,z1)],m,(0,1,-1)))
    if detail:
        parts.append(panel(-.653,.653,.475,.521,.02,TRIM))
        for z in (.343,.372,.401):
            for x in (-.6,.6):
                parts.append(sheet([[(v,-1.797+.084*abs(v)**2,h) for v in np.linspace(0,x,5)]
                                    for h in (z,z+.006)],RIM if five else TRIM,(0,1,0)))
        parts += [box((-.804,.478,.975),(.145,.065,.103),TRIM),
                  tube([(-.704,.493,.907),(-.794,.486,.963)],.013,TRIM,4)]
        for s in SIDES:
            if five:
                for y in (-.032,-.904):
                    parts.append(box((s*.745,y,.82),(.043,.178,.034),TRIM))
            else:
                parts.append(box((s*.742,-.423,.773),(.042,.065,.108),TRIM))
    return parts


def build(five):
    parts,panes = [],[]
    skin = shell(parts,five)
    cabin(parts,panes,five)
    masks(parts,skin,five)
    bumpers(parts,five)
    seating(parts,.311,-.095,.468,-.911,False)
    parts += [box((0,.474,.763),(1.282,.29,.198),CABIN,.048,3),
              box((-.311,.358,.839),(.417,.224,.095),TRIM,.027,3),
              tube([(-.351,-1.29,.214),(-.351,-1.759,.197)],.02,TRIM,12)]
    for piece in parts+panes:
        if not piece.data.polygons[0].use_smooth:
            finish(piece,32)
    return join("body",parts),join("glass",panes),wheel(five)


def export(five=False):
    run(Spec("laureate" if five else "renault5",AXLE,RADIUS,.148,TRACK,.173,
             lambda p: True,lift=.016,far_only=lambda level: traffic(level,five),disc=ENAMEL),
        lambda: build(five))


if __name__ == "__main__":
    export()
