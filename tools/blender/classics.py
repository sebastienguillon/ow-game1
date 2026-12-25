"""European traffic for 1984. Run with Blender as in carkit.py.
Exports all seven by default. Pass --only w123,j7 to select models.
"""
import os
import sys
from dataclasses import dataclass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *

SIDES = (-1, 1)


@dataclass
class Shape:
    name: str
    length: float
    width: float
    height: float
    base: float
    track: float
    radius: float
    offset: float    # extra length behind the axle midpoint
    belt: float
    nose: float
    tail: float
    # Longitudinal stations of screen foot, roof ends, backlight foot and door post
    cab: tuple
    seat: tuple
    plate: str

    def __post_init__(self):
        self.w = self.width/2
        self.f = self.length/2 - self.offset - .113
        self.b = -self.length/2 - self.offset + .113
        self.axle = self.base/2


CARS = [
    Shape("w123",4.725,1.786,1.438,2.795,1.446,.321,.122,.956,.829,.924,
          (.907,.353,-1.136,-1.717,-.186),(.361,.495,-.068),"6842 JZ 75"),
    Shape("j7",4.74,2,2.35,2.5,1.6,.348,.11,1.29,1.29,1.29,
          (2.12,1.94,-2.31,-2.31,.72),(.507,1.012,1.198),"1639 FG 93"),
    Shape("renault5",3.521,1.525,1.4,2.419,1.283,.279,.032,.87,.698,.884,
          (.617,.125,-1.221,-1.614,-.51),(.311,.468,-.095),"5623 NB 75"),
    Shape("renault9",4.063,1.65,1.405,2.477,1.368,.29,.089,.908,.767,.936,
          (.788,.227,-1.003,-1.485,-.204),(.339,.469,-.084),"8512 RD 92"),
    Shape("renault11",3.973,1.66,1.4,2.483,1.368,.29,.044,.908,.763,.954,
          (.788,.227,-1.135,-1.858,-.204),(.339,.469,-.084),"2709 RS 75"),
    Shape("saab99",4.53,1.69,1.43,2.473,1.397,.312,.106,.931,.766,.836,
          (.713,.302,-.943,-1.637,-.544),(.35,.47,-.124),"4552 LV 78"),
    Shape("golf1",3.705,1.61,1.41,2.4,1.368,.285,.022,.871,.752,.906,
          (.666,.203,-1.277,-1.727,-.522),(.328,.458,-.079),"7436 KL 75"),
]


