"""1984 five-door city hatch. Shares the first series platform with the three-door TL."""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *
from classic_wheels import spin, vents, polar
from classics import CARS, cabin, shell, inside
from fascias import End


CAR = replace(next(c for c in CARS if c.name=="renault5"),
              cab=(.617,.125,-.97,-1.37,-.128),plate="2586 JV 92")
WINDOWS = [
    [(.529,.895),(.072,1.273,.105),(-.172,1.291,.035),(-.103,.905,.014)],
    [(-.174,.906,.015),(-.241,1.292,.028),(-.763,1.277,.06),
     (-.878,1.246,.063),(-1.083,.939,.044),(-1.034,.924,.022)]]


def tail_y(x,z):
    return CAR.b+.75*max(0,z-.552)+.004*(x/.7)**4


def lamp(x0,x1,z0,z1,depth,material):
    xs = np.linspace(x0,x1,5)
    return sheet([[(x,tail_y(x,z)-depth,z) for x in xs] for z in (z0,z1)],material,(0,1,-1))


def lamp_cluster():
    # Keep the bezel and its stepped lenses on parallel planes, clear of the
    # folded edge of the hatch even at the outside corner.
    def plane(x,z):
        return CAR.b+.75*(z-.552)+.08*(x-.67)

    parts = []
    for z0,z1,x0,x1,material in [(.564,.864,.554,.703,TRIM),
                                  (.574,.737,.564,.693,TAIL),
                                  (.747,.854,.564,.693,AMBER)]:
        line = rounded([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],.014,3)
        lens = material!=TRIM
        o = prism(line,"y",-.009 if lens else .126,-.021 if lens else -.012,material)
        for v in o.data.vertices:
            x,y,z = v.co
            v.co.y += plane(x,z)
        parts.append(o)
        if lens:
            for z in np.arange(z0+.014,z1-.008,.015):
                parts.append(tube([(x,plane(x,z)-.022,z) for x in (.57,.687)],.002,material,5))
    return parts


def fittings(parts,skin):
    f,b = End(CAR,parts,1),End(CAR,parts,-1)
    for end in (f,b):
        end.bumper(.35,.225,.21,PAINT)
    f.plate(.328,.121)
    f.band(0,.499,1.275,.062,.015,TRIM,.029)
    for z in (.489,.506):
        f.band(0,z,.75,.007,.024,SEAT,.007)
    for z in (.584,.602,.62):
        f.band(0,z,.092-abs(z-.602),.011,.016,CHROME,.012)
    for s in (-1,1):
        f.rectangular_lamp(s*.532,.566,.246,.16)
        f.band(s*.524,.383,.217,.078,.115,TRIM,.02)
        f.band(s*.475,.383,.095,.054,.123,REFLECTOR,.014)
        f.band(s*.576,.383,.092,.054,.123,AMBER,.014)
        b.band(s*.568,.335,.177,.034,.107,TAIL)
    # Recessed plate just below the glass, a black wiper and a barrel lock.
    plate = number_plate(Vector((0,0,.766)),True,TRIM,PLATE,label=CAR.plate)
    for piece in plate:
        for v in piece.data.vertices:
            v.co.y += tail_y(v.co.x,v.co.z)-.021
    parts.extend(plate)
    parts.append(turned([(-.006,.023),(.014,.023),(.018,0)],16,CHROME,
                        (0,tail_y(0,.62),.62),(0,-1,.75)))
    right = lamp_cluster()
    for z in (.781,.793):
        for a,b in [(-1.29,-1.081),(-1.066,-.15),(-.12,.624),(.637,1.17)]:
            right.append(ribbon(skin,SIDE_R,[(a,z),(b,z)],.005,RIM,.002))
    right.append(box((.635,-1.543,.234),(.165,.021,.167),TRIM,.01,1))
    parts.extend(right+mirrored(right))
    parts.append(tube([(-.327,-1.511,.218),(-.389,-1.761,.188)],.021,TRIM,12))


def wheel():
    # Eight oval slots in a narrow pressed wheel, with three exposed lugs.
    profile = [(.064,.168),(.073,.201),(.074,.236),(.066,.261),(.052,.275),(.038,.279),
               (.023,.279),(.02,.273),(.017,.279)]
    tire = profile+[(-x,r) for x,r in reversed(profile)]
    objs = [lathe(tire,24,lambda i:TIRE),
            spin([(.078,0,None),(.076,.03,TRIM),(.071,.04,CHROME),(.061,.046,ENAMEL),
                  (.054,.064,ENAMEL),(.049,.084,ENAMEL)],24),
            vents(.049,.084,.144,8,.655,ENAMEL,.42),
            spin([(.049,.144,None),(.043,.151,RIM),(.063,.161,ENAMEL),
                  (.068,.169,CHROME),(.062,.175,RIM),(-.062,.17,TRIM),(-.062,0,TRIM)],24)]
    for i in range(3):
        _,y,z = polar(0,.058,math.tau*i/3)
        objs.append(spin([(.069,0,None),(.069,.011,CHROME),(.054,.013,TRIM)],6,(y,z)))
    for o in objs:
        finish(o,34)
    return join("wheel",objs)


