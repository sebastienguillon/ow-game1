"""Early Citroën GS 1220 Club saloon. See carkit.py for build instructions.
Dimensions from workshop manual 810, normal suspension height.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from carkit import *
from coachwork import Windscreen, framed_screen

AXLE, TRACK, RADIUS = 1.275, .677, .306
SIDES = (-1, 1)
WIDTH = Curve((-1.98,.758),(-1.966,.771),(-1.90,.777),(-1.32,.792),(-.28,.804),
              (.86,.8),(1.39,.797),(1.71,.791),(1.855,.781),(1.903,.765),(1.92,.736))
TOP = Curve((-1.98,.881),(-1.967,.903),(-1.918,.915),(-1.744,.889),(-1.25,.887),
            (-.67,.889),(.54,.887),(.8,.879),(1.14,.846),(1.59,.77),(1.785,.735),
            (1.886,.711),(1.92,.693))


def nose_y(x,z):
    # The upper half of the headlamp and the valance both roll away from the bumper.
    return 1.92 - .097*x*x - .25*max(0,z-.507) - .11*smooth(.414,.19,z)


def shell(parts):
    vs, fs = [], []
    stations = [-1.98,-1.976,-1.967,-1.95,-1.92,-1.87,*np.linspace(-1.8,1.71,51),
                1.785,1.841,1.88,1.903,1.915,1.92]
    def point(x,y,z):
        dy = (nose_y(x,z)-1.92)*smooth(1.46,1.92,y)
        return (x,y+dy,z)

    for j,y in enumerate(stations):
        h,w = TOP(y),WIDTH(y)
        bottom = .184+.111*smooth(-1.24,-1.98,y)+.036*smooth(1.47,1.92,y)
        crease = h-.146
        dip = .092*smooth(1.22,1.92,y)
        # The wheel tub fits under the skirt with a narrow rolled edge.
        skirt_width = smooth(-.812,-1.043,y)*smooth(-1.975,-1.585,y)
        # Tight shoulder, convex doors, tucked-under rocker. The raised wings
        # run past the dipped centre of the bonnet all the way to the lamps.
        half = [(0,bottom),(w-.173,bottom),(w-.114,bottom+.014),(w-.073,bottom+.056),
                (w-.046+.012*skirt_width,.353),(w-.024+.007*skirt_width,.425),
                (w-.013+.003*skirt_width,.489),
                (w-.003,crease-.057),(w,crease-.009),(w-.0003,crease),
                (w-.003,crease+.009),(w-.022,h-.092),(w-.042,h-.049),
                (w-.064,h-.019),(w-.079,h-.006),(w-.103,h),
                (w-.14,h+.001),(w-.203,h+.003),(w-.27,h+.005),
                (.435,h+.009-dip*.12),(.39,h+.011-dip*.58),(.344,h+.013-dip*.98),
                (.296,h+.014-dip),(.15,h+.018-dip),(0,h+.019-dip)]
        loop = half+[(-x,z) for x,z in reversed(half[1:-1])]
        n = len(loop)

        vs.extend(point(x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                fs.append([a-n,b-n,b,a])
    # The tail is flat up to a narrow radius at the wings. Give its
    # centre separate normals from the sides of the body.
    rear = len(vs)
    vs.extend((x*.96,y,.59+(z-.59)*.922) for x,y,z in vs[:n])
    for i in range(n):
        k = (i+1)%n
        fs.append([i,k,rear+k,rear+i])
    fs.append(list(range(rear,rear+n)))
    # Triangulate the curved nose on a regular grid, sharing the wing edges.
    pts = [Vector(p) for p in loop]
    pts += [Vector((x,z)) for x in np.linspace(-.68,.68,23)
            for z in (.308,.354,.414,.507,.564,.599) if abs(x)<.61 or z>.35]
    verts,_,faces,*_ = delaunay_2d_cdt(pts, [(i,(i+1)%n) for i in range(n)], [], 1, 1e-6)
    front = [j*n+i for i in range(n)]+list(range(len(vs),len(vs)+len(verts)-n))
    vs.extend(point(x,stations[-1],z) for x,z in verts[n:])
    fs.extend([[front[i] for i in f] for f in faces])
    hull = solid(make("shell",vs,fs,PAINT))
    skin = Skin(hull)
    parts.append(hull)

    arch = [(AXLE+.348*math.cos(a),.31+.359*math.sin(a)) for a in np.linspace(0,math.pi,40)]
    # The rear cutout continues to the bumper. The section behind the arch
    # never drops down to rocker height again, even behind the rear tyre.
    skirt = [(-2.04,.462),(-1.73,.454),(-1.30,.42),(-1.103,.394)]
    skirt += bend((-1.103,.394),(-.992,.372),(-.894,.242),.06,6)+[(-.895,.242)]
    well = [(-1.641,.098),(-1.638,.612),(-1.59,.679),(-.978,.679),(-.916,.568),(-.955,.098)]
    cuts = [prism([(-1.221,.758),(-.878,.315),(.600,.315),(.600,1),(-1.221,1)],"x",-.68,.68,CABIN)]
    # No metal under the rear glass: its paint came through the shelf in the simplified version.
    cuts.append(prism([(-.62,-1.775),(.62,-1.775),(.62,-1.15),(-.62,-1.15)],"z",.78,1.2,CABIN))
    for s in SIDES:
        cuts.extend([prism([(1.623,.105)]+arch+[(.927,.105)],"x",s*.46,s,TRIM),
                     prism(skirt+[(-.895,.1),(-2.04,.1)],"x",s*.536,s,TRIM),
                     prism(well,"x",s*.45,s*.755,TRIM)])
    # Inset panel for the French black plate.
    cuts.append(prism(rounded([(-.365,.511),(.365,.511),(.365,.677),(-.365,.677)],.013),
                      "y",-2.02,-1.96,PAINT))
    cut_body(hull,cuts)
    side_details(parts,skin,arch,skirt)
    return skin


def side_details(parts,skin,arch,skirt):
    detail = [ribbon(skin,SIDE_R,arch,.014,PAINT,.001,crown=.003),
              ribbon(skin,SIDE_R,skirt,.009,PAINT,.001,crown=.002)]
    # Door shut lines meet the narrow stainless B and C pillars.
    for seam in [[(.634,.884),(.690,.850),(.733,.795),(.76,.735),(.779,.515),(.763,.354),(.729,.229)],
                 [(-.1735,.880),(-.162,.774),(-.152,.55),(-.163,.321),(-.172,.229)],
                 [(-.908,.880),(-.977,.79),(-1.003,.739),(-.977,.525),(-.899,.229)]]:
        detail.append(ribbon(skin,SIDE_R,smooth_line(seam,5),.005,TRIM,.0018,step=.016))
    detail.append(ribbon(skin,SIDE_R,[(-.894,.218),(.908,.218)],.069,TRIM,.004))
    for y in (-.784,-.052):
        # The chrome handle overhangs its recessed finger cup.
        outline = rounded([(y-.055,.771),(y+.055,.771),(y+.055,.812),(y-.055,.812)],.009,3)
        detail += [patch("cup",skin,SIDE_R,outline,TRIM,.002,.025),
                   ribbon(skin,SIDE_R,outline,.004,CHROME,.003,closed=True),
                   box((.798,y,.816),(.032,.163,.039),CHROME,.008,3,rot=(0,-.24,0)),
                   box((.815,y,.818),(.003,.101,.012),RIM,.001)]
    detail += [turned([(-.006,.023),(.004,.023),(.011,.013),(.011,0)],16,CHROME,
                      (.745,.575,.873),(1,0,.52)),
               tube([(.746,.575,.874),(.799,.565,.908),(.837,.553,.972)],.009,CHROME),
               box((.857,.554,.998),(.143,.04,.096),CHROME,.019,4,rot=(0,0,-.19)),
               box((.853,.535,.998),(.127,.008,.079),REFLECTOR,.003,2,rot=(0,0,-.19))]
    marker = SIDE_R.shoot(skin,(1.762,.585))[0]
    detail += [turned([(-.004,.022),(.006,.022),(.006,0)],16,CHROME,marker,(1,.16,0)),
               turned([(.005,.017),(.012,.016),(.018,.012),(.021,0)],16,AMBER,marker,(1,.16,0))]
    parts.extend(detail+mirrored(detail))

    # Filler only on the passenger side, just below the point of the quarter light.
    cap,normal,_ = SIDE_R.shoot(skin,(-1.755,.797))
    parts.extend([turned([(-.006,.05),(.003,.05),(.003,0)],28,TRIM,cap,normal),
                  turned([(.002,.047),(.009,.046),(.01,.04),(.005,.031),(.005,.018),
                          (.009,.017),(.009,0)],32,CHROME,cap,normal),
                  turned([(.008,.01),(.011,.009),(.011,0)],12,RIM,cap,normal)])
    for s in SIDES:
        parts.append(ribbon(skin,FROM_TOP,[(s*.638,1.832),(s*.664,1.63),(s*.68,1.23),
                                           (s*.674,1.0),(s*.640,.840),(s*.617,.738)],.005,TRIM,.002,step=.014))


# Three windows on each side under a single arched drip rail.
EAVE = Curve((-1.938,.893),(-1.862,.926),(-1.56,1.049),(-1.235,1.173),(-.987,1.255),
             (-.866,1.284),(-.66,1.304),(-.28,1.312),(.05,1.309),(.12,1.301),(.18,1.286),
             (.232,1.262),(.30,1.199),(.632,.893),(.672,.856))
# The windscreen, traced in two quarter photos through solved cameras: it stands further back at the pillars than the bonnet's edge lets one think.
GLASS_AT = Windscreen((.545,.264,1.254,.060,.024),(.688,.655,.894,.130,.030),(.672,1.0,0),round=(.045,.045))
WINDOWS = [
    [(.562,.905,.030),(.195,1.232,.085),(.115,1.267,.08),(-.266,1.271,.024),(-.158,.905,.014)],
    [(-.201,.905,.012),(-.307,1.271,.018),(-.652,1.261,.09),(-.838,1.242,.027),(-.877,.905,.01)],
    [(-.918,.905,.009),(-.877,1.235,.02),(-1.065,1.188,.065),(-1.366,1.081,.095),
     (-1.722,.942,.05),(-1.677,.911,.038),(-1.609,.905,.047)]]


def side(y,z):
    dz = z-.883
    x = .727 - .288*dz - .188*dz*dz - .058*smooth(-.865,-1.96,y) - .014*smooth(.28,.8,y)
    return Vector((x,y,z))


def crown(u):
    return .037*(1-.63*u*u-.37*u**6)


def brow(u):
    """The front edge of the roof, which follows the head of the windscreen."""
    return Vector((u*side(.232,1.262).x,.232+.080*(1-u*u),1.262+.028*(1-u*u)))


def cabin(parts,panes,skin):
    path = [*np.linspace(-1.937,.20,46),.232,*np.linspace(.27,.672,8)]
    border = [(y,EAVE(y)) for y in path]+[(.672,.846),(-1.937,.846)]
    holes = [rounded(line,.024,4) for line in WINDOWS]
    panel = prism(border,"x",-.031,0,PAINT)
    cut(panel,[prism(o,"x",-.1,.1,TRIM) for o in holes])
    # Form the window openings in one pressing, then taper it into the roof.
    bm = bmesh.new()
    bm.from_mesh(panel.data)
    bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.155],cuts=2)
    for v in bm.verts:
        v.co.x += side(v.co.y,v.co.z).x
    bm.to_mesh(panel.data)
    bm.free()

    trim, glass = [panel],[]
    for poly in holes:
        v,f,_ = fill(poly,.126)
        window = make("window",[side(*p)-Vector((.008,0,0)) for p in v],f,GLASS)
        if sum(face.normal.x*face.area for face in window.data.polygons)<0:
            window.data.flip_normals()
        glass.append(window)
        edge = [side(*p) for p in resample(poly,.082)]
        trim.extend([tube(edge,.011,TRIM,5,True),
                     tube([p+Vector((.01,0,.002)) for p in edge],.004,CHROME,5,True)])
    for a,b in [((-.179,.896),(-.287,1.282)),((-.897,.896),(-.858,1.251))]:
        trim.append(tube([side(*p)+Vector((.004,0,0)) for p in resample([a,b],.043,False)],.012,CHROME,8))
    edge = [side(y,EAVE(y)-.014) for y in np.linspace(-1.763,.610,60)]
    trim.extend([tube(edge,.008,CHROME,7),
                 tube([side(y,.893) for y in np.linspace(-1.68,.585,33)],.005,CHROME,6)])
    parts.extend(trim+mirrored(trim))
    panes.extend(glass+mirrored(glass))

    us = np.linspace(-1,1,21)
    def lid(u,s):
        y = .05+.182*s
        return (u*side(y,EAVE(y)).x,.05+(brow(u).y-.05)*s,EAVE(y)+crown(u)*(1-s)+.028*(1-u*u)*s)
    roof = sheet([[(u*side(y,EAVE(y)).x,y,EAVE(y)+crown(u)) for u in us] for y in np.linspace(-.9,.0,14)]+
                 [[lid(u,s) for u in us] for s in np.linspace(0,1,8)],PAINT,(0,0,-1))
    thicken(roof,.019)
    parts.append(roof)
    # Roof-mounted aerial and boot at the head of the windscreen.
    parts += [turned([(-.006,.018),(.012,.017),(.021,.009),(.021,0)],12,TRIM,
                     (0,.200,1.322),(0,.1,1)),
              tube([(0,.200,1.338),(0,-.436,1.536)],.0026,RIM,6)]
    # Work in distances on each screen, so the seals have a constant
    # thickness even on the much longer backlight.
    for sign,foot,head,span in ((-1,-1.91,-.9,1.08),):
        def screen(x,v):
            u,t = x/.65,v/span
            y = foot+(head-foot)*t
            z = EAVE(y)
            bow = ((.092 if sign==1 else .018)*(1-t)+.014*math.sin(math.pi*t))*(1-u*u)
            return Vector((u*side(y,z).x,y+sign*bow,z+crown(u)*(.68+.32*t)))

        low = .032 if sign==1 else .099
        frame = [(-.65,0),(.65,0),(.65,span),(-.65,span)]
        inner = [(-.612,low,.039),(.612,low,.039),(.598,span-.028,.068),(-.598,span-.028,.068)]
        outline = rounded(inner,.05,5)
        # Each rounded corner has a matching set of points on the outside.
        outer = rounded(frame,.001,5)
        edges = [[],[]]
        for i,p in enumerate(outline):
            k = (i+1)%len(outline)
            for t in np.linspace(0,1,math.ceil((p-outline[k]).length/.069),False):
                for row,line in zip(edges,[outer,outline]):
                    row.append(screen(*line[i].lerp(line[k],t)))
        surround = sheet([row+[row[0]] for row in edges],PAINT,(0,-sign,-.6))
        thicken(surround,.016)
        parts += [surround,tube(edges[1],.015,TRIM,6,True)]
        v,f,_ = fill(outline,.143)
        pane = make("screen",[screen(*p) for p in v],f,GLASS)
        if sum(face.normal.z*face.area for face in pane.data.polygons)<0:
            pane.data.flip_normals()
        panes.append(pane)

        # Extractor at the foot of the rear glass with its recessed slot.
        def vent(x,v):
            return screen(x,v)+Vector((0,-.004,.006))
        parts.append(sheet([[vent(x,v) for x in np.linspace(-.612,.612,25)]
                            for v in (.002,.042,.084,.098)],CABIN,(0,0,-1)))
        parts.append(sheet([[vent(x,v)+Vector((0,0,.003)) for x in np.linspace(-w,w,19)]
                            for v,w in [(.016,.332),(.057,.357)]],TRIM,(0,0,-1)))
    # Cover the metal under the rear glass and, as far as the seal, under the windscreen.
    parts.append(patch("shelf",skin,FROM_TOP,[(-.65,-1.789),(.65,-1.789),(.65,-1.167),(-.65,-1.167)],CABIN,.004,.068))
    parts.append(patch("shelf",skin,FROM_TOP,[(-.68,.56),(.68,.56)]+[(x,GLASS_AT.y(1,x)+.006) for x in np.linspace(.68,-.68,13)],CABIN,.003,.068))

    def base(u):
        x = u*.700
        y = GLASS_AT.y(1,x)+.075
        return Vector((x,y,FROM_TOP.shoot(skin,(x,y))[0].z-.0004))

    def edge(t):
        return side(.632-.400*t,.893+.369*t)
    pane,sheet_,seals,glass_at = framed_screen(GLASS_AT,base,edge,brow,.024)
    top = Skin(sheet_)
    top.trees += skin.trees
    thicken(sheet_,.014)
    panes.append(pane)
    parts += [sheet_,*seals]
    # Slanting slots at the foot of the screen, then the rear edge of the bonnet.
    for x in np.linspace(-.330,.290,32):
        parts.append(ribbon(top,FROM_TOP,[(x,.822),(x+.030,.922)],.0085,TRIM,.0014,step=.03))
    parts.append(ribbon(skin,FROM_TOP,[(x,1.0) for x in np.linspace(-.672,.672,29)],.005,TRIM,.0016))
    for x in (-.286,.298):
        blade = [glass_at((x+t,.064+.07*t),.012) for t in np.linspace(-.23,.23,13)]
        parts += [tube(blade,.007,TRIM,6),
                  tube([glass_at((x+.226,-.006),.008),glass_at((x+.150,.072),.022),glass_at((x,.066),.020)],.006,TRIM,6)]


def face_panel(line,material,depth,back=False):
    """Press a trim piece against the curved nose or the vertical boot."""
    if back:
        return prism(line,"y",-1.971,-1.98-depth,material)
    # A single n-gon spanning the grille would cut through the nose.
    v,f,_ = fill(line,.041)
    o = make("bezel",[(x,nose_y(x,z)+depth,z) for x,z in v],f,material)
    if sum(p.normal.y*p.area for p in o.data.polygons)<0:
        o.data.flip_normals()
    thicken(o,depth+.005)
    return o


def lens(line,material,depth,back=False):
    # Vertical flutes break up the reflection of the sky on the convex
    # lens. At night the same faces carry the game's head/brake lighting.
    lo,hi = min(x for x,z in line),max(x for x,z in line)
    count = 26 if material==LAMP else 10
    rows = []
    for i,x in enumerate(np.linspace(lo+.0001,hi-.0001,2*count+1)):
        zs = [z+(b-z)*(x-u)/(a-u) for (u,z),(a,b) in zip(line,line[1:]+line[:1])
              if min(u,a)<=x<=max(u,a) and u!=a]
        z0,z1 = min(zs),max(zs)
        row = []
        for v in (0,.09,.31,.74,.93,1):
            z = z0+(z1-z0)*v
            dome = 1-((x-lo)/(hi-lo)*2-1)**2
            d = depth+(.017 if material==LAMP else .005)*dome+(.00067 if i%2 else 0)
            d += (.016 if material==LAMP else .004)*4*v*(1-v)
            row.append((x,-1.98-d if back else nose_y(x,z)+d,z))
        rows.append(row)
    # Keep the facets distinct across the ribs, even on the clear lamp.
    o = sheet(rows,material,(0,1 if back else -1,0))
    finish(o,5)
    return o


def chevrons():
    return [prism([(0,z+.061),(.057,z+.004),(.048,z-.002),(0,z+.034),
                   (-.048,z-.002),(-.057,z+.004)],"y",1.929,1.953,CHROME) for z in (.434,.473)]


def nose(parts,skin):
    grille = rounded([(-.461,.412),(-.326,.606),(.326,.606),(.461,.412)],.012,4)
    parts += [face_panel(grille,TRIM,.008),
              tube([(x,nose_y(x,z)+.023,z) for x,z in resample(grille,.05)],.009,CHROME,7,True)]
    for z in np.linspace(.437,.578,5):
        w = .442-(z-.412)*.695
        for a,b in ([(-w,-.067),(.067,w)] if z<.53 else [(-w,w)]):
            parts.append(tube([(x,nose_y(x,z)+.018,z) for x in np.linspace(a,b,10)],.0036,CHROME,5))
    # Shallow honeycomb behind the horizontal stainless mouldings.
    for i,z in enumerate(np.linspace(.43,.58,7)):
        w = .437-(z-.412)*.695
        xs = np.linspace(-w,w,4*int(w/.039)+1)
        parts.append(sheet([[(x,nose_y(x,z)+.012,z+d+.005*(-1)**(i+k//2))
                             for k,x in enumerate(xs)] for d in (-.0016,.0016)],CABIN,(0,-1,0)))
    parts.extend(badges.chevrons(badges.Place((0,1.936,.483),(0,1,0)),.114,.55,.342,z=.017))
    # The model's name on both front wings, just ahead of the doors.
    for frame in (SIDE_R,SIDE_R.mirrored()):
        parts.extend(badges.label(badges.spot(skin,frame,(.850,.690),True),.104,.019,"GS 1220 Club",PLATE,TRIM,.0110,.090,rim=RIM))
    details = []
    outline = rounded([(.335,.604),(.406,.687),(.657,.691),(.697,.668),
                       (.739,.509),(.712,.417),(.461,.415)],.026,5)
    details += [face_panel(outline,TRIM,.015),
                tube([(x,nose_y(x,z)+.02,z) for x,z in resample(outline,.032)],.009,CHROME,7,True)]
    head = rounded([(.347,.601),(.418,.677,.039),(.647,.68,.038),(.684,.658),
                    (.722,.51),(.407,.51)],.016,4)
    details += [face_panel(head,REFLECTOR,.019),lens(head,LAMP,.021),
                tube([(x,nose_y(x,.504)+.024,.504) for x in np.linspace(.403,.729,11)],.006,CHROME)]
    for line,m in [([(.421,.494),(.604,.494),(.604,.432),(.466,.43)],AMBER),
                   ([(.61,.494),(.722,.494),(.703,.431),(.61,.432)],REFLECTOR)]:
        details.append(lens(rounded(line,.006,3),m,.019))
    for x in np.linspace(.464,.645,12):
        details.append(ribbon(skin,FROM_FRONT,[(x-.009,.261+.22*(x-.46)),(x,.336)],
                              .008,TRIM,.002,step=.009))
    parts.extend(details+mirrored(details))


def tail(parts):
    # The boot opens down to the bumper. Its short folded lip overhangs
    # the number-plate recess and continues into the angled lamp bezels.
    profile = [(-1.974,.892),(-1.988,.885),(-2.008,.839),(-2.011,.822),
               (-2.009,.816),(-1.979,.796)]
    face = sheet([[(x,y,z) for x in np.linspace(-.575,.575,17)] for y,z in profile],
                 PAINT,(0,1,-.2))
    thicken(face,.008)
    parts += [face,box((0,-2.009,.814),(1.153,.018,.014),CHROME,.005),
              box((0,-1.991,.804),(1.151,.022,.011),TRIM,.004),
              box((0,-1.983,.489),(1.152,.012,.05),PAINT,.005),
              turned([(-.006,.026),(.018,.026),(.021,.017),(.021,0)],18,TRIM,
                     (0,-1.984,.49),(0,-1,0)),
              turned([(.016,.017),(.027,.016),(.029,0)],16,CHROME,
                     (0,-1.984,.49),(0,-1,0))]
    parts.extend(number_plate(Vector((0,-1.972,.596)),True,TRIM,PLATE,(.493,.114),
                              edge=RIM,label="8124 LV 75"))
    parts.extend([box((.46,-1.984,.584),(.173,.009,.038),CHROME,.004),
                  box((.428,-1.989,.584),(.104,.004,.032),TRIM,.002),
                  badges.word(badges.Place((.428,-1.991,.584),(0,-1,0)),"GS 1220",.0150,PLATE,.080,-.002,.0008),
                  badges.word(badges.Place((.512,-1.9885,.584),(0,-1,0)),"Club",.0150,TRIM,.044,-.002,.0008)])
    seam = [(.578,-1.985,.451),(.578,-1.985,.799),(.578,-2.01,.819),(.578,-2.01,.843),
            (.578,-1.988,.875),(.578,-1.982,.886),(.578,-1.967,.907),(.578,-1.919,.919),
            (.578,-1.888,.918)]
    detail = [tube(seam,.004,TRIM,6)]
    outline = rounded([(.584,.452),(.741,.452),(.739,.663),(.721,.73),
                       (.662,.782),(.616,.807),(.584,.81)],.012,4)
    detail += [face_panel(outline,TRIM,.017,True),
               tube([(x,-2.001,z) for x,z in outline],.006,CHROME,6,True)]
    # Chrome follows the shoulder down the outside of the gasket.
    edge = [(.574,-2.009,.814),(.611,-2.003,.814),(.679,-2.002,.78),
            (.732,-1.996,.732),(.749,-1.988,.664),(.753,-1.98,.452)]
    detail.append(tube(smooth_line(edge,4),.01,CHROME))
    for poly,m in [([(.597,.655),(.724,.655),(.711,.725),(.665,.763),(.597,.794)],AMBER),
                   ([(.597,.539),(.726,.539),(.724,.643),(.597,.643)],TAIL),
                   ([(.597,.468),(.726,.468),(.726,.528),(.597,.528)],REFLECTOR)]:
        detail.append(lens(rounded(poly,.009,3),m,.022,True))
    for z in (.534,.649):
        detail.append(box((.66,-2.006,z),(.139,.009,.006),CHROME,.002))
    detail += [box((.661,-2.008,.584),(.097,.006,.062),TAIL,.003),
               box((.151,-2.023,.464),(.079,.045,.023),CHROME,.01,3)]
    parts.extend(detail+mirrored(detail))
    # The silencer is tucked up behind the rear apron.
    parts += [box((-.417,-1.746,.277),(.209,.321,.112),TRIM,.05,3),
              tube([(-.472,-1.848,.27),(-.571,-1.941,.258),(-.591,-2.071,.254)],.022,RIM,14),
              turned([(0,.02),(.002,.02),(.002,0)],14,TRIM,(-.591,-2.071,.254),(-.14,-1,-.03))]


def bumpers(parts):
    # One continuous rolled section per bumper, including the returns
    # around the corners. The rubber buffers go over the chrome blade.
    for s,y,z in [(1,2.014,.368),(-1,-2.07,.411)]:
        half = [(0,y),(.35,y-s*.009),(.626,y-s*.024),(.722,y-s*.038),
                (.776,y-s*.07),(.794,y-s*.127),(.787,y-s*.231),(.769,y-s*.334),(.761,y-s*.367)]
        path = smooth_line(mirror_x(half[::-1]),4)
        section = [(z+h,d) for h,d in [(.041,.122),(.043,.029),(.037,.009),(.024,0),
                                        (-.006,.002),(-.034,.018),(-.042,.039),(-.041,.118)]]
        parts.append(rail(path,section,CHROME,s*1.52))
        for k in SIDES:
            x = .63 if s<0 else .682
            parts.append(box((k*x,y-s*.045,z),(.05,.119,.108),TRIM,.017,3))
    parts.extend(number_plate(Vector((0,2.028,.339)),False,TRIM,PLATE,
                              (.496,.117),edge=TRIM,label="8124 LV 75"))


def traffic_body(level):
    """Body and cabin for traffic in the distance, from the same curves. Decimating the detailed car tore holes in its bonnet and roof."""
    near = level == "far"
    skirt = [(-2.04,.462),(-1.73,.454),(-1.30,.42),(-1.103,.394),(-.992,.372),(-.905,.262),(-.895,.184)]
    stations = [-1.98,-1.90,-1.744,-1.30,-1.103,-.992,-.905,-.895,-.28,.54,.86,1.71,1.86,1.92]
    stations += [AXLE+.348*math.cos(a) for a in np.linspace(0,math.pi,11 if near else 7)]
    if near:
        stations += [-1.967,-1.55,-.6,.2,1.785,1.89]
    rows = []
    for y in sorted(stations):
        h,w = TOP(y),WIDTH(y)
        lo = .184+.036*smooth(1.47,1.92,y)
        if y < -.89:
            lo = float(np.interp(y,*zip(*skirt)))
        elif abs(y-AXLE) < .349:
            lo = .31+.359*math.sqrt(max(0,1-((y-AXLE)/.348)**2))
        crease, dip = max(h-.146,lo+.004), .092*smooth(1.22,1.92,y)
        tuck = .10*(1-smooth(.25,.50,lo))
        half = [(w-.25,lo),(w-tuck,lo),(w,crease),(w-.030,h-.070),(w-.079,h-.006)]
        if near:
            half[2:2] = [(w-.35*tuck,lo+(crease-lo)*.45)]
            half += [(w-.27,h+.005),(.435,h+.009-dip*.12)]
        half += [(.344,h+.013-dip*.98),(0,h+.019-dip)]
        rows.append([Vector((x,y+(nose_y(x,z)-1.92)*smooth(1.46,1.92,y),z)) for x,z in half]+
                    [Vector((-x,y+(nose_y(x,z)-1.92)*smooth(1.46,1.92,y),z)) for x,z in reversed(half[:-1])])
    parts = [sheet(rows,PAINT,(0,0,-1))]
    n = len(half)
    # The curved nose, row by row up to the shoulder of the wings, then to the edge of the bonnet.
    edge, low = rows[-1][:n], rows[-1][0]
    across = np.linspace(1,-1,9 if near else 7)
    up = [p for p in edge[1:] if p.x > .6]
    face = [[Vector((u*p.x,nose_y(u*p.x,p.z),p.z)) for u in across] for p in up]
    top = [(p.x,p.z) for p in reversed(edge)]
    lid = [(u*up[-1].x,float(np.interp(abs(u*up[-1].x),*zip(*top)))) for u in across]
    parts.append(sheet(face+[[Vector((x,nose_y(x,z),z)) for x,z in lid]],PAINT,(0,-1,0)))
    cap = make("tail",rows[0],[list(range(len(rows[0])))],PAINT)
    if cap.data.polygons[0].normal.y > 0:
        cap.data.flip_normals()
    parts.append(cap)
    # The cabin: closed sides and one skin from the bonnet over the roof to the boot. The panes lie on it.
    line = [-1.90,-1.56,-1.235,-.987,-.66,-.28,.05,.18,.232,.632] if near else [-1.90,-1.4,-.987,-.5,.05,.232,.632]
    for k in SIDES:
        flank = [[side(y,.875+(EAVE(y)-.875)*t)-Vector((.020*(t < 1),0,0)) for t in (0,.5,1)] for y in line]
        parts.append(sheet([[Vector((k*p.x,p.y,p.z)) for p in row] for row in flank],PAINT,(-k,0,0)))
    us = np.linspace(-1,1,9 if near else 7)
    foot, back = [], []
    for u in us:
        x, inner = u*.70, 1-abs(u)**8
        a = Vector((x,GLASS_AT.y(1,x),GLASS_AT.z(1,x)-.012*inner)) if abs(u) < 1 else Vector((u*side(.632,.893).x,.632,.893))
        foot.append([Vector((x,GLASS_AT.y(1,x)+.075,TOP(.80)-.004)),a,brow(u)-Vector((0,.012*inner,.012*inner))])
    for y in reversed([y for y in line if y < .1]):
        t = min(max((y+1.91)/1.01,0),1)
        back.append([Vector((u*side(y,EAVE(y)).x,y-(1-t)*.018*(1-u*u),EAVE(y)+crown(u)*(.68+.32*t)-.010*(y < -1)*(1-abs(u)**8))) for u in us])
    parts.append(sheet([[c[i] for c in foot] for i in range(3)]+back,PAINT,(0,0,-1)))
    def shade(rows,material,look):
        parts.append(sheet(rows,material,look))

    def mask(line,material,d,back=False):
        """A flat lamp or grille, lying on the nose or on the tail."""
        pts = [(x,-1.98-d if back else nose_y(x,z)+d,z) for x,z in line]
        o = make("lamp",pts,[list(range(len(pts)))],material)
        if o.data.polygons[0].normal.y*(-1 if back else 1) < 0:
            o.data.flip_normals()
        parts.append(o)
    shade([[(x,nose_y(x,z)+.010,z) for x in np.linspace(-w,w,5)] for z,w in ((.412,.461),(.606,.326))],TRIM,(0,-1,0))
    for k in SIDES:
        mask([(k*x,z) for x,z in [(.335,.604),(.406,.689),(.657,.692),(.697,.668),(.739,.509),(.712,.417),(.461,.415)]],CHROME,.012)
        mask([(k*x,z) for x,z in [(.352,.601),(.418,.677),(.647,.680),(.684,.658),(.722,.510),(.407,.510)]],LAMP,.024)
        mask([(k*x,z) for x,z in [(.421,.494),(.604,.494),(.604,.432),(.466,.430)]],AMBER,.024)
        mask([(k*x,z) for x,z in [(.584,.452),(.741,.452),(.739,.663),(.721,.730),(.662,.782),(.584,.810)]],TRIM,.012,True)
        mask([(k*x,z) for x,z in [(.597,.655),(.724,.655),(.711,.725),(.665,.763),(.597,.794)]],AMBER,.022,True)
        mask([(k*x,z) for x,z in [(.597,.468),(.726,.468),(.726,.643),(.597,.643)]],TAIL,.022,True)
        if near:
            parts.append(box((k*.857,.554,.998),(.143,.040,.096),CHROME))
    for y,z,h in ((1.955,.368,.085),(-2.040,.411,.080)):
        s = 1 if y > 0 else -1
        bar = [(-.777,y-s*.30),(-.755,y-s*.06),(-.45,y+s*.03),(.45,y+s*.03),(.755,y-s*.06),(.777,y-s*.30)]
        shade([[(x,b-s*.10,z+h*.5) for x,b in bar]]+[[(x,b,z+d) for x,b in bar] for d in (h*.4,-h*.5)],CHROME,(0,-s,0))
    return parts


def traffic_trim(level):
    # Keep the registration panels, grille and chevrons legible when
    # the small fittings disappear from the distant mesh.
    # Replace the plate recess and extractor with simple faces.
    trim = traffic_body(level) + [sheet([[(x,y,z) for x in (-w,w)] for y,z,w in
                   [(-1.999,.45,.578),(-1.999,.793,.578),(-1.967,.887,.578)]],PAINT,(0,1,0)),
            sheet([[(x,-2.017,z) for x in (-.246,.246)] for z in (.54,.653)],TRIM,(0,1,0))]
    if level == "tiny":
        trim.append(sheet([[(x,y,z) for x in (-w,w)] for y,z,w in
                           [(-1.967,.887,.578),(-1.738,1.005,.61)]],TRIM,(0,1,-1)))
        return trim
    trim.append(box((0,2.025,.339),(.5,.015,.118),TRIM))
    for s in SIDES:
        trim.append(tube([(s*.73,.575,.869),(s*.857,.554,.998)],.012,CHROME,5))
    for z in (.448,.507,.564):
        w = .442-(z-.412)*.695
        trim.append(sheet([[(x,nose_y(x,z)+.021,z+d) for x in np.linspace(-w,w,7)]
                           for d in (-.004,.004)],CHROME,(0,-1,0)))
    return trim+chevrons()


def interior(parts):
    # The early French dash arches over the drum speedometer and falls
    # away towards the passenger vent. The dials sit back under the brow.
    brow = [(-.658,.74),(-.658,.842),(-.568,.891),(-.316,.904),
            (-.106,.882),(.086,.817),(.639,.816),(.639,.74)]
    cluster = [(-.526,.76),(-.524,.869),(-.217,.87),(-.117,.842),(-.117,.76)]
    parts += [box((0,.527,.712),(1.318,.35,.181),CABIN,.051),
              prism(rounded(brow,.061,3),"y",.327,.61,CABIN),
              prism(rounded(cluster,.015,3),"y",.322,.338,ENAMEL),
              box((-.399,.319,.829),(.113,.009,.034),TRIM),
              box((-.376,.319,.779),(.287,.009,.016),TRIM),
              box((.35,.35,.724),(.448,.008,.009),RIM)]
    for x,z,r in [(-.591,.811,.045),(.597,.772,.037),(-.31,.831,.027)]:
        parts.append(turned([(-.018,r),(.003,r),(.003,r*.83),(-.006,0)],
                            12,TRIM,(x,.314,z),(0,-1,0)))

    # Single broad spoke at eight o'clock. Make the rim in its own plane.
    wheel = Matrix.Translation((-.332,.218,.799)) @ Matrix.Rotation(1.14,4,"X")
    for piece in [tube([(.18*math.cos(a),.18*math.sin(a),0)
                        for a in np.linspace(0,math.tau,36,False)],.014,TRIM,8,True),
                  box((-.072,-.042,0),(.19,.052,.041),CABIN,.016,rot=(0,0,.53)),
                  box((-.082,-.048,.02),(.156,.026,.004),TRIM,rot=(0,0,.53)),
                  turned([(-.181,.044),(-.022,.032),(.011,.036),(.024,.027),(.024,0)],
                         16,TRIM,(0,0,0),(0,0,1))]:
        piece.data.transform(wheel)
        parts.append(piece)

    parts += [tube([(-.332,.291,.762),(-.492,.264,.786)],.006,TRIM),
              tube([(-.492,.264,.786),(-.523,.254,.793)],.011,CABIN),
              box((0,.041,.362),(.121,.471,.075),TRIM,.025),
              turned([(0,.047),(.02,.044),(.049,.016)],12,CABIN,(0,.106,.397),(0,0,1)),
              tube([(0,.107,.415),(0,.064,.589)],.008,RIM),
              turned([(-.021,.013),(-.007,.023),(.012,.02),(.02,0)],
                     12,TRIM,(0,.064,.589),(0,-.24,1))]

    # Horizontal pleats blend into smooth side bolsters. Each loft ends
    # with a rolled upper edge, without separate later-style headrests.
    def backrest(x,y,z,w,h,lean):
        profile = [(-1,-.027),(-.99,.028),(-.93,.064),(-.8,.076),(-.71,.067),
                   (-.65,.049),(0,.041),(.65,.049),(.71,.067),(.8,.076),
                   (.93,.064),(.99,.028),(1,-.027),(.91,-.054),(0,-.063),(-.91,-.054)]
        rings = [(0,.94,0),(.08,1,0)]
        for i in range(6):
            rings += [(.13+.124*(i+t),.998-.014*(i+t),p) for t,p in [(0,0),(.25,.011),(.75,.011)]]
        rings += [(.874,.914,0),(.931,.894,.004),(.969,.85,0),(1,.75,0)]
        vs, fs, n = [], [], len(profile)
        for j,(t,width,pleat) in enumerate(rings):
            for i,(u,v) in enumerate(profile):
                depth = v*(1-.65*smooth(.93,1,t)) + (pleat if abs(u)<.7 else 0)
                vs.append((x+w*u*width,y-lean*t*h+depth,z+t*h))
                if j:
                    a,b = j*n+i,j*n+(i+1)%n
                    fs.append((a-n,b-n,b,a))
        fs.extend([list(range(n)),list(range(j*n,(j+1)*n))])
        parts.append(solid(make("upholstery",vs,fs,SEAT)))

    for x in (-.332,.332):
        parts.append(box((x,-.088,.384),(.56,.482,.122),SEAT,.052))
        backrest(x,-.262,.406,.278,.602,.234)
    parts += [box((0,-.775,.447),(1.31,.489,.151),SEAT,.058),
              box((0,-1.141,.843),(1.293,.114,.046),CABIN,.019)]
    backrest(0,-.97,.473,.654,.458,.282)

    # A thin trapezoidal mirror suspended from the roof header.
    mirror = [(-.105,1.171),(-.092,1.232),(.092,1.232),(.105,1.171)]
    parts += [tube([(0,.255,1.295),(0,.234,1.212)],.01,TRIM),
              prism(rounded(mirror,.017,3),"y",.218,.239,TRIM),
              prism(rounded([(x*.92,1.202+(z-1.202)*.8) for x,z in mirror],.014,3),"y",.216,.223,RIM)]


def wheel():
    from classic_wheels import spin, vents

    # Tall 145-15 sidewalls, with a moulded bead just above the rolled rim.
    half = [(.057,.197),(.068,.218),(.0725,.247),(.062,.294),
            (.049,.305),(.026,.306),(.022,.298),(.018,.306)]
    tire = half + [(-x,r) for x,r in reversed(half)]
    tire[2:2] = [(.07,.224),(.072,.226)]
    # Only the small dome is polished. The slotted pressed wheel and lip
    # around it are pale enamel, stepped well back from the hubcap.
    dome = [(.081,0,None),(.081,.012,TRIM),(.084,.018,CHROME),
            (.082,.044,CHROME),(.077,.067,CHROME),(.069,.089,CHROME),
            (.058,.101,CHROME),(.054,.102,CHROME),
            (.053,.105,TRIM),(.056,.112,ENAMEL),
            (.052,.121,ENAMEL),(.040,.137,ENAMEL),(.038,.145,ENAMEL)]
    rim = [(.038,.166,None),(.042,.174,ENAMEL),(.057,.183,ENAMEL),
           (.058,.189,ENAMEL),(.062,.192,CHROME),(.063,.197,ENAMEL),
           (.058,.201,ENAMEL),(-.057,.201,TRIM),(-.057,0,TRIM)]
    screw = [(.087,0,None),(.087,.008,RIM),(.085,.01,CHROME),(.081,.01,RIM)]
    parts = [lathe(tire,24,lambda i:TIRE), spin(dome), spin(screw,6),
             vents(.038,.145,.166,12,.54,ENAMEL,.68), spin(rim)]
    for o in parts:
        finish(o,36)
    return join("wheel",parts)


def build():
    parts,panes = [],[]
    skin = shell(parts)
    cabin(parts,panes,skin)
    nose(parts,skin)
    tail(parts)
    bumpers(parts)
    interior(parts)
    for o in parts+panes:
        if not o.data.polygons[0].use_smooth:
            finish(o,36)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("gs",AXLE,RADIUS,.145,TRACK,.198,
             lambda p: True,
             lift=.016,far_only=traffic_trim,disc=ENAMEL),build)