def shell(c, parts):
    w,f,b = c.w,c.f,c.b
    van = c.name=="j7"
    rounded_side = c.name in ("saab99","renault5","w123")
    front,_,_,rear,post = c.cab
    top = Curve((b,c.tail),(rear+.09,c.belt),(front-.07,c.belt),(f,c.nose))
    verts,faces = [],[]
    for j,y in enumerate(np.linspace(b,f,65)):
        h = top(y)
        taper = smooth(f-.41,f,y)+smooth(b+.43,b,y)
        x = w - (.028 if van else .049)*taper
        bottom = (.265 if van else .199)+.071*taper
        crease = h*.749 if van else .607
        r = .064 if rounded_side else .03
        crown = .038 if c.name=="saab99" else .019
        half = [(0,bottom),(x-.087,bottom),(x-.046,bottom+.033),(x-.013,bottom+.157),
                (x,crease-.009),(x,crease),(x-.004,crease+.009),
                (x-.012,h-r*1.6),(x-.024,h-r*.61),(x-r-.017,h-.005),
                (x-.107,h),(x-.131,h-.004),(.5,h+.006),(.28,h+crown*.8),(0,h+crown)]
        loop = half+[(-u,z) for u,z in half[-2:0:-1]]
        n = len(loop)
        verts.extend((u,y,z) for u,z in loop)
        if j:
            for i in range(n):
                a,d = j*n+i,j*n+(i+1)%n
                faces.append([a-n,d-n,d,a])
    faces.extend([list(range(n)),list(range(j*n,(j+1)*n))])
    hull = solid(make("shell",verts,faces,PAINT))
    skin = Skin(hull)
    parts.append(hull)
    cuts = []
    if not van:
        cuts.append(prism([(max(-1.22,rear+.05),.745),(-.74,.34),(.51,.34),(front-.03,1.21),(-1.22,1.21)],
                          "x",.12-w,w-.12,CABIN))
    else:
        cuts.append(prism([(.702,.819),(1.786,.819),(1.83,1.505),(.702,1.505)],"x",-.883,.883,CABIN))
    detail = []
    for y in (c.axle,-c.axle):
        skirt = y<0 and c.name=="renault5"
        r = c.radius+.049
        power = .41 if skirt or c.name=="renault9" else 1
        lip = [(y+r*math.cos(a),c.radius+(.156 if skirt else r+.019)*math.sin(a)**power)
               for a in np.linspace(0,math.pi,31)]
        profile = [(y+r,.12)]+lip+[(y-r,.12)]
        for s in SIDES:
            cuts.append(prism(profile,"x",s*(w-.326),s*1.16,TRIM))
            if skirt:
                cuts.append(prism([(y-r,.17),(y+r,.17),(y+r,.658),(y-r,.658)],"x",s*.47,s*.718,TRIM))
        detail.append(ribbon(skin,SIDE_R,lip,.027,PAINT,.002,crown=.006))
    cut(hull,cuts)
    if not van:
        doors = [front-.015,post]
        if c.name in ("w123","renault9","renault11"):
            doors.append(-c.axle+.129)
        for i,y in enumerate(doors):
            end = max(-c.axle+c.radius+.076,y+.031)
            detail.append(ribbon(skin,SIDE_R,[(y,c.belt-.003),(y,.672),(end,.507),(end,.247)],.005,TRIM))
            if i:
                detail.append(box((w-.009,y+.119,c.belt-.105),(.027,.15,.043),TRIM,.009))
                if c.name!="renault5":
                    detail.append(box((w+.007,y+.119,c.belt-.098),(.019,.134,.019),
                                      CHROME if c.name in ("w123","saab99") else TRIM,.005))
        detail.append(ribbon(skin,SIDE_R,[(-c.axle+r,.239),(c.axle-r,.239)],.029,TRIM,.005))
        for a,d in [(b+.02,-c.axle-r),(-c.axle+r,c.axle-r),(c.axle+r,f-.02)]:
            if d-a<.025:
                continue
            z = .54 if c.name=="w123" else .437
            line = [(a,z),(d,z)]
            detail.append(ribbon(skin,SIDE_R,line,.108 if c.name=="renault11" else .037,TRIM,.006,crown=.003))
            if c.name in ("w123","saab99","golf1"):
                detail.append(ribbon(skin,SIDE_R,[(a,z+.012),(d,z+.012)],.007,CHROME,.011))
        for s in SIDES:
            parts.append(ribbon(skin,FROM_TOP,[(s*(w-.166),f-.003),(s*(w-.129),f-.35),
                                               (s*(w-.116),front+.021)],.005,TRIM))
            if rear-b>.34:
                parts.append(ribbon(skin,FROM_TOP,[(s*(w-.148),b+.002),(s*(w-.119),rear-.01)],.005,TRIM))
    parts.extend(detail+mirrored(detail))