def traffic_body(parts,top,detail):
    """Reduce the cross sections before cutting the arches, keeping the sloped tail."""
    from classics import end_panel, setback
    c = CAR
    verts,faces = [],[]
    stations = [(c.b,1),(c.b+.073,.09),(-1.396,0),(-1.11,0),(-.78,0),
                (.61,0),(.934,0),(1.282,0),(1.462,0),(c.f-.056,.12),(c.f,1)]
    for j,(y,roll) in enumerate(stations):
        taper = smooth(c.f-.79,c.f,y)+smooth(c.b+.77,c.b,y)
        w = c.w-.021*taper-.006*(y/2)**2-.086*roll
        h = top(y)
        bottom = .188+.09*taper+.044*roll
        half = [(0,bottom),(w-.101,bottom),(w-.045,bottom+.078),
                (w,h-.205),(w-.009,h-.091),(w-.034,h-.031),
                (w-.099,h),(0,h+.029-.011*taper)]
        if detail:
            half.insert(3,(w-.014,bottom+.181))
            half.insert(-1,(w-.253,h+.009))
        loop = half+[(-x,z) for x,z in half[-2:0:-1]]
        n = len(loop)
        for x,z in loop:
            inset = setback(x,c.w)+.096*smooth(.43,.18,z)
            verts.append((x,y-math.copysign(taper*inset,y),z-.045*roll*smooth(h-.16,h,z)))
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                faces.append((a-n,b-n,b,a))
    for start in (0,j*n):
        end_panel(verts,faces,start,n,5 if detail else 4,c.w)
    hull = solid(make("shell",verts,faces,PAINT))
    parts.append(hull)
    skin = Skin(hull)
    cuts = [prism([(c.b-.14,.552),(c.b,.552),(c.b+.45,1.152),(c.b-.14,1.152)],
                  "x",-1,1,PAINT)]
    for axle,rise,power in [(c.axle,.326,.86),(-c.axle,.205,.41)]:
        lip = [(axle+.319*math.cos(a),c.radius+rise*math.sin(a)**power)
               for a in np.linspace(0,math.pi,11 if detail else 8)]
        for s in (-1,1):
            cuts.append(prism([(axle+.319,.09)]+lip+[(axle-.319,.09)],"x",s*.46,s,TRIM))
        # Follow the stamped lip with one row either side of the opening.
        rows = []
        for i,p in enumerate(lip):
            tangent = Vector(lip[min(i+1,len(lip)-1)])-Vector(lip[max(i-1,0)])
            out = Vector((tangent.y,-tangent.x)).normalized()
            row = []
            for d,dx in [(-.002,.016),(.049,.003)]:
                hit = SIDE_R.shoot(skin,Vector(p)+out*d)
                if hit:
                    row.append(hit[0]+Vector((dx,0,0)))
            if len(row)==2:
                rows.append(row)
        ridge = sheet(rows,PAINT,(-1,0,0))
        parts.extend([ridge]+mirrored([ridge]))
    cut(hull,cuts)


def traffic_roof(parts,top,detail):
    from smallcars import curved_panel
    from classics import PROFILES
    a,p,q,b,_ = CAR.cab
    spec = PROFILES[CAR.name]

    def rail_z(y):
        return CAR.height-spec.crown-spec.rise*(2*(y-q)/(p-q)-1)**2

    def side(y,z):
        h = z-top(y)
        taper = .069*smooth(q+.286,b,y)+.025*smooth(p-.25,a,y)
        return Vector((CAR.w-.062-taper-spec.slope*h+.019*math.sin(6.7*h),y,z))

    # Keep the original panes. The thin posts and vent follow the glass
    # instead of being collapsed independently by the decimator.
    ys = np.linspace(p,q,6 if detail else 4)
    border = [(a+.026,top(a)-.054),(p+.02,rail_z(p)-.007)]
    border += [(y,rail_z(y)) for y in ys]
    border += [(q-.026,rail_z(q)-.01),(b-.026,top(b)-.061),(-.671,.822)]
    holes = [rounded(line,.055,1) for line in WINDOWS]
    right = [curved_panel(border,holes,side,(-1,0,0),True)]
    right.append(sheet([[side(y,z)+Vector((.012,0,0)) for y in pair] for pair,z in
                        [((-1.252,-1.144),.958),((-1.141,-1.042),1.099),((-1.025,-.944),1.237)]],
                       TRIM,(-1,0,0)))
    if detail:
        right += [box((.842,.362,.969),(.158,.076,.106),TRIM),
                  tube([side(.391,.911),(.831,.358,.945)],.019,TRIM,4)]
        for y in (.011,-.939):
            right.append(sheet([[(.761,y+v,z) for v in (-.072,.072)]
                                for z in (top(y)-.111,top(y)-.079)],TRIM,(-1,0,0)))
    parts.extend(right+mirrored(right))
    us = np.linspace(-1,1,7 if detail else 5)
    def crown(u):
        return spec.crown*(1-.63*u*u-.37*u**6)
    parts.append(sheet([[(u*(side(y,rail_z(y)).x+.006),y,rail_z(y)+crown(u)) for u in us]
                        for y in ys],PAINT,(0,0,-1)))
    for sign,foot,head in [(1,a,p),(-1,b,q)]:
        # A continuous seal bridges the roof and the top of each screen.
        parts.append(sheet([[(u*(side(head,rail_z(head)).x+.006),head+sign*dy,
                              rail_z(head)+crown(u)+dz) for u in us]
                            for dy,dz in [(-.013,.002),(.024,-.019)]],TRIM,(0,-sign,-1)))
        parts.append(sheet([[(u*side(foot,top(foot)).x,foot+sign*(.066*(1-u*u)+dy),
                              top(foot)+.024*(1-u*u)+dz) for u in us]
                            for dy,dz in [(.021,-.021),(.004,.028)]],TRIM,(0,-sign,-1)))
        for s in (-1,1):
            rows = []
            for t in (0,.5,1):
                y = foot+(head-foot)*t
                z = top(foot)*(1-t)+rail_z(head)*t
                w = side(y,z).x
                rows.append([(s*(w-dx),y+sign*dy,z+dz)
                             for dx,dy,dz in [(-.004,.012,.003),(.049,.009,.006)]])
            parts.append(sheet(rows,PAINT,(0,-sign,-1)))


