"""Talbot Solara 1.6 GLS, 1983. Run as described in carkit.py.

Dimensions from Club Simca Deutschland's 1983 data sheet. The origin lies
midway between axles, so the boot projects farther than the nose.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *

AXLE = 1.302
RADIUS = .298
TRACK = .706
ENDS = (2.015, -2.202)
BELT = .895
SIDES = (-1, 1)


def body():
    # Sections from the valance to the crown of the bonnet and boot.
    width = Curve((-2.202, .789), (-1.88, .824), (-1.3, .837), (0, .84), (1.3, .835), (1.84, .817), (2.015, .787))
    top = Curve((-2.202, .916), (-1.65, .936), (-1.36, .915), (-1.21, BELT),
                (.81, BELT), (1.15, .878), (1.87, .809), (2.015, .791))
    verts, faces = [], []
    for j, y in enumerate(np.linspace(*ENDS, 56)):
        w, h = width(y), top(y)
        lo = .202 + .102 * max(0, abs(y) - 1.35)
        half = [(0, lo), (w-.073, lo), (w-.044, lo+.032), (w-.017, .39),
                (w-.008, .46), (w, .666), (w-.002, .68), (w-.021, h-.041),
                (w-.029, h-.023), (w-.053, h-.012), (w-.112, h-.009),
                (w-.132, h-.006), (.36, h+.003), (0, h+.006)]
        loop = half + [(-x, z) for x, z in reversed(half[1:-1])]
        n = len(loop)
        verts.extend((x, y, z) for x, z in loop)
        if j:
            for i in range(n):
                a, b = j*n+i, j*n+(i+1)%n
                faces.append([a-n, b-n, b, a])
    faces.extend([list(range(n)), list(range(j*n, (j+1)*n))])
    hull = solid(make("shell", verts, faces, PAINT))
    skin = Skin(hull)
    holes, parts = [], [hull]
    for y in (AXLE, -AXLE):
        arch = [(y+.352*math.cos(t), .315+.355*math.sin(t)) for t in np.linspace(0, math.pi, 33)]
        arch = [(y+.352, .12)] + arch + [(y-.352, .12)]
        holes.extend(prism(arch, "x", s*.49, s*1.1, TRIM) for s in SIDES)
        parts.append(ribbon(skin, SIDE_R, arch[1:-1], .023, PAINT, .003, crown=.005))
    # Wheel tubs and the footwell are dark inside.
    holes.append(prism([(-1.22, .71), (-.93, .342), (.635, .342), (.77, 1.1), (-1.22, 1.1)], "x", -.716, .716, CABIN))
    cut_body(hull, holes)
    for line in [[(.815,.87),(.845,.67),(.842,.39),(.8,.261),(-.923,.261),(-.933,.437),(-1.04,.59),(-1.23,.7),(-1.25,.875)],
                 [(-.22,.876),(-.235,.65),(-.225,.264)]]:
        parts.append(ribbon(skin, SIDE_R, line, .005, TRIM))
    for a,b in [(-2.01,-1.65),(-.947,.947),(1.655,1.88)]:
        parts.append(ribbon(skin, SIDE_R, [(a,.46),(b,.46)], .051, TRIM, .006, crown=.005))
        parts.append(ribbon(skin, SIDE_R, [(a,.478),(b,.478)], .006, CHROME, .012))
    for y in (-.08,-1.04):
        parts += [box((.831,y,.77),(.019,.169,.049),TRIM,.009),
                  box((.845,y,.778),(.019,.145,.019),CHROME,.005)]
    parts.append(box((.796,0,.233),(.036,1.9,.049),TRIM,.009))
    parts.extend(mirrored([o for o in parts[1:] if o]))
    flap = [(-1.754,.72),(-1.925,.72),(-1.925,.565),(-1.754,.565)]
    parts.append(ribbon(skin, SIDE_R, flap, .005, TRIM, closed=True))
    for s in SIDES:
        parts.append(ribbon(skin, FROM_TOP, [(s*.697,2.01),(s*.705,1.34),(s*.732,.815)], .005, TRIM))
        parts.append(ribbon(skin, FROM_TOP, [(s*.711,-1.5),(s*.695,-2.195)], .005, TRIM))
    return parts


def cabin(parts, panes):
    # Sloped side glass, with a separate fixed light behind each rear door.
    roof = box((0,-.309,1.337),(1.294,1.436,.054),PAINT,.026,5)
    # Crown the roof across the seats, leaving the gutter and screen edges low.
    bm = bmesh.new()
    bm.from_mesh(roof.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        x,y,z = v.co
        v.co.z += .026*(1-(x/.647)**2)*(1-((y+.309)/.718)**2)
    bm.to_mesh(roof.data)
    bm.free()
    parts.append(roof)
    def side(y,z):
        return Vector((.785-.349*(z-BELT), y, z))
    def panel(points, material):
        pts = [side(y,z) for y,z in points]
        obj = make("pillar", pts, [list(range(len(pts)))], material)
        if obj.data.polygons[0].normal.x < 0:
            obj.data.flip_normals()
        return obj
    side_parts, windows = [], []
    for outline in [[(.815,.892),(.36,1.329),(-.185,1.329),(-.218,.892)],
                    [(-.268,.892),(-.236,1.329),(-.886,1.329),(-1.017,.892)],
                    [(-1.043,.892),(-.912,1.329),(-1.314,.892)]]:
        pts = rounded(outline,.023,4)
        windows.append(panel(pts,GLASS))
        line = [side(*p) for p in pts]
        side_parts += [tube(line,.016,TRIM,8,True), tube([p+Vector((.015,0,0)) for p in line],.004,CHROME,6,True)]
    for outline,mat in [
        ([(.89,.88),(.411,1.354),(.342,1.339),(.8,.88)],PAINT),
        ([(-.205,.883),(-.175,1.339),(-.246,1.339),(-.28,.883)],TRIM),
        ([(-1.03,.883),(-.87,1.34),(-1.008,1.352),(-1.554,.889),(-1.317,.889),(-.902,1.28)],PAINT),
        ([(-1.54,.881),(.89,.875),(.803,.905),(-1.54,.913)],PAINT),
        ([(.392,1.318),(.41,1.358),(-1.01,1.358),(-1.014,1.315)],PAINT)]:
        o = panel(outline,mat)
        thicken(o,.025)
        side_parts.append(o)
    side_parts += [tube([side(.398,1.344),side(-.999,1.344)],.009,CHROME),
                   box((.825,.645,.948),(.127,.042,.032),TRIM,.009),
                   box((.903,.64,.982),(.152,.078,.099),TRIM,.021,3,rot=(0,0,-.13)),
                   box((.9,.601,.982),(.129,.009,.077),RIM,.004,rot=(0,0,-.13))]
    parts.extend(side_parts+mirrored(side_parts))
    panes.extend(windows+mirrored(windows))
    for s,y0,y1,z0 in [(1,.872,.396,.893),(-1,-1.536,-.996,.919)]:
        def screen(u,t):
            z = z0+(1.337-z0)*t
            return Vector((u*(side(0,z).x-.015), y0+(y1-y0)*t+s*.052*(1-u*u), z))
        us = np.linspace(-1,1,17)
        panes.append(sheet([[screen(u,t) for u in us] for t in (0,1)],GLASS,(0,-s,0)))
        for t in (0,1):
            line = [screen(u,t) for u in us]
            parts += [tube(line,.019,TRIM),tube([p+Vector((0,s*.017,.007)) for p in line],.005,CHROME)]
        for u in SIDES:
            parts.append(tube([screen(u,0),screen(u,1)],.024,PAINT))
        if s==1:
            for u in (-.47,.43):
                parts.append(tube([screen(u+v,.072+.051*v)+Vector((0,.012,0)) for v in np.linspace(-.37,.37,8)],.009,TRIM))
                parts.append(tube([screen(u+.24,0),screen(u,.08)+Vector((0,.018,0))],.006,TRIM))
                for i in range(10):
                    parts.append(box((u*.78+i*.021-.1,1.027,.894),(.012,.119,.01),TRIM,.003,rot=(-.06,0,0)))
    parts.append(tube([(0,.305,1.38),(0,-.017,1.711)],.004,TRIM))


def trim(parts):
    for s,y in zip((1,-1), ENDS):
        parts += [box((0,y+s*.049,.461),(1.673,.178,.164),TRIM,.044,4),
                  box((0,y+s*.132,.493),(1.586,.016,.018),CHROME,.007),
                  box((0,y+s*.009,.654),(1.565,.041,.218),TRIM,.018)]
        for k in SIDES:
            parts.append(box((k*.797,y-s*.118,.461),(.087,.38,.162),TRIM,.03,3))
    for y,z,back in [(2.035,.316,False),(-2.24,.655,True)]:
        parts.append(box((0,y,z),(.457,.012,.113),TRIM,.005))
        parts.append(lettering("5246 QH 75",(0,y+(-.007 if back else .007),z),back,PLATE,.078))
    parts += [lettering("T A L B O T",(-.509,-2.213,.804),True,PLATE,.044),
              lettering("Solara  GLS",(.509,-2.213,.804),True,PLATE,.044)]
    for z in np.linspace(.578,.745,7):
        parts.append(box((0,2.051,z),(.821,.045,.009),TRIM,.004))
    for s in SIDES:
        parts += [box((s*.545,2.05,.656),(.264,.054,.17),HEAD,.014,3),
                  box((s*.74,2.006,.655),(.115,.139,.174),AMBER,.019,3),
                  box((s*.796,1.952,.654),(.025,.121,.159),AMBER,.011),
                  box((s*.556,2.026,.321),(.194,.043,.082),TRIM,.013),
                  box((s*.556,2.05,.321),(.166,.015,.059),LAMP,.006)]
        for x,w,m in [(.348,.119,REFLECTOR),(.535,.242,TAIL),(.721,.118,AMBER)]:
            parts.append(box((s*x,-2.239,.655),(w,.042,.163),m,.01))
        parts.append(box((s*.529,-2.261,.642),(.492,.004,.006),TRIM))
        parts.append(box((s*.509,-2.205,.804),(.268,.013,.046),TRIM,.006))
    # Circular grille medallion and boot latch.
    for y,z,r in [(2.086,.658,.055),(-2.223,.804,.016)]:
        parts.append(tube([(math.cos(a)*r,y,z+math.sin(a)*r) for a in np.linspace(0,math.tau,24,False)],.006,CHROME,6,True))
    parts += [box((0,2.087,.687),(.079,.014,.013),CHROME,.003),
              box((0,2.087,.651),(.014,.014,.071),CHROME,.003),
              tube([(-.535,-2.02,.224),(-.535,-2.317,.217)],.027,TRIM,14)]


def interior(parts):
    parts += [box((0,.561,.751),(1.432,.328,.204),CABIN,.047),
              box((0,-.846,.526),(1.385,.479,.178),SEAT,.062),
              box((0,-1.053,.734),(1.374,.147,.383),SEAT,.046,rot=(.25,0,0)),
              box((0,-1.275,.893),(1.41,.4,.045),CABIN,.018)]
    for s in SIDES:
        parts += [box((s*.35,-.118,.443),(.534,.489,.129),SEAT,.046),
                  box((s*.35,-.359,.713),(.521,.132,.557),SEAT,.05,rot=(.206,0,0)),
                  box((s*.35,-.429,1.069),(.307,.106,.161),SEAT,.042)]
        for dx in (-.08,.08):
            parts.append(tube([(s*.35+dx,-.418,z) for z in (.943,1.03)],.009,CHROME))
    parts += [tube([(-.35+.172*math.cos(a),.258+.078*math.sin(a),.814+.151*math.sin(a))
                    for a in np.linspace(0,math.tau,28,False)],.016,TRIM,8,True),
              box((-.35,.258,.814),(.328,.053,.051),TRIM,.016),
              tube([(-.35,.258,.814),(-.35,.51,.692)],.037,TRIM)]


def wheel():
    profile = [(-.069,.17),(-.085,.219),(-.085,.262),(-.078,.285),(-.06,.298),
               (-.032,.298),(-.029,.291),(-.025,.298),(.025,.298),(.029,.291),(.032,.298),
               (.06,.298),(.078,.285),(.085,.262),(.085,.219),(.069,.17)]
    objects = [lathe(profile,24,lambda i:TIRE),
               lathe([(-.069,0),(-.069,.172),(.069,.177),(.077,.17),(.051,.154),
                      (.042,.126),(.069,.104),(.073,.061),(.084,.056),(.084,0)],24,
                     lambda i: CHROME if i in (2,3,7) else TRIM if i in (0,8) else RIM)]
    # Both profiles run from the inboard edge to the hubcap.
    for o in objects:
        o.data.flip_normals()
    for a in np.linspace(0,math.tau,16,False):
        objects.append(box((.052,.137*math.cos(a),.137*math.sin(a)),(.012,.024,.037),TRIM,.005,1,rot=(a,0,0)))
    for a in np.linspace(0,math.tau,4,False):
        objects.append(tube([(x,.078*math.cos(a),.078*math.sin(a)) for x in (.07,.083)],.011,CHROME,6))
    for o in objects:
        finish(o,32)
    return join("wheel",objects)


def build():
    parts, panes = body(), []
    cabin(parts, panes)
    trim(parts)
    interior(parts)
    for o in parts:
        finish(o,28)
    car = join("body",parts)
    # Trim the overhangs to the 4.393 m bumper-to-bumper length without
    # moving the wheel arches or changing the cabin.
    for v in car.data.vertices:
        y = v.co.y
        if abs(y) > 1.68:
            end = 2.155 if y > 0 else 2.342
            v.co.y -= math.copysign(.052 * (abs(y)-1.68)/(end-1.68), y)
    car.data.update()
    return car, join("glass",panes), wheel()


if __name__ == "__main__":
    run(Spec("solara", AXLE, RADIUS, .17, TRACK, .177,
             lambda p: abs(p.x)<.712 and -1.2<p.y<.71 and p.z<1.24, lift=.016), build)