def cabin(c, parts, panes):
    w,z,h = c.w,c.belt,c.height-.077
    a,p,q,b,m = c.cab
    benz = c.name=="w123"
    saab = c.name=="saab99"
    chrome = benz or saab
    rake = .385 if saab else .315
    def side(y,v):
        return Vector((w-.069-rake*(v-z)-.073*max(0,-y-1.128),y,v))

    lights = [[(a-.096,z+.018),(p-.046,h-.024),(p-.159,h),(m+.032,h),(m+.03,z+.018)]]
    if c.name in ("w123","renault9","renault11"):
        split = q+.174
        lights += [[(m-.032,z+.018),(m-.042,h),(split,h-.014),(split-.105,z+.023)],
                   [(split-.138,z+.024),(split-.036,h-.018),(q-.041,h-.054),(b+.242,z+.034)]]
    else:
        lights.append([(m-.046,z+.02),(m-.052,h),(q+.108,h-.019),(b+.232,z+.047),(b+.275,z+.023)])
    # Cut the glass openings from a single sloped panel, keeping the pillars
    # and the gutters continuous between doors.
    outline = [(a+.026,z-.024),(p+.02,h+.037),(q-.019,h+.032),(b-.025,z-.018)]
    panel = prism(outline,"x",0,.028,PAINT)
    holes = [rounded(line,.056 if saab else .032,5) for line in lights]
    cut(panel,[prism(o,"x",-.1,.1,TRIM) for o in holes])
    for v in panel.data.vertices:
        v.co.x += side(v.co.y,v.co.z).x-.028
    panel.data.update()
    trim, glass = [panel],[]
    for poly in holes:
        v,f,_ = fill(poly,.079)
        o = make("window",[side(*pt) for pt in v],f,GLASS)
        if sum(face.normal.x*face.area for face in o.data.polygons)<0:
            o.data.flip_normals()
        glass.append(o)
        path = [side(*pt) for pt in poly]
        trim.append(tube(path,.015,TRIM,8,True))
        if chrome:
            trim.append(tube([pt+Vector((.013,0,0)) for pt in path],.006,CHROME,6,True))
    if c.name in ("golf1","w123"):
        trim.append(tube([side(a-.32,z+.019),side(a-.32,z+.21)],.012,TRIM))
    if saab or c.name=="renault5":
        for i in range(5):
            y = b+.153+i*.023
            trim.append(tube([side(y,z+.061)+Vector((.006,0,0)),
                              side(y+.105,z+.194)+Vector((.006,0,0))],.006,TRIM))
    trim.append(tube([side(a,z),side(p,h+.026),side(q,h+.026),side(b,z)],.009,CHROME if chrome else TRIM))
    trim.extend([box((w+.007,a-.18,z+.056),(.149,.036,.027),TRIM,.007),
                 box((w+.08,a-.181,z+.091),(.15,.064,.1),CHROME if benz else TRIM,.017,rot=(0,0,-.17)),
                 box((w+.076,a-.214,z+.091),(.13,.009,.08),RIM,.004,rot=(0,0,-.17))])
    parts.extend(trim+mirrored(trim))
    panes.extend(glass+mirrored(glass))
    us = np.linspace(-1,1,23)
    rows = []
    for t in np.linspace(0,1,22):
        y = p+(q-p)*t
        rise = math.sin(math.pi*t)
        rows.append([(u*(side(y,h+.022).x+.009),y,h+.029+.022*rise+.026*(1-u*u)) for u in us])
    roof = sheet(rows,PAINT,(0,0,-1))
    thicken(roof,.029)
    parts.append(roof)
    for s,foot,eave in [(1,a,p),(-1,b,q)]:
        def screen(u,t):
            y = foot+(eave-foot)*t
            v = (max(z,c.tail if s<0 else z)+.015)*(1-t)+(h+.026)*t
            bend = .17 if saab and s>0 else .057
            return Vector((u*(side(y,v).x-.017),y+s*bend*(1-u*u)*(1-.9*t),v+(.026*t+.02*(1-t))*(1-u*u)))
        panes.append(sheet([[screen(u,t) for u in us] for t in np.linspace(0,1,6)],GLASS,(0,-s,0)))
        for t in (0,1):
            path = [screen(u,t) for u in us]
            parts.append(tube(path,.019,TRIM))
            if chrome:
                parts.append(tube([v+Vector((0,s*.016,.008)) for v in path],.005,CHROME))
        for u in SIDES:
            parts.append(tube([screen(u,t) for t in np.linspace(0,1,10)],.024,PAINT))
        if s==1 or c.name in ("renault11","golf1","renault5"):
            for u in ((-.46,.42) if s==1 else (0,)):
                parts.append(tube([screen(u+v,.082+.076*v)+Vector((0,s*.012,0))
                                   for v in np.linspace(-.371,.371,11)],.008,TRIM))
                parts.append(tube([screen(u+.24,0),screen(u,.082)+Vector((0,s*.01,0))],.005,TRIM))