def traffic_trim(level):
    from classics import shoulder
    detail = level=="far"
    top = shoulder(CAR)
    parts = []
    traffic_body(parts,top,detail)
    traffic_roof(parts,top,detail)
    for s,y in [(1,CAR.f),(-1,CAR.b)]:
        path = [Vector((x,y+s*d)) for x,d in mirror_x([(.758,-.061),(.736,.035),
                                                       (.643,.077),(.446,.095),(0,.106)])]
        profile = [(.24,.125),(.244,.018),(.274,0),(.43,0),(.461,.019),(.463,.123)]
        if not detail:
            profile = [profile[i] for i in (0,1,4,5)]
        parts.append(rail(path,profile,PAINT,0))
        # Broad strips follow the bumper path. Flat overlays would cut
        # through its corners and break up the indicators and reflectors.
        for z in ((.33,.36,.39) if detail else (.357,)):
            parts.append(sheet([[(p.x*(1 if detail else .971),p.y+s*.006,z+dz) for p in path[1:-1]]
                                for dz in (-.006,.006)],TRIM,(0,-s,0)))
    f = End(CAR,parts,1)
    def band(x0,x1,z0,z1,d,material):
        return sheet([[f.at(x,z,d) for x in (x0,x1)] for z in (z0,z1)],material,(0,-1,0))
    parts += [band(-.423,.423,.469,.532,.026,TRIM),band(-.233,.233,.267,.389,.136,TRIM),
              lamp(-.224,.224,.708,.824,.026,TRIM)]
    right = [box((.528,CAR.f+.008,.566),(.269,.04,.183),TRIM),
             band(.41,.656,.486,.646,.062,LAMP),
             band(.423,.625,.347,.42,.128,TRIM),band(.434,.52,.355,.411,.135,REFLECTOR),
             band(.522,.615,.355,.411,.135,AMBER),
             sheet([[(x,CAR.b-.114,z) for x in (.479,.654)] for z in (.317,.353)],TAIL,(0,1,0))]
    # Carry the sloped housing into the quarter panel so the outer edge is
    # visible in profile and the two colours stay enclosed by the rubber seal.
    frame = prism([(.554,.564),(.703,.564),(.703,.864),(.554,.864)],"y",-.02,.085,TRIM)
    for v in frame.data.vertices:
        v.co.y += tail_y(v.co.x,v.co.z)
    right.extend([frame,lamp(.564,.693,.574,.737,.026,TAIL),lamp(.564,.693,.747,.854,.026,AMBER)])
    if detail:
        right.append(box((.635,-1.543,.234),(.165,.021,.167),TRIM))
        right.append(sheet([[(x,CAR.f+.024,z) for x in (0,.047)] for z in (.584,.62)],CHROME,(0,-1,0)))
    parts.extend(right+mirrored(right))
    return parts


def build():
    parts,panes = [],[]
    skin = shell(CAR,parts,five_door=True)
    cabin(CAR,parts,panes,WINDOWS)
    fittings(parts,skin)
    inside(CAR,parts)
    for o in parts+panes:
        finish(o,33)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("laureate",CAR.axle,CAR.radius,.148,CAR.track/2,.172,
             lambda p: True,
             lift=.016,far_only=traffic_trim,disc=ENAMEL),build)
