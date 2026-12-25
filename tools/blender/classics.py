"""European traffic for 1984. Run with Blender as in carkit.py.
Exports all seven by default. Pass --only w123,j7 to select models.
"""
import os
import sys
from dataclasses import dataclass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *
from classic_wheels import wheel
from fascias import face
from j7 import build_j7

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


# Cross sections follow the swage and shoulder of each model. Widths are
# measured at the outside of the pressing, before the return into the sill.
@dataclass
class Profile:
    waist: tuple        # shoulder heights, rear to front
    roll: float         # radius at the top of the wing
    tuck: float         # turn-under at the rocker
    hip: float          # depth of the waist pressing
    slope: float        # taper from belt to roof
    arch: tuple         # arch heights above axles, front and rear
    molding: float
    crown: float        # camber across the roof
    rise: float         # camber along the roof


PROFILES = {
    "w123": Profile((.949,.961,.956,.93,.88),.067,.092,.012,.37,(.354,.329),.76,.045,.038),
    "renault5": Profile((.916,.89,.868,.826,.76),.091,.102,.008,.28,(.326,.205),.238,.057,.043),
    "renault9": Profile((.945,.941,.906,.87,.802),.032,.073,.014,.34,(.33,.23),.504,.035,.034),
    "renault11": Profile((.951,.932,.906,.866,.796),.047,.078,.013,.35,(.331,.245),.493,.041,.039),
    "saab99": Profile((.901,.936,.929,.885,.814),.097,.113,.009,.42,(.355,.327),.34,.057,.049),
    "golf1": Profile((.898,.887,.869,.835,.794),.038,.077,.014,.30,(.33,.323),.691,.038,.032),
}


def shoulder(c):
    a,_,_,b,_ = c.cab
    tail,hip,door,wing,tip = PROFILES[c.name].waist
    return Curve((c.b,c.tail),(max(c.b+.135,b),tail),(-.78,hip),
                 (a,door),(a+.32,wing),(c.f-.22,tip),(c.f,c.nose))


