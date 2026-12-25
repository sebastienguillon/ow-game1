"""Peugeot 504 GL 2.0 saloon (1976-79). See carkit.py for build instructions.
ADAC dimensions: 4490 x 1690 x 1410 mm, wheelbase 2740 mm.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *

AXLE, TRACK, RADIUS = 1.37, .702, .316
SIDES = (-1, 1)
NOSE, TAIL_Y = 1.936, -2.306
WIDTH = Curve((TAIL_Y,.781),(-2.16,.812),(-1.41,.84),(-.32,.845),
              (.99,.842),(1.72,.826),(1.89,.8),(NOSE,.768))
TOP = Curve((TAIL_Y,.801),(-2.23,.818),(-1.79,.925),(-1.675,.954),(-1.56,.95),
            (-1.28,.914),(.734,.906),(1.18,.884),(1.76,.837),(1.89,.822),(NOSE,.804))
GRILLE = [(-.403,.738),(.403,.738),(.344,.524),(-.344,.524)]
HEADLIGHT = [(.413,.72),(.715,.768,.047),(.758,.697,.061),
             (.765,.59,.028),(.378,.557)]
SIGNAL = [(.378,.528),(.759,.56,.016),(.745,.494,.032),(.36,.485)]


def body(parts):
    # The boot falls sharply away from the raised shoulders at the C-pillars.
    verts, faces = [], []
    for j,y in enumerate(sorted([*np.linspace(TAIL_Y,NOSE,73),1.904,1.926])):
        w,h = WIDTH(y),TOP(y)
        lo = .202+.14*max(0,abs(y)-1.4)
        # Two raised folds run out into the upper inner corners of the lights.
        front = smooth(.7,1.82,y)
        fold = .495-.1*front
        crown = .02-.068*front
        crease = .626+.01*y
        half = [(0,lo),(w-.106,lo),(w-.067,lo+.021),(w-.042,lo+.077),
                (w-.012,.468),(w-.003,crease-.023),(w,crease),(w-.003,crease+.008),
                (w-.013+.011*front,h-.102),(w-.02+.014*front,h-.067),
                (w-.034+.017*front,h-.033),(w-.059+.017*front,h-.009),
                (w-.097,h),(w-.143,h-.004),(w-.158,h-.005),(w-.185,h-.002-.008*front),
                (fold+.045,h+.008-.033*front),(fold+.012,h+.009-.033*front),
                (fold,h+.01-.034*front),(fold-.012,h+.01-.039*front),
                (fold-.046,h+.012-.053*front),(.222,h+crown*.92),(0,h+crown)]
        loop = half+[(-x,z) for x,z in reversed(half[1:-1])]
        n = len(loop)
        verts.extend((x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                faces.append([a-n,b-n,b,a])
    faces.extend([list(range(n)),list(range(j*n,(j+1)*n))])
    hull = solid(make("shell",verts,faces,PAINT))
    skin = Skin(hull)
    parts.append(hull)
    openings = [prism([(-1.31,.739),(-.91,.331),(.66,.331),(.73,1),(-1.31,1)],"x",-.712,.712,CABIN)]
    openings.append(prism(rounded(GRILLE,.013),"y",1.872,2,TRIM))
    for poly in (HEADLIGHT,SIGNAL):
        opening = prism(rounded(poly,.013),"y",1.861,2,TRIM)
        openings.extend([opening,*mirrored([opening])])
    trim = []
    for y,power,height in [(AXLE,1,.386),(-AXLE,.56,.272)]:
        lip = [(y+.369*math.cos(a),.31+height*math.sin(a)**power) for a in np.linspace(0,math.pi,35)]
        outline = [(y+.368,.105)]+lip+[(y-.368,.105)]
        openings.extend(prism(outline,"x",s*.46,s*1.1,TRIM) for s in SIDES)
        trim.append(ribbon(skin,SIDE_R,lip,.025,PAINT,.003,crown=.006))
    cut_body(hull,openings)
    for line in [[(.749,.9),(.786,.63),(.752,.321),(.716,.26),(-.934,.26),
                  (-1.006,.472),(-1.111,.598),(-1.177,.639),(-1.195,.91)],
                 [(-.283,.91),(-.25,.601),(-.243,.26)]]:
        trim.append(ribbon(skin,SIDE_R,line,.0045,TRIM))
    for a,b in [(TAIL_Y+.045,1.011),(1.73,1.915)]:
        trim.append(ribbon(skin,SIDE_R,[(a,.625+.01*a),(b,.625+.01*b)],.014,CHROME,.003))
    for z in (.23,.242,.254):
        trim.append(ribbon(skin,SIDE_R,[(-.983,z),(.974,z)],.009,RIM,.005,crown=.003))
    for y in (-.127,-1.035):
        trim.extend([box((.83,y,.797),(.022,.156,.037),TRIM,.008),
                     box((.85,y,.806),(.036,.16,.022),CHROME,.009),
                     turned([(0,.013),(.009,.011),(.009,0)],12,CHROME,(.829,y-.059,.76),(1,0,0))])
    parts.extend(trim+mirrored(trim))
    parts.extend([tube([(-.77,.655,.87),(-.877,.588,.975)],.013,CHROME),
                  box((-.903,.582,1.007),(.147,.051,.098),CHROME,.024,4,rot=(0,0,.165)),
                  box((-.899,.556,1.007),(.126,.01,.075),RIM,.004,rot=(0,0,.165))])
    parts.append(ribbon(skin,FROM_TOP,[(-.647,1.756),(0,1.785),(.647,1.756)],.005,TRIM,.002))
    for s in SIDES:
        parts.append(ribbon(skin,FROM_TOP,[(s*.647,1.756),(s*.668,1.714),(s*.685,.771)],.005,TRIM))
        parts.append(ribbon(skin,FROM_TOP,[(s*.523,1.934),(s*.58,1.759)],.0035,TRIM))
        parts.append(ribbon(skin,FROM_TOP,[(s*.681,-1.672),(s*.642,-2.305)],.005,TRIM))


def cabin(parts,panes):
    def side(y,z):
        return Vector((.756-.337*(z-.906)-.045*max(0,-y-1.11),y,z))

    def panel(poly,material):
        v,f,_ = fill(rounded(poly,.018,4),.21 if material==GLASS else .065)
        o = make("panel",[side(*p) for p in v],f,material)
        if sum(p.normal.x*p.area for p in o.data.polygons)<0:
            o.data.flip_normals()
        return o

    frames,windows = [],[]
    for outline in [[(.693,.919),(.262,1.306),(.126,1.327),(-.266,1.332),(-.255,.921)],
                    [(-.318,.921),(-.328,1.331),(-.951,1.316),(-1.114,1.291),(-1.192,.923)]]:
        windows.append(panel(outline,GLASS))
        line = [side(*p) for p in rounded(outline,.037,5)]
        frames.extend([tube(line,.015,TRIM,8,True),tube([p+Vector((.013,0,0)) for p in line],.005,CHROME,6,True)])
    for outline in [[(.788,.899),(.301,1.351),(.228,1.315),(.674,.898)],
                    [(-.244,.902),(-.257,1.36),(-.342,1.355),(-.329,.902)],
                    [(-1.095,1.31),(-1.194,1.348),(-1.69,.939),(-1.174,.899)],
                    [(.767,.893),(.667,.929),(-1.44,.933),(-1.5,.9)],
                    [(.321,1.308),(.288,1.363),(-.412,1.394),(-1.173,1.348),
                     (-1.148,1.28),(-.946,1.306),(.117,1.316)]]:
        obj = panel(outline,PAINT)
        thicken(obj,.024)
        frames.append(obj)
    for i in range(6):
        y = -1.237-i*.028
        frames.append(tube([side(y,1.001)+Vector((.004,0,0)),side(y+.049,1.116)+Vector((.004,0,0))],.006,TRIM))
    frames.append(tube([side(y,z) for y,z in [(.738,.919),(.278,1.331),(.089,1.356),
                       (-.405,1.362),(-.95,1.344),(-1.169,1.315),(-1.62,.956)]],.008,CHROME))
    parts.extend(frames+mirrored(frames))
    panes.extend(windows+mirrored(windows))
    roofline = Curve((-1.188,1.338),(-.966,1.368),(-.411,1.382),(.08,1.375),(.304,1.342))
    us = np.linspace(-1,1,25)
    roof = sheet([[(u*(side(y,roofline(y)).x+.013),y,roofline(y)+.028*(1-u*u))
                   for u in us] for y in np.linspace(-1.188,.304,26)],PAINT,(0,0,-1))
    thicken(roof,.035)
    parts.append(roof)
    for s,y0,y1,z0,z1 in [(1,.772,.296,.915,1.334),(-1,-1.648,-1.174,.964,1.331)]:
        def screen(u,t):
            z = z0+(z1-z0)*t
            y = y0+(y1-y0)*t
            return Vector((u*(side(y,z).x-.023),y+s*.067*(1-u*u)*(1-t),z+.025*(1-u*u)*t))
        panes.append(sheet([[screen(u,t) for u in np.linspace(-1,1,13)] for t in (0,.5,1)],GLASS,(0,-s,0)))
        for t in (0,1):
            line = [screen(u,t) for u in us]
            parts.extend([tube(line,.019,TRIM),tube([p+Vector((0,s*.016,.008)) for p in line],.005,CHROME)])
        for u in SIDES:
            parts.append(tube([screen(u,t) for t in np.linspace(0,1,9)],.026,PAINT))
        if s>0:
            for u in (-.46,.425):
                parts.append(tube([screen(u+v,.073+.067*v)+Vector((0,.01,0))
                                   for v in np.linspace(-.371,.371,10)],.008,TRIM))
                parts.append(tube([screen(u+.24,0),screen(u,.073)+Vector((0,.01,0))],.005,CHROME))


def light_face(line,material):
    # The outer edge recedes into the wing. Prism flutes break up the reflection
    # of the sky on the convex clear glass while retaining dynamic night lighting.
    lo,hi = min(x for x,z in line),max(x for x,z in line)
    rows = []
    clear = material==LAMP
    for i,x in enumerate(np.linspace(lo+.0001,hi-.0001,55 if clear else 31)):
        zs = [z+(b-z)*(x-u)/(a-u) for (u,z),(a,b) in zip(line,line[1:]+line[:1])
              if min(u,a)<=x<=max(u,a) and u!=a]
        z0,z1 = min(zs),max(zs)
        row = []
        for v in (0,.12,.37,.75,.93,1):
            dome = 1-((x-lo)/(hi-lo)*2-1)**2+4*v*(1-v)
            depth = 1.922-.022*(x-.4)+(.011 if clear else .005)*dome+.00085*(i%2)
            row.append((x,depth,z0+(z1-z0)*v))
        rows.append(row)
    o = sheet(rows,material,(0,-1,0))
    finish(o,5)
    return o


def bumpers(parts):
    for s,y,z in [(1,2.06,.412),(-1,-2.43,.424)]:
        half = [(0,y),(.37,y-s*.006),(.657,y-s*.02),(.746,y-s*.033),
                (.807,y-s*.069),(.83,y-s*.122),(.831,y-s*.211),(.826,y-s*.317)]
        path = smooth_line(mirror_x(half[::-1]),4)
        section = [(z+h,d) for h,d in [(.043,.13),(.044,.045),(.04,.018),(.028,.004),
                                        (.012,0),(-.012,.003),(-.037,.015),(-.046,.03),(-.044,.13)]]
        parts.append(rail(path,section,CHROME,s*1.52))
        for k in SIDES:
            parts.extend([box((k*.377,y-s*.042,z),(.076,.124,.147),CHROME,.019,3),
                          box((k*.377,y+s*.016,z),(.067,.064,.148),TRIM,.015,3)])
    # Slotted lower valance, below the chrome returns.
    for k in SIDES:
        parts.append(box((k*.533,1.937,.331),(.348,.008,.056),TRIM,.004))
        for x in np.linspace(.374,.692,15):
            parts.append(box((k*x,1.944,.331),(.004,.01,.054),RIM,.002,1))


def fascia(parts):
    bumpers(parts)
    grille = rounded(GRILLE,.013)
    parts.append(prism(grille,"y",1.87,1.884,TRIM))
    parts.append(tube([(x,1.937,z) for x,z in grille],.006,CHROME,8,True))
    for i,z in enumerate(np.linspace(.536,.725,10)):
        w = .343+.269*(z-.524)
        parts.append(box((0,1.905,z),(2*w,.042,.011),TRIM,.005))
        bright = i in (2,7)
        parts.append(box((0,1.925,z+.003),(2*w,.005,.006 if bright else .003),
                         CHROME if bright else SEAT,.001,1))
    # Raised numerals sit on the bonnet's downturned leading edge.
    badge = Matrix.Translation((0,1.838,TOP(1.838)-.044)) @ Matrix.Rotation(1.417,4,"X")
    digits = lettering("504",(0,.005,0),False,CHROME,.078)
    base = box((0,0,0),(.143,.008,.055),TRIM,.003)
    for piece in (digits,base):
        piece.data.transform(badge)
        parts.append(piece)
    # Small standing lion in relief over the slats.
    crest = [(-.053,.706),(-.021,.72),(.013,.709),(.011,.681),(.037,.651),
             (.025,.62),(.048,.568),(.013,.568),(.007,.596),(-.007,.608),
             (-.033,.563),(-.057,.565),(-.03,.601),(-.02,.64),(-.055,.623),
             (-.056,.637),(-.019,.661),(-.059,.674),(-.059,.687),(-.018,.68),
             (-.016,.698),(-.046,.695)]
    parts.extend([box((0,1.932,.638),(.103,.017,.138),TRIM,.008),
                  prism([(.78*x,.638+.76*(z-.638)) for x,z in crest],"y",1.938,1.946,CHROME),
                  tube([(.021,1.945,.631),(.04,1.945,.648),(.034,1.945,.681),(.043,1.945,.692)],.004,CHROME)])
    detail = []
    # Each opening has its own dark seal, spun chrome bezel and inset glass.
    for shape,m in [(HEADLIGHT,LAMP),(SIGNAL,AMBER)]:
        line = rounded(shape,.013)
        edge = [(x,1.941-.01*(x-.4),z) for x,z in line]
        detail.extend([tube(edge,.012,TRIM,8,True),
                       tube([(x,y+.01,z) for x,y,z in edge],.0075,CHROME,8,True),
                       light_face(line,m)])
    detail.append(light_face(rounded([(.378,.528),(.492,.538),(.492,.488),(.36,.485)],.009),REFLECTOR))
    for v in detail[-1].data.vertices:
        v.co.y += .008
    border = rounded([(.453,.736),(.762,.736),(.777,.518),(.448,.518)],.024)
    detail.extend([prism(border,"y",-2.298,-2.334,TRIM),
                   tube([(x,-2.341,z) for x,z in border],.009,CHROME,8,True)])
    for x,z,w,h,m in [(.663,.677,.186,.094,AMBER),(.511,.677,.103,.094,REFLECTOR),
                      (.61,.577,.298,.092,TAIL)]:
        detail.append(box((x,-2.339,z),(w,.031,h),m,.01))
    parts.extend(detail+mirrored(detail))
    parts += [box((0,-2.308,.602),(.86,.011,.197),TRIM,.005),
              lettering("P E U G E O T",(0,-2.309,.751),True,CHROME,.05),
              lettering("504 GL",(.366,-2.316,.64),True,PLATE,.035),
              tube([(-.486,-2.08,.241),(-.486,-2.41,.215)],.026,TRIM,16)]
    for y,z,s in [(2.068,.339,1),(-2.324,.602,-1)]:
        parts.extend([box((0,y,z),(.468,.017,.114),TRIM,.006),
                      lettering("4271 FP 75",(0,y+s*.01,z),s<0,PLATE,.081)])


def traffic_body(level):
    # Keep the pressed bonnet, the break in the boot lid and both wheel openings
    # at either distance. Decimating the cut shell also ate the roof and wings.
    near = level=="far"
    stations = [TAIL_Y,-2.16,-1.785,-.35,.728,1.816,NOSE]
    if near:
        stations += [-2.26,-1.86,-.77,0,.33,.965,1.86,1.911]
    for axle in (-AXLE,AXLE):
        stations += [axle+dx for dx in (-.387,.387)]
        stations += [axle+.365*math.cos(a) for a in np.linspace(0,math.pi,11 if near else 7)]
    rows = []
    for y in sorted(stations):
        w,h = WIDTH(y),TOP(y)
        lo = .202+.14*max(0,abs(y)-1.4)
        offset = abs(abs(y)-AXLE)
        if offset<.366:
            lo = .31+(.39 if y>0 else .274)*math.sqrt(max(0,1-(offset/.365)**2))
        front = smooth(.7,1.82,y)
        crease = max(.626+.01*y,lo+.018)
        tuck = .075*(1-smooth(.22,.51,lo))
        half = [(w-.305,y,lo),(w-tuck,y,lo)]
        if near:
            half.append((w-.25*tuck,y,lo+(crease-lo)*.43))
        half.append((w,y,crease))
        if near:
            half.append((w-.016,y,h-.051))
        half.append((w-.065,y,h-.004))
        if near:
            half.append((.495-.1*front,y,h+.01-.025*front))
        half.append((0,y,h+.02-.068*front))
        rows.append(mirror_x(half))
    body = sheet(rows,PAINT,(0,0,-1))
    parts = [body]
    for row,s in [(rows[0],-1),(rows[-1],1)]:
        cap = make("ends",row,[list(range(len(row)))],PAINT)
        if cap.data.polygons[0].normal.y*s<0:
            cap.data.flip_normals()
        parts.append(cap)
    # A thin continuous roof with separate pillars follows the actual glass.
    roof = [(-1.188,1.338),(-.966,1.368),(-.411,1.382),(.08,1.375),(.304,1.342)]
    parts.append(sheet([[(u*(.769-.337*(z-.906)),y,z+.028*(1-u*u))
                         for u in np.linspace(-1,1,11 if near else 5)] for y,z in roof],PAINT,(0,0,-1)))
    for k in SIDES:
        def side(y,z):
            return (k*(.759-.337*(z-.906)-.045*max(0,-y-1.11)),y,z)
        for corners in [[(.779,.892),(.297,1.346),(.236,1.34),(.664,.903)],
                        [(-.242,.91),(-.255,1.378),(-.335,1.378),(-.328,.91)],
                        [(-1.175,.912),(-1.093,1.338),(-1.188,1.34),(-1.685,.932)]]:
            parts.append(sheet([[side(*corners[i]) for i in pair] for pair in [(0,3),(1,2)]],
                               PAINT,(-k,0,0)))
        parts.append(sheet([[side(y,z-d) for y,z in roof] for d in (0,.056)],PAINT,(-k,0,0)))
        parts.append(sheet([[side(y,z+d) for y,z in [(-1.57,.94),(-1.16,.9),(.768,.894)]]
                            for d in (0,.036)],PAINT,(-k,0,0)))
        for y,z,end,top in [(.772,.915,.296,1.334),(-1.648,.964,-1.174,1.331)]:
            parts.append(tube([side(y,z),side(end,top)],.03,PAINT,5))
        parts.append(sheet([[(k*x,-2.34,z) for x in (.46,.778)]
                            for z in (.52,.731)],TAIL,(0,1,0)))
        if near:
            parts.append(box((k*.664,-2.35,.687),(.199,.023,.09),AMBER))
            parts.append(box((k*.377,-2.433,.424),(.068,.063,.148),TRIM))
    parts.extend([box((0,2,.412),(1.651,.132,.093),CHROME),
                  box((0,-2.365,.424),(1.651,.136,.092),CHROME),
                  box((0,-2.334,.606),(.84,.018,.213),TRIM),
                  box((0,2.073,.339),(.466,.016,.115),TRIM)])
    return parts


def traffic_trim(level):
    trim = [sheet([[(k*x,1.943,z) for k in SIDES] for x,z in [(.344,.524),(.403,.738)]],
                  TRIM,(0,-1,0))]
    for z in (.576,.683):
        w = .338+.27*(z-.524)
        trim.append(sheet([[(k*w,1.951,z+h) for k in SIDES] for h in (0,.008)],CHROME,(0,-1,0)))
    for k in SIDES:
        trim.append(sheet([[(k*x,1.951,z) for x,z in row] for row in
                           [[(.378,.557),(.757,.59)],[(.413,.72),(.73,.766)]]],LAMP,(0,-1,0)))
        trim.append(sheet([[(k*x,1.949,z) for x,z in row] for row in
                           [[(.36,.485),(.745,.494)],[(.378,.528),(.759,.56)]]],AMBER,(0,-1,0)))
        if level=="far":
            trim.append(box((k*.377,2.076,.412),(.068,.063,.148),TRIM))
    return traffic_body(level)+trim


def interior(parts):
    parts += [box((0,.545,.764),(1.427,.346,.192),CABIN,.055),
              box((-.354,.395,.853),(.461,.201,.115),TRIM,.04),
              box((0,-.897,.471),(1.383,.505,.16),SEAT,.062),
              box((0,-1.126,.725),(1.378,.148,.446),SEAT,.055,rot=(.225,0,0)),
              box((0,-1.425,.92),(1.387,.448,.05),CABIN,.019)]
    for x in (-.351,.351):
        parts += [box((x,-.121,.426),(.574,.503,.133),SEAT,.052),
                  box((x,-.362,.701),(.555,.145,.594),SEAT,.063,rot=(.213,0,0)),
                  box((x,-.442,1.065),(.317,.128,.173),SEAT,.047)]
        for dx in (-.092,.092):
            parts.append(tube([(x+dx,-.428,z) for z in (.948,1.036)],.009,CHROME))
    parts += [tube([(-.351+.187*math.cos(a),.229+.081*math.sin(a),.815+.168*math.sin(a))
                    for a in np.linspace(0,math.tau,36,False)],.015,TRIM,8,True),
              box((-.351,.229,.815),(.363,.051,.052),TRIM,.017),
              tube([(-.351,.46,.704),(-.351,.229,.815)],.034,TRIM)]


def wheel():
    tire = [(-.071,.184),(-.083,.241),(-.079,.282),(-.07,.306),(-.051,.316),
            (-.033,.316),(-.03,.308),(-.026,.316),(.026,.316),(.03,.308),(.033,.316),
            (.051,.316),(.07,.306),(.079,.282),(.083,.241),(.071,.184)]
    rim = [(-.071,0),(-.071,.187),(.071,.191),(.076,.185),(.048,.173),
           (.038,.147),(.051,.127),(.072,.124),(.088,.103),(.094,.067),(.094,0)]
    objs = [lathe(tire[::-1],24,lambda i:TIRE),
            lathe(rim[::-1],24,lambda i: CHROME if i<4 or i==7 else RIM)]
    for a in np.linspace(0,math.tau,12,False):
        objs.append(box((.045,.149*math.cos(a),.149*math.sin(a)),(.012,.026,.043),TRIM,.005,1,rot=(a,0,0)))
    for o in objs:
        finish(o,32)
    return join("wheel",objs)


def build():
    parts,panes = [],[]
    body(parts)
    cabin(parts,panes)
    fascia(parts)
    interior(parts)
    for o in parts:
        if not o.data.polygons[0].use_smooth:
            finish(o,33)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("peugeot504",AXLE,RADIUS,.166,TRACK,.19,
             lambda p: True,lift=.016,far_only=traffic_trim),build)
