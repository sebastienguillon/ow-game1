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
            (-1.28,.914),(.734,.906),(1.18,.874),(1.83,.792),(NOSE,.781))


def body(parts):
    # The boot falls sharply away from the raised shoulders at the C-pillars.
    verts, faces = [], []
    for j,y in enumerate(np.linspace(TAIL_Y,NOSE,73)):
        w,h = WIDTH(y),TOP(y)
        lo = .202+.14*max(0,abs(y)-1.4)
        crown = .02-.048*smooth(1.38,1.94,y)
        crease = .626+.01*y
        half = [(0,lo),(w-.106,lo),(w-.067,lo+.021),(w-.042,lo+.077),
                (w-.012,.468),(w-.003,crease-.023),(w,crease),(w-.003,crease+.008),
                (w-.013,h-.102),(w-.02,h-.067),(w-.034,h-.033),(w-.059,h-.009),
                (w-.097,h),(w-.143,h-.004),(w-.158,h-.005),(w-.185,h-.002),
                (.443,h+crown*.54),(.222,h+crown*.89),(0,h+crown)]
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
    for s in SIDES:
        parts.append(ribbon(skin,FROM_TOP,[(s*.617,1.935),(s*.672,1.672),(s*.685,.771)],.006,TRIM))
        parts.append(ribbon(skin,FROM_TOP,[(s*.681,-1.672),(s*.642,-2.305)],.005,TRIM))


def cabin(parts,panes):
    def side(y,z):
        return Vector((.756-.337*(z-.906)-.045*max(0,-y-1.11),y,z))

    def panel(poly,material):
        v,f,_ = fill(rounded(poly,.018,4),.065)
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
        panes.append(sheet([[screen(u,t) for u in us] for t in np.linspace(0,1,6)],GLASS,(0,-s,0)))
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


def fascia(parts):
    for s,y,z in [(1,1.995,.454),(-1,-2.365,.424)]:
        parts.append(box((0,y,z),(1.652,.13,.115),CHROME,.044,4))
        parts.append(box((0,y+s*.061,z), (1.576,.008,.032),TRIM,.003))
        for k in SIDES:
            parts.extend([box((k*.782,y-s*.136,z),(.089,.324,.113),CHROME,.04,4),
                          box((k*.516,y+s*.041,z),(.062,.048,.161),TRIM,.021)])
    grille = rounded([(-.407,.739),(.407,.739),(.358,.528),(-.358,.528)],.018)
    parts.append(prism(grille,"y",1.922,1.955,TRIM))
    parts.append(tube([(x,1.96,z) for x,z in grille],.008,CHROME,8,True))
    for i,z in enumerate(np.linspace(.548,.718,9)):
        bright = i in (2,6)
        parts.append(box((0,1.965,z),(.7+.43*(z-.526),.018,.009),CHROME if bright else TRIM,.004))
    # Small standing lion in relief over the slats.
    crest = [(-.053,.706),(-.021,.72),(.013,.709),(.011,.681),(.037,.651),
             (.025,.62),(.048,.568),(.013,.568),(.007,.596),(-.007,.608),
             (-.033,.563),(-.057,.565),(-.03,.601),(-.02,.64),(-.055,.623),
             (-.056,.637),(-.019,.661),(-.059,.674),(-.059,.687),(-.018,.68),
             (-.016,.698),(-.046,.695)]
    parts.extend([box((0,1.977,.638),(.132,.017,.19),TRIM,.008),
                  prism(crest,"y",1.984,1.992,CHROME),
                  tube([(.027,1.989,.63),(.051,1.989,.651),(.044,1.989,.695),(.055,1.989,.709)],.005,CHROME)])
    detail = []
    for shape,m in [([(.413,.727),(.742,.769),(.761,.606),(.388,.573)],HEAD),
                    ([(.401,.56),(.738,.593),(.738,.523),(.398,.523)],AMBER)]:
        line = rounded(shape,.022)
        detail.extend([prism(line,"y",1.915,1.958,m),
                       tube([(x,1.959,z) for x,z in line],.01,CHROME,8,True)])
    detail.append(box((.481,1.96,.542),(.153,.008,.035),REFLECTOR,.003))
    for x in np.linspace(.442,.724,13):
        detail.append(box((x,1.959,.651+.109*(x-.442)),(.002,.003,.121),RIM))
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
    for y,z,s in [(1.985,.34,1),(-2.324,.602,-1)]:
        parts.extend([box((0,y,z),(.468,.017,.114),TRIM,.006),
                      lettering("4271 FP 75",(0,y+s*.01,z),s<0,PLATE,.081)])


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
        finish(o,33)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("peugeot504",AXLE,RADIUS,.166,TRACK,.19,
             lambda p: abs(p.x)<.693 and -1.32<p.y<.674 and p.z<1.253,lift=.016),build)