def van(c,parts,panes):
    f,b = c.f,c.b
    # Corrugated cargo body, sliding cab doors and split rear doors.
    parts.extend([box((0,(b+.686)/2,1.744),(1.975,.686-b,1.033),PAINT,.065,4),
                  box((0,(b+f-.19)/2,2.25),(1.979,f-b-.19,.158),ENAMEL,.078,6),
                  box((0,(b+f-.158)/2,2.185),(2,f-b-.158,.038),RIM,.018)])
    # Crown the roof across the cab and along the cargo bay.
    roof = parts[-2]
    bm = bmesh.new()
    bm.from_mesh(roof.data)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>1.5],cuts=7,use_grid_fill=True)
    for v in bm.verts:
        x,y,z = v.co
        v.co.z += .017*(1-x*x)*(1-((y+.205)/2.17)**2)
    bm.to_mesh(roof.data)
    bm.free()
    for x in np.linspace(-.81,.81,10):
        parts.append(box((x,-.21,2.334),(.059,3.98,.031),ENAMEL,.014))
    for s in SIDES:
        for z in np.linspace(.746,1.197,9):
            parts.append(box((s*.986,(b+.51)/2,z),(.031,.4-b,.029),PAINT,.013))
        for y in (-1.516,-.145):
            parts.append(box((s*.985,y,1.725),(.026,1.222,.68),PAINT,.013))
            parts.append(box((s*.998,y,1.725),(.014,1.184,.639),ENAMEL,.006))
        parts += [box((s*.976,1.301,2.111),(.062,1.325,.157),PAINT,.024),
                  box((s*.983,.697,1.691),(.056,.118,.838),PAINT,.017),
                  box((s*.98,1.11,1.683),(.046,.044,.819),TRIM,.008),
                  box((s*.99,.716,1.14),(.034,.046,.179),TRIM,.012),
                  box((s*.979,.317,1.346),(.045,1.38,.034),RIM,.012),
                  tube([(s*.943,f-.017,1.257),(s*.941,f-.195,2.139)],.059,PAINT),
                  tube([(s*.978,1.814,1.341),(s*1.173,1.736,1.577)],.013,TRIM),
                  box((s*1.164,1.736,1.653),(.135,.059,.239),TRIM,.022),
                  box((s*1.164,1.706,1.653),(.11,.008,.214),RIM,.004)]
        line = [(s*.965,y,z) for y,z in rounded([(.734,1.291),(.734,2.045),(f-.209,2.045),(f-.051,1.291)],.042)]
        panes.append(make("side",line,[list(range(len(line)))[::-s]],GLASS))
        parts.append(tube(line,.022,TRIM,8,True))
        parts.append(tube([(s*.997,.637,.397),(s*.997,.637,1.283)],.006,TRIM))
        parts.append(box((s*.446,b-.008,1.713),(.804,.014,.664),TRIM,.007))
        panes.append(box((s*.446,b-.021,1.713),(.753,.013,.608),GLASS,.006))
    parts.extend([box((0,b-.019,1.306),(.009,.015,1.712),TRIM),
                  box((0,b-.016,.775),(1.804,.013,.013),TRIM),
                  box((0,f-.223,2.121),(1.896,.095,.139),PAINT,.041)])
    def screen(u,t):
        return Vector((u*.931,f-.009-.171*t+.036*(1-u*u),1.294+.779*t))
    panes.append(sheet([[screen(u,t) for u in np.linspace(-1,1,25)] for t in (0,1)],GLASS,(0,-1,0)))
    for t in (0,1):
        parts.append(tube([screen(u,t) for u in np.linspace(-1,1,25)],.026,TRIM))
    for s in SIDES:
        parts.append(tube([screen(s*.5+u,.1+u*.104)+Vector((0,.012,0)) for u in np.linspace(-.35,.35,9)],.012,TRIM))


def inside(c,parts):
    x,z,y = c.seat
    van_body = c.name=="j7"
    if not van_body:
        parts += [box((0,-.8,z),((c.w-.1)*2,.487,.157),SEAT,.062),
                  box((0,-1.022,z+.223),((c.w-.1)*2,.14,.437),SEAT,.053,rot=(.221,0,0)),
                  box((0,-1.245,c.belt-.043),((c.w-.1)*2,.42,.045),CABIN,.019)]
    parts.append(box((0,y+.582,c.belt-.135),((c.w-.09)*2,.32,.201),CABIN,.053))
    for k in (-x,x):
        parts += [box((k,y,z-.028),(.516,.467,.126),SEAT,.053),
                  box((k,y-.245,z+.245),(.504,.147,.552),SEAT,.052,rot=(.205,0,0)),
                  box((k,y-.309,z+.564),(.289,.115,.156),SEAT,.039)]
        for dx in (-.08,.08):
            parts.append(tube([(k+dx,y-.301,z+v) for v in (.435,.56)],.009,CHROME))
    parts.extend([tube([(-x+.173*math.cos(a),y+.303+.071*math.sin(a),z+.34+.159*math.sin(a))
                        for a in np.linspace(0,math.tau,28,False)],.016,TRIM,8,True),
                  box((-x,y+.303,z+.34),(.335,.053,.048),TRIM,.016),
                  tube([(-x,y+.54,z+.249),(-x,y+.303,z+.34)],.036,TRIM)])