def end_panel(verts, faces, start, n, shoulder_index, w):
    """Follow the curved corners across the nose and boot. Keep the valance
    in its own rows so its downward-facing normals stop below the lamps."""
    previous = [start+n-1, start, start+1]
    for i in range(2,shoulder_index+1):
        x,y,z = verts[start+i]
        # Match the setback of the side stations at the edge of each row.
        center = y + math.copysign(setback(x,w),y)
        row = [start+n-i,len(verts),start+i]
        verts.append((0,center,z))
        for k in (0,1):
            faces.append([previous[k],previous[k+1],row[k+1],row[k]])
        previous = row
    # Close the two narrow strips under the crown of the bonnet or boot.
    faces.append([previous[1]]+list(range(start+shoulder_index,start+n//2+1)))
    faces.append([previous[1]]+list(range(start+n//2,start+n-shoulder_index+1)))


def setback(u,w):
    return .018*(u/w)**2+.017*max(0,(abs(u)-w+.164)/.126)**2


def shell(c, parts, five_door=False):
    w,f,b = c.w,c.f,c.b
    profile = PROFILES[c.name]
    front,_,_,rear,post = c.cab
    top = shoulder(c)
    saab,benz,r5,golf = (c.name==name for name in ("saab99","w123","renault5","golf1"))
    verts,faces = [],[]
    # Quarter-ellipses roll the wings and bonnet into the end panels.
    stations = [(y,0) for y in np.linspace(b+.097,f-.097,65)]
    for angle in np.linspace(0,math.pi/2,7)[1:]:
        inset = .097*(1-math.sin(angle))
        turn = 1-math.cos(angle)
        stations.insert(0,(b+inset,turn))
        stations.append((f-inset,turn))
    for j,(y,turn) in enumerate(stations):
        h = top(y)
        taper = smooth(f-.79,f,y)+smooth(b+.77,b,y)
        x = w - .021*taper - .006*(y/2)**2 - .086*turn
        bottom = .188 + (.116 if saab else .09)*taper + .044*turn
        crease = h-(.249 if benz else .176 if golf else .205)
        lo = profile.tuck
        r = profile.roll
        # The shoulder, sill and wing crown stand proud of the door skin.
        half = [(0,bottom),(x-lo-.035,bottom),(x-lo,bottom+.007),(x-lo*.66,bottom+.033),
                (x-lo*.42,bottom+.083),(x-lo*.26,bottom+.141)]
        for t in (.26,.48,.70,.9,1):
            half.append((x-.005-.021*(1-t)**2,bottom+.141+(crease-.016-bottom-.141)*t))
        half.extend([(x-.002,crease-.005),(x,crease),(x-.001,crease+.009)])
        for t in (.18,.42,.68,1):
            half.append((x-.001-profile.hip*t*t,crease+.009+(h-r-crease-.009)*t))
        shoulder_index = len(half)-1
        for a in np.linspace(0,math.pi/2,7)[1:]:
            half.append((x-.001-profile.hip-r*(1-math.cos(a)),h-r*(1-math.sin(a))))
        # Raised fender edges with a dipped channel each side of the bonnet.
        edge = half[-1][0]
        lift = (.046 if saab else .029 if benz or r5 else .021)*(1-.37*taper)
        for t in (.05,.095,.15,.25,.36,.48,.62,.76,.88,1):
            half.append((edge*(1-t),h+lift*t*(2-t)-.009*math.exp(-((t-.095)/.081)**2)))
        loop = half+[(-u,z) for u,z in half[-2:0:-1]]
        n = len(loop)
        for u,z in loop:
            # Rake the valances inward under the bumpers.
            dy = setback(u,w)
            sign = 1 if y>0 else -1
            inset = .096*smooth(.43,.18,z)
            verts.append((u,y-sign*taper*(dy+inset),z-.045*turn*smooth(h-.16,h,z)))
        if j:
            for i in range(n):
                a,d = j*n+i,j*n+(i+1)%n
                faces.append([a-n,d-n,d,a])
    for start in (0,j*n):
        end_panel(verts,faces,start,n,shoulder_index,w)
    hull = solid(make("shell",verts,faces,PAINT))
    if five_door:
        # The late five-door hatch carries its rear glass rake down to the lamps.
        cut(hull,[prism([(b-.15,.552),(b,.552),(b+.45,1.152),(b-.15,1.152)],
                        "x",-1,1,PAINT)])
    skin = Skin(hull)
    parts.append(hull)
    cuts = [prism([(max(-1.22,rear+.05),.745),(-.74,.34),(.51,.34),(front-.03,1.21),
                   (-1.22,1.21)],"x",.12-w,w-.12,CABIN)]
    detail = []
    r = c.radius+.04
    for axle,rise in zip((c.axle,-c.axle),profile.arch):
        squared = rise<.26
        power = .41 if squared else .86 if golf or r5 else .98
        lip = [(axle+r*math.cos(a),c.radius+rise*math.sin(a)**power) for a in np.linspace(0,math.pi,33)]
        outline = [(axle+r,.11)]+lip+[(axle-r,.11)]
        for s in SIDES:
            cuts.append(prism(outline,"x",s*(w-.315),s*1.16,TRIM))
            if squared:
                # The wheel is partly hidden behind a skirt.
                inner = [(axle+.311*math.cos(a),c.radius+.345*math.sin(a))
                         for a in np.linspace(0,math.pi,25)]
                cuts.append(prism([(axle+.311,.17)]+inner+[(axle-.311,.17)],
                                  "x",s*.47,s*(w-.052),TRIM))
        # A pressed flare, with the lip turning in and continuing down to the sill.
        path = [(axle+r,.228)]+lip+[(axle-r,.228)]
        flare = .026 if golf or benz else .018
        rows = []
        for i,p in enumerate(path):
            d = Vector(path[min(len(path)-1,i+1)])-Vector(path[max(0,i-1)])
            out = Vector((d.y,-d.x)).normalized()
            row = []
            for t,depth in [(-.004,-.009),(0,flare*.87),(.006,flare),(.017,flare*.86),
                            (.037,flare*.31),(.054,.002),(.062,-.002)]:
                hit = SIDE_R.shoot(skin,Vector(p)+out*t)
                if hit:
                    row.append(hit[0]+Vector((depth,0,0)))
            if len(row)==7:
                rows.append(row)
        detail.append(sheet(rows,PAINT,(-1,0,0)))
        if saab:
            detail.append(ribbon(skin,SIDE_R,path,.018,TRIM,flare+.001,crown=.003))
    cut_body(hull,cuts)
    # Doors wrap around the rear arch. Keep the joins below the sill moulding.
    doors = [(front+.004,.046),(post,.009)]
    if five_door:
        doors.append((-1.078,.279))
    if c.name in ("w123","renault9","renault11"):
        doors.append((-c.axle+.027 if benz else -c.axle+.127,.27))
    for i,(y,step) in enumerate(doors):
        end = max(-c.axle+r+.088,y+step)
        panel = [(y,top(y)-.016),(y+.016,.701),(end,.46),(end,.285),(end+.027,.239)]
        if i==2:
            panel = [(y,top(y)-.019),(y-.026,.756),(y,.703),(end-.083,.57),(end-.026,.482),
                     (end,.321),(end+.047,.239)]
        detail.append(ribbon(skin,SIDE_R,smooth_line(panel,4),.005,TRIM,.002))
        if i:
            handles(c,skin,detail,y+.139,top(y)-.099,five_door)
    rocker = [(-c.axle+r+.018,.228),(c.axle-r-.018,.228)]
    if five_door:
        detail.extend([ribbon(skin,SIDE_R,rocker,.052,RIM,.005,crown=.003),
                       ribbon(skin,SIDE_R,rocker,.008,CHROME,.011)])
    else:
        detail.extend([ribbon(skin,SIDE_R,rocker,.044,TRIM,.004),
                       ribbon(skin,SIDE_R,rocker,.009,CHROME if (r5 or benz or saab) else RIM,.008)])
    if not r5:
        z = profile.molding
        intervals = [(b+.176,f-.161)] if golf or benz else [
            (b+.19,-c.axle-r-.018),(-c.axle+r+.017,c.axle-r-.017),(c.axle+r+.018,f-.19)]
        for a,d in intervals:
            if d-a<.025:
                continue
            line = [(y,z-y*(.012 if golf or benz else .005)) for y in np.linspace(a,d,9)]
            detail.append(ribbon(skin,SIDE_R,line,.049 if c.name=="renault11" else .031,TRIM,.005,crown=.005))
            if benz or saab or golf:
                detail.append(ribbon(skin,SIDE_R,[(y,v+.01) for y,v in line],.008,CHROME,.011))
    parts.extend(detail+mirrored(detail))
    filler(c,parts,skin)
    bonnet(c,parts,skin)
    return skin


def handles(c,skin,detail,y,z,five_door):
    if c.name=="renault5" and not five_door:
        # On the original 3-door R5 the grip is a scallop at the door edge.
        y -= .097
        outline = rounded([(y-.039,z-.063),(y+.028,z-.047),(y+.04,z+.045),(y-.039,z+.067)],.026)
        detail.append(patch("recess",skin,SIDE_R,outline,TRIM,step=.019))
    else:
        chrome = c.name in ("saab99","w123","golf1")
        width = .176 if chrome else .149
        z += .012
        outline = rounded([(y-width/2,z-.033),(y+width/2,z-.033),(y+width/2,z+.028),
                           (y-width/2,z+.028)],.025)
        detail.append(patch("cup",skin,SIDE_R,outline,TRIM,step=.02))
        x = SIDE_R.shoot(skin,(y,z))[0].x
        pull = TRIM if five_door else CHROME if chrome else RIM
        detail.append(box((x+.014,y,z+.012),(.028,width-.009,.024),pull,.011,3))
        if chrome:
            detail.append(box((x+.026,y+.008,z+.008),(.008,width-.051,.011),TRIM,.003))
    pt,n,_ = SIDE_R.shoot(skin,(y-.042,z-.054))
    detail.append(turned([(-.002,.013),(.005,.013),(.007,.009),(.007,0)],12,CHROME,pt,n))
    detail.append(tube([pt+n*.008+Vector((0,0,dz)) for dz in (-.006,.006)],.002,TRIM,5))


def filler(c,parts,skin):
    y,z = {"saab99":(-1.601,.794),"renault5":(-1.495,.598),"golf1":(-1.265,.791),
           "w123":(-1.87,.68),"renault9":(-1.455,.754),"renault11":(-1.452,.761)}[c.name]
    if c.name in ("w123","renault9","renault11"):
        path = rounded([(y-.093,z-.062),(y+.093,z-.062),(y+.093,z+.062),(y-.093,z+.062)],.021)
        parts.append(ribbon(skin,SIDE_R,path,.005,TRIM,closed=True))
    else:
        pt,n,_ = SIDE_R.shoot(skin,(y,z))
        parts.append(turned([(-.008,.053),(.006,.053),(.014,.042),(.016,0)],24,TRIM,pt,n))
        parts.append(turned([(.016,.01),(.018,0)],12,RIM,pt,n))


def bonnet(c,parts,skin):
    a,_,_,b,_ = c.cab
    w = c.w
    for s in SIDES:
        edge = [(w-.177,c.f-.068),(w-.136,c.f-.34),(w-.121,a+.036)]
        parts.append(ribbon(skin,FROM_TOP,[(s*x,y) for x,y in edge],.005,TRIM,.002))
        if b-c.b>.32:
            parts.append(ribbon(skin,FROM_TOP,[(s*(w-.163),c.b+.065),(s*(w-.127),b-.037)],.005,TRIM))
        if c.name in ("w123","golf1","renault9","renault11"):
            parts.append(ribbon(skin,FROM_TOP,[(s*(w-.308),c.f-.096),(s*(w-.241),a+.131)],
                                .051,PAINT,.001,crown=.006))
        # Air intake at the base of the windscreen, pressed into the scuttle.
        for i in range(13):
            x = (.166 if c.name=="w123" else .045)+.019*i
            y = a+(.219 if c.name=="saab99" else .11)
            parts.append(ribbon(skin,FROM_TOP,[(s*x,y),(s*x,y+.087)],.009,TRIM,.002))
    if c.name=="w123":
        parts.append(ribbon(skin,FROM_TOP,[(0,a+.12),(0,c.f-.038)],.023,PAINT,.001,crown=.006))
    # Tailgate outline below the rubber seal. The saloons have a separate
    # boot shut line on top, running forward to the base of the backlight.
    hatch = c.name in ("golf1","renault5","renault11")
    edge = w-(.181 if c.name=="renault5" else .109 if hatch else .156)
    basal = {"golf1":.675,"renault5":.498,"renault11":.581}.get(c.name,c.tail-.183)
    line = [(edge,c.tail-.021),(edge-.012,basal+.03),(edge-.033,basal),(0,basal)]
    parts.append(ribbon(skin,FROM_BACK,line+[(-x,z) for x,z in line[-2::-1]],.005,TRIM,.002))
    if c.name=="saab99":
        for s in SIDES:
            parts.append(ribbon(skin,SIDE_R if s>0 else SIDE_R.mirrored(),
                                [(a,.78),(1.39,.744),(c.f-.117,.661)],.006,TRIM,.002))
            pt,n,_ = (SIDE_R if s>0 else SIDE_R.mirrored()).shoot(skin,(1.004,.682))
            parts.append(turned([(0,.026),(.008,.025),(.013,0)],12,AMBER,pt,n))


# Outlines in side elevation. Each point can specify its own corner radius.
# The W123 has a divider inside the rear door, the 11 has a fixed quarter
# window, and the 5 and Golf have broad, solid sail panels.
WINDOWS = {
    "golf1": [
        [(.572,.887),(.158,1.3),(-.084,1.319),(-.499,1.321),(-.49,.904)],
        [(-.56,.905),(-.574,1.319),(-1.108,1.306),(-1.345,.946),(-1.318,.913)]],
    "renault5": [
        [(.526,.893),(.051,1.275,.09),(-.224,1.294),(-.473,1.292),(-.47,.913)],
        [(-.551,.915),(-.562,1.29),(-.95,1.269,.126),(-1.251,.978,.085),(-1.186,.936)]],
    "w123": [
        [(.795,.974),(.289,1.311,.092),(.112,1.325),(-.171,1.341),(-.155,.978)],
        [(-.219,.978),(-.238,1.342),(-.897,1.331),(-.932,.98)],
        [(-.968,.981),(-.934,1.328),(-1.073,1.311,.057),(-1.382,.986)]],
    "saab99": [
        [(.612,.954),(.226,1.297,.083),(-.17,1.321),(-.548,1.317),(-.503,.965)],
        [(-.565,.966),(-.62,1.314),(-.91,1.293,.084),(-1.244,1.079,.126),
         (-1.162,1.011,.086),(-.881,.98)]],
    "renault9": [
        [(.691,.924),(.173,1.301),(-.184,1.316),(-.164,.932)],
        [(-.244,.935),(-.264,1.316),(-.908,1.297),(-1.154,1.118),(-1.081,.962)]],
    "renault11": [
        [(.691,.924),(.17,1.289),(-.18,1.31),(-.164,.932)],
        [(-.244,.935),(-.264,1.31),(-.929,1.292),(-1.094,.954)],
        [(-1.138,.955),(-.971,1.29),(-1.061,1.284),(-1.504,.973)]],
}


def cabin(c, parts, panes, windows=None):
    w = c.w
    a,p,q,b,_ = c.cab
    top = shoulder(c)
    spec = PROFILES[c.name]
    benz,saab,r5,golf,r11 = (c.name==name for name in ("w123","saab99","renault5","golf1","renault11"))
    chrome = benz or saab
    def rail_height(y):
        t = (y-q)/(p-q)
        return c.height-spec.crown-spec.rise*(2*t-1)**2

    def side(y,v):
        dz = v-top(y)
        taper = .069*smooth(q+.286,b,y) + (.084 if saab else .025)*smooth(p-.25,a,y)
        return Vector((w-.062-taper-spec.slope*dz+.019*math.sin(6.7*dz),y,v))

    # A continuous pressing around the side glass. Subdivide the panel
    # before giving it the tumblehome and taper of the roof.
    ring = [(a+.023,top(a)-.051),(p+.021,rail_height(p)-.006)]
    ring += [(t,rail_height(t)) for t in np.linspace(p,q,21)]
    ring.extend([(q-.025,rail_height(q)-.012),(b-.018,top(b)-.046)])
    ring += [(t,top(t)-.05) for t in np.linspace(b,a,19)]
    holes = [rounded(line,.055 if saab or r5 else .028 if golf else .037,5)
             for line in windows or WINDOWS[c.name]]
    panel = prism(ring,"x",0,.032,PAINT)
    cut(panel,[prism(o,"x",-.1,.1,TRIM) for o in holes])
    bm = bmesh.new()
    bm.from_mesh(panel.data)
    bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.17],cuts=3)
    for v in bm.verts:
        v.co.x += side(v.co.y,v.co.z).x-.032
    bm.to_mesh(panel.data)
    bm.free()
    trim, glass = [panel],[]
    for poly in holes:
        v,f,_ = fill(poly,.102)
        obj = make("window",[side(*pt)-Vector((.008,0,0)) for pt in v],f,GLASS)
        if sum(face.normal.x*face.area for face in obj.data.polygons)<0:
            obj.data.flip_normals()
        glass.append(obj)
        path = [side(*pt) for pt in resample(poly,.067)]
        trim.append(tube(path,.015 if chrome else .017,TRIM,7,True))
        if chrome:
            trim.append(tube([pt+Vector((.013,0,0)) for pt in path],.006,CHROME,5,True))
    if golf or r5:
        y = a-.314
        trim.append(tube([side(y,v) for v in np.linspace(top(y)+.019,1.099 if golf else 1.058,7)],.012,TRIM))
    line = [side(y,top(y)+.009) for y in np.linspace(a,b,42)]
    trim.append(tube(line,.012,TRIM,7))
    if chrome or golf:
        trim.append(tube([v+Vector((.01,0,-.004)) for v in line],.007,CHROME,6))
    # Rain gutter curves from the A pillar around both ends of the roof.
    gutter = [(a,top(a))]+bend((a,top(a)),(p,rail_height(p)-.01),(p-.3,rail_height(p-.3)-.01),.077,7)
    gutter += [(y,rail_height(y)-.009) for y in np.linspace(p-.09,q+.09,21)]
    gutter += bend((q+.28,rail_height(q+.28)-.01),(q,rail_height(q)-.01),(b,top(b)),.077,7)
    gutter.append((b,top(b)))
    trim.append(tube([side(*pt)+Vector((.007,0,0)) for pt in resample(gutter,.04,False)],
                     .01,CHROME if chrome or golf else TRIM))
    if r5:
        # Vent in the rear roof pillar, ahead of the vertical tail lights.
        lower,upper = (-1.198,-.985) if windows else (-1.398,-1.163)
        vent = rounded([(lower+.053,.957),(upper+.041,1.24),
                        (upper-.041,1.239),(lower-.053,.958)],.018)
        v,f,_ = fill(vent,.04)
        grille = make("air intake",[side(*pt)+Vector((.006,0,0)) for pt in v],f,TRIM)
        if sum(p.normal.x*p.area for p in grille.data.polygons)<0:
            grille.data.flip_normals()
        trim.append(grille)
        for t in np.linspace(.075,.925,12):
            z = .956+.284*t
            y = lower+(upper-lower)*t-.039 if windows else -1.437+.24*t
            trim.append(tube([side(y+u,z)+Vector((.012,0,0)) for u in (0,.081)],.0045,SEAT,5))
    if saab:
        for i in range(10):
            y = -1.392+.022*i
            trim.append(tube([side(y+.061*t,.941+.062*t)+Vector((.009,0,0)) for t in (0,1)],.007,TRIM,6))
    if r11:
        trim.append(tube([side(-1.58+.45*t,.968+.32*t) for t in (0,1)],.018,TRIM))
    # Quarter-window mirror mount with a separate rear-facing reflector.
    y = a-.223
    z = top(y)+.074
    x = side(y,z).x
    trim.extend([tube([(x,y,z-.039),(w+.058,y-.034,z-.007)],.021,TRIM),
                 box((w+.082,y-.033,z+.022),(.155,.073,.107),CHROME if benz else TRIM,.028,4,rot=(0,0,-.22)),
                 box((w+.078,y-.069,z+.022),(.132,.009,.083),RIM,.004,rot=(0,0,-.22))])
    parts.extend(trim+mirrored(trim))
    panes.extend(glass+mirrored(glass))
    us = np.linspace(-1,1,25)
    rows = []
    for y in np.linspace(p,q,25):
        z = rail_height(y)
        rows.append([(u*(side(y,z).x+.007),y,z+spec.crown*(1-.63*u*u-.37*u**6)) for u in us])
    roof = sheet(rows,PAINT,(0,0,-1))
    thicken(roof,.029)
    parts.append(roof)
    for s,foot,eave in [(1,a,p),(-1,b,q)]:
        bend_depth = .158 if saab and s>0 else .109 if r11 and s<0 else .066
        if s<0:
            bend_depth = min(bend_depth,foot-c.b-.034)
        def screen(u,t):
            y = foot+(eave-foot)*t
            z = (top(foot)+.002)*(1-t)+(rail_height(eave)-.006)*t
            dy = bend_depth*(1-t)*(1-u*u)+(.024 if not r11 or s>0 else .091)*4*t*(1-t)*(1-u**4)
            return Vector((u*(side(y,z).x-.023),y+s*dy,
                           z+spec.crown*t*(1-.63*u*u-.37*u**6)+(.038 if saab else .024)*(1-t)*(1-u*u)))
        panes.append(sheet([[screen(u,t) for u in us] for t in np.linspace(0,1,8)],GLASS,(0,-s,0)))
        for t in (0,1):
            path = [screen(u,t) for u in us]
            parts.append(tube(path,.021,TRIM))
            if chrome:
                parts.append(tube([v+Vector((0,s*.016,.008)) for v in path],.005,CHROME))
        for u in SIDES:
            path = [screen(u,t) for t in np.linspace(0,1,13)]
            parts.append(tube(path,.027,TRIM if r11 and s<0 else PAINT))
            parts.append(tube([v+Vector((-.018*u,s*.012,.004)) for v in path],.012,TRIM))
        if s==1 or r11 or golf or r5:
            for u in ((-.46,.42) if s==1 else (0,)):
                parts.append(tube([screen(u+v,.082+.076*v)+Vector((0,s*.016,.006))
                                   for v in np.linspace(-.371,.371,11)],.008,TRIM))
                parts.append(tube([screen(u+.24,0),screen(u,.082)+Vector((0,s*.02,.008))],.006,TRIM))
    if c.name.startswith("renault"):
        mount = Vector((0,p-.143,rail_height(p-.143)+spec.crown))
        parts.append(turned([(-.006,.025),(.023,.017),(.03,.009)],14,TRIM,mount,(0,0,1)))
        parts.append(tube([mount,mount+Vector((0,-.39,.33))],.004,TRIM,6))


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


def renault9_tail(c, level):
    # The long horizontal lamps and boot fold down to a few skewed
    # triangles at traffic distances. Retain their outlines in low relief.
    def band(xs, bottom, top, depth, material):
        return sheet([[(x,c.b+setback(x,c.w)-depth,z) for x in xs]
                      for z in (bottom,top)],material,(0,1,0))

    panels = [band([-.65,0,.65],.45,.878,.009,PAINT),
              band([-.23,.23],.578,.688,.039,TRIM)]
    for s in SIDES:
        panels.append(band([s*.38,s*.675,s*.778],.509,.626,.061,TAIL))
        if level == "far":
            panels.append(band([s*.52,s*.675,s*.778],.626,.704,.061,AMBER))
    return panels


def build(c):
    parts,panes = [],[]
    if c.name=="j7":
        build_j7(c,parts,panes)
    else:
        shell(c,parts)
        cabin(c,parts,panes)
        face(c,parts)
    inside(c,parts)
    for o in parts+panes:
        finish(o,33)
    return join("body",parts),join("glass",panes),wheel(c)


if __name__ == "__main__":
    selected = option("--only").split(",")
    for car in CARS:
        if selected!=[""] and car.name not in selected:
            continue
        def hidden(pt):
            return abs(pt.x)<car.w-.13 and -.97<pt.y<car.cab[0]-.13 and pt.z<car.height-.16
        trim = (lambda level: renault9_tail(car,level)) if car.name=="renault9" else None
        run(Spec(car.name,car.axle,car.radius,car.radius*.532,car.track/2,car.radius*.61,hidden,
                 lift=.016,far_only=trim),
            lambda: build(car))
