"""European Mk1 Ford Fiesta 1.1 L, before the 1981 facelift.
Build as described in carkit.py. Body axes are centred between the axles.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badges
from carkit import *

SIDES = (-1, 1)
AXLE, TRACK, RADIUS = 1.143, .661, .268
FRONT, BACK = 1.626, -1.719
WIDTH = Curve((BACK,.737),(-1.59,.763),(-1.2,.778),(-.32,.7835),
              (.79,.782),(1.38,.769),(1.57,.745),(FRONT,.715))
HEIGHT = Curve((BACK,.87),(-1.46,.878),(-.4,.861),(.61,.838),
               (.84,.815),(1.49,.738),(FRONT,.71))


def body(parts):
    # The shoulder continues over both arches. The sides tuck in below the
    # rubbing strip and the bonnet sits lower than the wing tops.
    vertices, faces = [], []
    for j,y in enumerate(np.linspace(BACK,FRONT,65)):
        h,w = HEIGHT(y),WIDTH(y)
        lo = .187+.164*max(0,abs(y)-1.04)
        crease = .647-.016*y
        crown = .018-.035*smooth(.87,1.63,y)
        half = [(0,lo),(w-.098,lo),(w-.064,lo+.018),(w-.038,lo+.074),
                (w-.012,.414),(w-.003,crease-.011),(w,crease),(w-.002,crease+.009),
                (w-.014,h-.055),(w-.022,h-.026),(w-.04,h-.009),(w-.063,h),
                (w-.102,h-.004),(w-.134,h-.008),(.466,h+crown*.45),
                (.26,h+crown*.86),(0,h+crown)]
        loop = half+[(-x,z) for x,z in reversed(half[1:-1])]
        n = len(loop)
        vertices.extend((x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                faces.append([a-n,b-n,b,a])
    faces.extend([list(range(n)),list(range(j*n,(j+1)*n))])
    hull = solid(make("shell",vertices,faces,PAINT))
    skin = Skin(hull)
    parts.append(hull)
    cuts = [prism([(-1.53,.655),(-.76,.309),(.554,.309),(.63,.98),(-1.53,.98)],"x",-.653,.653,CABIN)]
    trim = []
    for y,h in [(AXLE,.323),(-AXLE,.303)]:
        lip = [(y+.311*math.cos(a),.281+h*math.sin(a)**.86) for a in np.linspace(0,math.pi,31)]
        outline = [(y+.31,.10)]+lip+[(y-.31,.10)]
        cuts.extend(prism(outline,"x",s*.43,s*1,TRIM) for s in SIDES)
        trim.append(ribbon(skin,SIDE_R,lip,.025,PAINT,.004,crown=.006))
    cut_body(hull,cuts)
    trim.append(ribbon(skin,SIDE_R,[(.632,.833),(.671,.633),(.663,.321),(.632,.24),
                                    (-.478,.24),(-.515,.297),(-.536,.657),(-.534,.857)],.005,TRIM))
    trim.extend([box((.772,-.368,.761),(.018,.158,.046),TRIM,.008),
                 box((.787,-.368,.769),(.026,.135,.021),CHROME,.007),
                 turned([(0,.013),(.008,.012),(.009,0)],12,CHROME,(.778,-.42,.714),(1,0,0)),
                 ribbon(skin,SIDE_R,[(-.81,.226),(.811,.226)],.035,TRIM,.005)])
    for a,b in [(-1.644,-1.46),(-.827,.827),(1.458,1.552)]:
        trim.append(ribbon(skin,SIDE_R,[(a,.436),(b,.436)],.032,TRIM,.005,crown=.003))
    parts.extend(trim+mirrored(trim))
    parts.extend([turned([(0,.063),(.008,.06),(.015,.048),(.016,0)],28,TRIM,
                         (-.772,-.819,.72),(-1,0,.09)),
                  box((-.798,.469,.91),(.142,.042,.033),TRIM,.008),
                  box((-.867,.467,.962),(.146,.064,.11),TRIM,.017,3,rot=(0,0,.18)),
                  box((-.863,.435,.962),(.127,.008,.088),RIM,.004,rot=(0,0,.18))])
    for s in SIDES:
        parts.append(ribbon(skin,FROM_TOP,[(s*.592,1.624),(s*.634,1.41),(s*.667,.667)],.005,TRIM))
        parts.append(ribbon(skin,FROM_TOP,[(s*.427,1.572),(s*.478,.76)],.024,PAINT,.001,crown=.004))
        for i in range(10):
            x = s*(.08+i*.019)
            parts.append(ribbon(skin,FROM_TOP,[(x,.737),(x,.82)],.009,TRIM,.002))


def cabin(parts,panes):
    def side(y,z):
        return Vector((.711-.31*(z-.844)-.047*max(0,-y-1.11),y,z))

    def panel(poly,material):
        v,f,_ = fill(rounded(poly,.023,4),.065)
        o = make("panel",[side(*p) for p in v],f,material)
        if sum(p.normal.x*p.area for p in o.data.polygons)<0:
            o.data.flip_normals()
        return o

    frames,windows = [],[]
    # Fixed vent pane, door glass and large opening rear quarter light.
    for outline in [[(.572,.855),(.33,1.096),(.33,.86)],
                    [(.303,.86),(.303,1.124),(.151,1.256),(.044,1.281),(-.466,1.287),(-.473,.869)],
                    [(-.559,.87),(-.552,1.284),(-.994,1.27),(-1.351,.899),(-1.295,.889)]]:
        windows.append(panel(outline,GLASS))
        line = [side(*p) for p in rounded(outline,.032,5)]
        frames.append(tube(line,.015,TRIM,8,True))
    for outline in [[(.69,.82),(.199,1.296),(.139,1.251),(.56,.833)],
                    [(-.459,.846),(-.455,1.301),(-.564,1.308),(-.574,.85)],
                    [(-.966,1.292),(-1.162,1.297),(-1.672,.849),(-1.307,.867)],
                    [(.667,.818),(.603,.864),(-1.564,.899),(-1.664,.849)],
                    [(.21,1.268),(.166,1.32),(-.411,1.345),(-1.157,1.298),
                     (-1.108,1.25),(-.475,1.273),(.109,1.266)]]:
        obj = panel(outline,PAINT)
        thicken(obj,.024)
        frames.append(obj)
    frames.extend([tube([side(.317,.858),side(.317,1.129)],.014,TRIM),
                   tube([side(-.521,.858),side(-.514,1.317)],.003,TRIM),
                   tube([side(y,z) for y,z in [(.647,.848),(.171,1.294),(.055,1.313),
                         (-.464,1.325),(-1.122,1.298),(-1.616,.886)]],.008,CHROME)])
    parts.extend(frames+mirrored(frames))
    panes.extend(windows+mirrored(windows))
    us = np.linspace(-1,1,25)
    roofline = Curve((-1.152,1.298),(-.945,1.319),(-.411,1.332),(.036,1.322),(.186,1.302))
    roof = sheet([[(u*(side(y,roofline(y)).x+.011),y,roofline(y)+.028*(1-u*u))
                   for u in us] for y in np.linspace(-1.152,.186,24)],PAINT,(0,0,-1))
    thicken(roof,.034)
    parts.append(roof)
    for s,y0,y1,z0,z1 in [(1,.661,.176,.85,1.294),(-1,-1.633,-1.141,.886,1.291)]:
        def screen(u,t):
            z = z0+(z1-z0)*t
            y = y0+(y1-y0)*t
            return Vector((u*(side(y,z).x-(.024 if s>0 else .058)),y+s*.044*(1-u*u)*(1-t),
                           z+.025*(1-u*u)*t))
        panes.append(sheet([[screen(u,t) for u in us] for t in np.linspace(0,1,6)],GLASS,(0,-s,0)))
        for t in (0,1):
            parts.append(tube([screen(u,t) for u in us],.018,TRIM))
        for u in SIDES:
            edge = [screen(u,t) for t in np.linspace(0,1,9)]
            pillar = [p+Vector((u*.032,0,-.011)) for p in edge]
            pillar[0] += Vector((0,s*.019,-.028))
            pillar[-1] += Vector((0,-s*.014,.008))
            parts.append(tube(pillar,.035,PAINT,12))
            parts.append(tube(edge,.015,TRIM))
        for u in ((-.46,.425) if s>0 else (0,)):
            parts.append(tube([screen(u+v,.082+.073*v)+Vector((0,s*.012,0))
                               for v in np.linspace(-.371,.371,10)],.008,TRIM))
            parts.append(tube([screen(u+.24,0),screen(u,.082)+Vector((0,s*.01,0))],.005,TRIM))


def oval(parts,x,y,z,s):
    parts.extend(badges.ford(badges.Place((x,y-s*.012,z),(0,s,0)),.138,.013))


def ends(parts):
    for s,y,z in [(1,1.681,.387),(-1,-1.774,.377)]:
        parts.append(box((0,y,z),(1.528,.098,.099),CHROME,.036,4))
        parts.append(box((0,y+s*.049,z),(1.478,.012,.046),TRIM,.005))
        for k in SIDES:
            parts.extend([box((k*.734,y-s*.099,z),(.076,.263,.102),TRIM,.027,3),
                          box((k*.734,y-s*.195,z),(.06,.099,.085),TRIM,.016)])
    parts.append(box((0,1.633,.566),(1.423,.04,.235),TRIM,.018))
    for z in np.linspace(.476,.653,5):
        parts.append(box((0,1.663,z),(.828,.032,.016),TRIM,.006))
    for x in (-.326,-.162,.162,.326):
        parts.append(box((x,1.656,.565),(.008,.015,.201),TRIM,.003))
    oval(parts,0,1.693,.565,1)
    for s in SIDES:
        parts.extend([box((s*.566,1.657,.588),(.252,.039,.159),HEAD,.015,3),
                      box((s*.568,1.656,.474),(.234,.035,.047),AMBER,.009),
                      box((s*.649,-1.729,.625),(.151,.046,.342),TRIM,.022,4),
                      box((s*.649,-1.748,.691),(.129,.034,.185),TAIL,.012),
                      box((s*.649,-1.748,.529),(.129,.034,.115),AMBER,.012)])
        for x in np.linspace(.461,.67,10):
            parts.append(box((s*x,1.677,.588),(.002,.003,.126),RIM))
        for z in (.654,.726):
            parts.append(box((s*.649,-1.766,z),(.128,.003,.004),TRIM))
        parts.append(tube([(s*.553,-1.721,.462),(s*.556,-1.721,.79),(s*.612,-1.72,.87)],.004,TRIM))
    parts.extend([box((0,-1.723,.625),(.552,.012,.17),TRIM,.005),
                  box((0,-1.733,.793),(.143,.04,.028),TRIM,.009),
                  box((0,-1.727,.478),(.19,.035,.058),REFLECTOR,.007),
                  box((-.419,-1.723,.773),(.178,.019,.046),TRIM,.007),
                  badges.word(badges.Place((-.419,-1.7325,.773),(0,-1,0)),"Fiesta 1.1 L",.021,PLATE,.150,-.002,.001),
                  tube([(-.457,-1.444,.209),(-.457,-1.806,.186)],.021,TRIM,14)])
    oval(parts,.429,-1.735,.777,-1)
    for y,z,s in [(1.674,.301,1),(-1.741,.625,-1)]:
        parts.extend([box((0,y,z),(.448,.016,.105),PLATE,.006),
                      box((0,y+s*.008,z),(.435,.004,.094),TRIM,.002),
                      lettering("2915 PH 75",(0,y+s*.011,z),s<0,PLATE,.077)])


def interior(parts):
    parts.extend([box((0,.477,.724),(1.315,.286,.187),CABIN,.04),
                  box((-.322,.368,.798),(.376,.187,.116),TRIM,.036),
                  box((0,-.743,.435),(1.29,.408,.147),SEAT,.051),
                  box((0,-.926,.662),(1.271,.131,.412),SEAT,.047,rot=(.18,0,0)),
                  box((0,-1.318,.847),(1.298,.611,.041),CABIN,.018)])
    for x in (-.322,.322):
        parts += [box((x,-.078,.402),(.51,.452,.122),SEAT,.049),
                  box((x,-.312,.664),(.493,.134,.562),SEAT,.053,rot=(.205,0,0)),
                  box((x,-.382,1.022),(.284,.112,.166),SEAT,.036)]
        for dx in (-.081,.081):
            parts.append(tube([(x+dx,-.368,z) for z in (.901,1.009)],.008,CHROME))
        for i in range(6):
            parts.append(box((x,-.208-i*.015,.49+i*.073),(.361,.041,.067),SEAT,.017))
    parts += [tube([(-.322+.169*math.cos(a),.21+.068*math.sin(a),.781+.155*math.sin(a))
                    for a in np.linspace(0,math.tau,32,False)],.014,TRIM,8,True),
              box((-.322,.21,.781),(.327,.053,.048),TRIM,.016),
              tube([(-.322,.42,.702),(-.322,.21,.781)],.032,TRIM)]


def wheel():
    tire = [(-.055,.158),(-.071,.211),(-.067,.247),(-.05,.268),
            (-.026,.268),(-.022,.262),(-.018,.268),(.018,.268),(.022,.262),
            (.026,.268),(.05,.268),(.067,.247),(.071,.211),(.055,.158)]
    rim = [(-.055,0),(-.055,.16),(.055,.165),(.06,.157),(.04,.143),
           (.032,.123),(.046,.097),(.049,.072),(.058,.046),(.065,.04),(.065,0)]
    objs = [lathe(tire[::-1],24,lambda i:TIRE),
            lathe(rim[::-1],24,lambda i: TRIM if i<2 else CHROME if i==7 else RIM)]
    for a in np.linspace(0,math.tau,12,False):
        objs.append(box((.04,.121*math.cos(a),.121*math.sin(a)),(.011,.026,.041),TRIM,.005,1,rot=(a,0,0)))
    for a in np.linspace(0,math.tau,4,False):
        objs.append(turned([(0,.011),(.009,.011),(.011,0)],6,CHROME,
                           (.052,.059*math.cos(a),.059*math.sin(a)),(1,0,0)))
    for o in objs:
        finish(o,32)
    return join("wheel",objs)


def plain_ends(level):
    """Lamps, grille and bumpers for the light versions, whose boxes the simplification leaves in tatters."""
    out = [box((0,1.650,.566),(1.43,.05,.235),TRIM),box((0,1.690,.387),(1.53,.10,.095),CHROME),
           box((0,-1.784,.377),(1.53,.10,.095),CHROME),box((0,-1.735,.625),(.55,.03,.17),TRIM)]
    for s in SIDES:
        out += [box((s*.566,1.668,.588),(.252,.04,.159),HEAD),box((s*.568,1.668,.474),(.234,.04,.047),AMBER),
                box((s*.649,-1.750,.691),(.135,.05,.19),TAIL),box((s*.649,-1.750,.529),(.135,.05,.12),AMBER)]
    return out


def build():
    parts,panes = [],[]
    body(parts)
    cabin(parts,panes)
    ends(parts)
    interior(parts)
    for o in parts:
        finish(o,32)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("fiesta",AXLE,RADIUS,.142,TRACK,.163,
             lambda p: abs(p.x)<.64 and -1.51<p.y<.586 and p.z<1.225,lift=.016,far_only=plain_ends),build)