def face(c,parts):
    name,w,f,b = c.name,c.w,c.f,c.b
    benz,van_body,r5,r9,r11,saab,golf = [name==k for k in ("w123","j7","renault5","renault9","renault11","saab99","golf1")]
    chrome = benz or van_body
    z = .912 if van_body else c.nose-.14
    def bar(x,y,h,width,depth,height,mat,r=.006):
        parts.append(box((x,y,h),(width,depth,height),mat,r))
    def ring(x,y,h,r,mat):
        parts.append(tube([(x+r*math.cos(a),y,h+r*math.sin(a)) for a in np.linspace(0,math.tau,32,False)],.006,mat,7,True))
    def lens(x,h,r):
        parts.append(turned([(0,r),(.028,r),(.033,r*.94),(.043,0)],28,LAMP,(x,f+.041,h),(0,1,0)))
        ring(x,f+.074,h,r,CHROME)
    for s,y in [(1,f),(-1,b)]:
        level = .482 if van_body else .442 if benz else .387
        depth = .205 if r5 else .104 if chrome else .146
        bar(0,y+s*.049,level,2*w-.031,.128,depth,CHROME if chrome else TRIM,.041)
        if chrome or saab:
            bar(0,y+s*.109,level,2*w-.105,.008,.044 if chrome else .013,TRIM if chrome else CHROME,.003)
        for k in SIDES:
            bar(k*(w-.045),y-s*.105,level,.094,.36,depth,TRIM,.026)
        if r5:
            for dh in (-.057,-.026,.005):
                bar(0,y+s*.112,level+dh,1.361,.007,.008,CABIN,.003)
    grille = .615 if benz else .902 if van_body else 1.12 if r5 else 2*w-.119
    gh = .422 if van_body else .318 if benz else .105 if r5 else .211
    bar(0,f+.011,z,grille,.052,gh,TRIM,.024)
    for i in range(9 if van_body else 6):
        h = z+gh*((i+.5)/(9 if van_body else 6)-.5)
        bar(0,f+.046,h,grille-.038,.02,.012,CHROME if benz or van_body else TRIM,.004)
    if benz:
        outline = rounded([(-.314,z-.165),(.314,z-.165),(.314,z+.182),(-.314,z+.182)],.036)
        parts.append(tube([(x,f+.062,h) for x,h in outline],.018,CHROME,10,True))
        bar(0,f+.067,z,.015,.017,.336,CHROME)
        ring(0,f+.042,z+.233,.047,CHROME)
        for a in np.linspace(0,math.tau,3,False):
            parts.append(tube([(0,f+.042,z+.233),(.047*math.sin(a),f+.042,z+.233+.047*math.cos(a))],.005,CHROME))
    elif golf:
        ring(0,f+.072,z,.067,CHROME)
        for h in (.014,-.017):
            span = .056 if h<0 else .03
            parts.append(tube([(-span,f+.074,z+.045),(0,f+.074,z+h-.034),(span,f+.074,z+.045)],.006,CHROME))
    elif van_body:
        parts.append(lettering("P E U G E O T",(0,f+.024,1.202),False,CHROME,.066))
    elif saab:
        bar(0,f+.058,z,.198,.016,.079,TRIM)
        parts.append(lettering("SAAB",(0,f+.069,z),False,PLATE,.059))
    else:
        parts.append(tube([(0,f+.069,z+.056),(.041,f+.069,z),(0,f+.069,z-.056),(-.041,f+.069,z)],.009,CHROME,8,True))
    for s in SIDES:
        if benz:
            bar(s*.547,f+.026,z,.422,.046,.225,RIM)
            lens(s*.626,z,.096)
            lens(s*.431,z,.074)
        elif van_body or golf:
            lens(s*(.718 if van_body else .548),z,.111 if van_body else .096)
        elif r11:
            for x in (.384,.618):
                bar(s*x,f+.056,z,.213,.045,.147,HEAD,.013)
        else:
            bar(s*(w-.267 if not r5 else .545),f+.046,z,.298 if not r5 else .243,.058,.167,HEAD,.016)
        if golf or r11:
            bar(s*.544,f+.108,.395,.168,.017,.055,AMBER)
        elif van_body:
            bar(s*.875,f+.029,z,.068,.071,.104,AMBER)
        elif r5:
            bar(s*.539,f+.115,.434,.172,.009,.048,AMBER,.004)
        else:
            bar(s*(w-.092),f+.013,z,.107,.099,.203,AMBER,.016)
            if saab:
                bar(s*(w-.092),f+.059,z-.052,.103,.015,.084,REFLECTOR)
    plate_z = .635 if van_body else .322 if r5 else .38
    plate_y = f+.077 if van_body else f+.121
    parts.extend(number_plate(Vector((0,plate_y,plate_z)),False,TRIM,PLATE,label=c.plate))
    rz = .921 if van_body else c.tail-(.25 if r5 else .204)
    bar(0,b-.008,rz,.561,.018,.16,TRIM if not benz else PAINT)
    parts.extend(number_plate(Vector((0,b-.029,rz)),True,TRIM,PLATE,label=c.plate))
    for s in SIDES:
        if r5 or van_body:
            x = s*(w-.103)
            bar(x,b-.019,rz,.138,.061,.354,TRIM,.019)
            for dh,m in [(.109,AMBER),(0,TAIL),(-.111,REFLECTOR)]:
                bar(x,b-.047,rz+dh,.115,.035,.097,m)
            if r5:
                for i in range(6):
                    bar(x,b-.008,rz+.183+.009*i,.122,.027,.005,TRIM,.002)
        else:
            x = w-.272
            bar(s*x,b-.016,rz,.442,.048,.207,TRIM,.014)
            bar(s*x,b-.043,rz-.043,.421,.028,.092,TAIL)
            for dx,m in [(-.139,REFLECTOR),(0,TAIL),(.139,AMBER)]:
                bar(s*(x+dx),b-.043,rz+.049,.134,.028,.081,m)
            if benz:
                for i in range(7):
                    bar(s*x,b-.058,rz-.081+i*.027,.414,.005,.005,TRIM,.002)
    if r9:
        for s in SIDES:
            bar(s*(w-.271),b-.059,rz+.049,.408,.006,.078,AMBER,.002)
    if r11:
        bar(0,b-.025,c.tail-.048,1.46,.079,.047,TRIM,.017)
    if not van_body:
        parts.append(lettering({"w123":"230 E","saab99":"SAAB 99","golf1":"GOLF CL",
                                "renault5":"RENAULT 5","renault9":"RENAULT 9","renault11":"RENAULT 11"}[name],
                               (-.433,b-.006,c.tail-.059),True,CHROME,.043))
    parts.append(tube([(-.419,b+.217,.213),(-.419,b-.093,.19)],.024,TRIM,14))


def wheel(c):
    r = c.radius
    w = min(.097,r*.266)
    rim = r*.61
    tire = [(-w*.8,rim),(-w,r*.82),(-w*.89,r*.946),(-w*.68,r),
            (-.033,r),(-.029,r-.008),(-.025,r),(.025,r),(.029,r-.008),
            (.033,r),(w*.68,r),(w*.89,r*.946),(w,r*.82),(w*.8,rim)]
    cap = c.name in ("w123","j7","saab99")
    profile = [(-w*.8,0),(-w*.8,rim),(w*.8,rim+.004),(w*.85,rim-.004),
               (w*.51,rim*.79),(w*.67,rim*.64),(w*.93,rim*.58),(w,rim*.38),(w,0)]
    objs = [lathe(tire[::-1],36,lambda i:TIRE),
            lathe(profile[::-1],36,lambda i: CHROME if cap and i<3 else TRIM if i==0 else RIM)]
    for a in np.linspace(0,math.tau,16 if cap else 10,False):
        objs.append(box((w*.62,rim*.785*math.cos(a),rim*.785*math.sin(a)),(.012,.024,.038),TRIM,.005,1,rot=(a,0,0)))
    if c.name=="w123":
        for a in np.linspace(0,math.tau,3,False):
            objs.append(tube([(w+.002,0,0),(w+.002,.049*math.cos(a),.049*math.sin(a))],.005,TRIM))
    for o in objs:
        finish(o,32)
    return join("wheel",objs)


def build(c):
    parts,panes = [],[]
    shell(c,parts)
    (van if c.name=="j7" else cabin)(c,parts,panes)
    inside(c,parts)
    face(c,parts)
    for o in parts:
        finish(o,33)
    return join("body",parts),join("glass",panes),wheel(c)


if __name__ == "__main__":
    selected = option("--only").split(",")
    for car in CARS:
        if selected!=[""] and car.name not in selected:
            continue
        def hidden(pt):
            return abs(pt.x)<car.w-.13 and -.97<pt.y<car.cab[0]-.13 and pt.z<car.height-.16
        run(Spec(car.name,car.axle,car.radius,car.radius*.532,car.track/2,car.radius*.61,hidden),
            lambda: build(car))
