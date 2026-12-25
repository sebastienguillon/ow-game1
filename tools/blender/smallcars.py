"""Body pressings and trim for the two small cars. All coordinates in metres."""
from carkit import *
from classic_wheels import spin, vents, polar

SIDES = (-1, 1)


def pressing(stations, profile, form, wells, floor, width, parts):
    """Loft transverse half sections and close each end on its own curved surface."""
    verts, faces = [], []
    for j,y in enumerate(stations):
        half = profile(y)
        loop = half + [(-x,z) for x,z in half[-2:0:-1]]
        n = len(loop)
        verts.extend(form(x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                faces.append((a-n,b-n,b,a))
    for j in (0,len(stations)-1):
        y = stations[j]
        half = profile(y)
        loop = half + [(-x,z) for x,z in half[-2:0:-1]]
        pts = [Vector(p) for p in loop]
        pts.extend(Vector((x,z)) for x in np.linspace(-width+.064,width-.064,19)
                   for z in np.linspace(half[0][1]+.058,half[-1][1]-.052,9))
        v,_,f,orig,*_ = delaunay_2d_cdt(pts,[],[list(range(n))],1,1e-6)
        ids = []
        for (x,z),indices in zip(v,orig):
            if indices and indices[0]<n:
                ids.append(j*n+indices[0])
            else:
                ids.append(len(verts))
                verts.append(form(x,y,z))
        faces.extend([ids[i] for i in face] for face in f)
    hull = solid(make("shell",verts,faces,PAINT))
    skin = Skin(hull)
    cuts = [prism(floor,"x",-width,width,CABIN)]
    for path,tub in wells:
        opening = [(path[0][0],.07)]+path+[(path[-1][0],.07)]
        for s in SIDES:
            cuts.append(prism(opening,"x",s*tub,s*1.1,TRIM))
    cut_body(hull,cuts)
    parts.append(hull)
    return skin


def flare(skin,path,profile):
    """Rolled arch lip, with its feet turning back into the rocker."""
    rows = []
    for i,p in enumerate(path):
        t = Vector(path[min(len(path)-1,i+1)]) - Vector(path[max(i-1,0)])
        out = Vector((t.y,-t.x)).normalized()
        row = []
        for d,rise in profile:
            pt = SIDE_R.shoot(skin,Vector(p)+out*d)
            if pt:
                row.append(pt[0]+Vector((rise,0,0)))
        if len(row)==len(profile):
            rows.append(row)
    return sheet(rows,PAINT,(-1,0,0))


def curved_panel(outline, holes, form, look, light, material=PAINT):
    """Punch window holes in a flat blank before forming the curved panel."""
    rings = [outline]+holes
    points, faces = [],[]
    for ring in rings:
        ids = list(range(len(points),len(points)+len(ring)))
        area = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))
        faces.append(ids if area>0 else ids[::-1])
        points.extend(Vector(p) for p in ring)
    if not light:
        lo,hi = np.min(outline,axis=0),np.max(outline,axis=0)
        points.extend(Vector((x,y)) for x in np.arange(lo[0]+.065,hi[0],.084)
                      for y in np.arange(lo[1]+.063,hi[1],.078))
    v,_,f,_,_,ids = delaunay_2d_cdt(points,[],faces,1,1e-6)
    f = [tri for tri,regions in zip(f,ids) if regions==[0]]
    assert f, "empty window frame"
    o = make("pillars",[form(*p) for p in v],f,material)
    if sum(p.normal.dot(Vector(look))*p.area for p in o.data.polygons)>0:
        o.data.flip_normals()
    if not light:
        thicken(o,.016)
    return o


def glazing(parts, panes, form, outline, look, inset, bright):
    v,f,_ = fill(outline,.151)
    o = make("pane",[form(*pt)+inset for pt in v],f,GLASS)
    if sum(p.normal.dot(Vector(look))*p.area for p in o.data.polygons)>0:
        o.data.flip_normals()
    panes.append(o)
    edge = [form(*pt) for pt in resample(outline,.065)]
    parts.append(tube(edge,.013 if bright else .016,TRIM,6,True))
    if bright:
        parts.append(tube([p-2*inset for p in edge],.0042,CHROME,5,True))


def greenhouse(parts, panes, edge, roof, windows, screens, side, eave, crown, bright, extra=None):
    """The gutters, pillars and glass share the exact same roofline at all distances.
    edge and roof give the rear-to-front longitudinal stations, including both ends.
    """
    light = panes is None
    ys = edge if light else [p.x for p in resample([(y,eave(y)) for y in edge],.052,False)]
    border = [(y,eave(y)) for y in ys]+[(edge[-1],eave(edge[-1])-.052),(edge[0],eave(edge[0])-.052)]
    holes = [rounded(line,.031,1 if light else 5) for line in windows]
    trim = [curved_panel(border,holes,side,(-1,0,0),light)]
    if not light:
        glass = []
        for poly in holes:
            glazing(trim,glass,side,poly,(-1,0,0),Vector((-.006,0,0)),bright)
        panes.extend(glass+mirrored(glass))
        lip = [side(y,eave(y)-.009)+Vector((.004,0,0)) for y in ys]
        trim.append(tube(lip,.008,CHROME if bright else TRIM,7))
    parts.extend(trim+mirrored(trim))
    us = np.linspace(-1,1,7 if light else 23)
    rail = roof if light else np.linspace(roof[0],roof[-1],25)
    top = sheet([[(side(y,eave(y)).x*u,y,eave(y)+crown(u)) for u in us] for y in rail],PAINT,(0,0,-1))
    if not light:
        thicken(top,.021)
    parts.append(top)

    for s,foot,head,span,bow,base,limit,inset,radius in screens:
        # A bowed screen meets the side pressings at +-1, and its upper edge
        # has the same crown as the roof. Distances v run up the screen.
        def screen(x,v):
            u,t = x/.6,v/span
            y = foot+(head-foot)*t
            z = eave(y)+min(v,0)
            depth = (bow*(1-t)+.014*math.sin(math.pi*t))*(1-u*u)
            return Vector((side(y,z).x*u,y+s*depth,z+crown(u)*(.4+.6*t)))

        rim = [(-.6,-.052),(.6,-.052),(.6,span),(-.6,span)]
        rim = resample(rim,.23 if light else .056)
        opening = rounded([(-inset,base),(inset,base),(inset-.008,limit),(-inset+.008,limit)],
                          radius,1 if light else 5)
        opening = resample(opening,.26 if light else .071)
        look = (0,-s,-.45)
        parts.append(curved_panel(rim,[opening],screen,look,light))
        if light:
            continue
        glazing(parts,panes,screen,opening,look,Vector((0,-.005*s,-.003)),bright)
        if s>0 or not bright:
            for x in ((-.259,.265) if s>0 else (.03,)):
                reach = .204 if bright else .225
                blade = [screen(x+t,base+.048+.093*t)+Vector((0,s*.014,.011))
                         for t in np.linspace(-reach,reach,11)]
                material = CHROME if bright else TRIM
                parts += [tube(blade,.0065,TRIM,6),
                          tube([screen(x+.193,base-.01),blade[8]+Vector((0,s*.018,.01)),
                                blade[5]+Vector((0,s*.007,.006))],.006,material,6)]
        if extra:
            extra(parts,s,screen)


def seating(parts,x,y,z,bench,bright):
    """Pleated, low-backed vinyl on the little car, cloth and head restraints on the hatch."""
    fabric = VINYL if bright else SEAT
    w,h = (.225,.47) if bright else (.257,.558)
    for u in (-x,x):
        parts.append(box((u,y+.034,z-.074),(w*2,.412,.12),fabric,.053,3))
        for k in range(7):
            parts.append(box((u+w*(k-3)*.204,y-.177,z+.207),(w*.205,.079,.367),
                             fabric,.017,2,rot=(.218,0,0)))
        parts.append(box((u,y-.212,z+.204),(2*w,.108,h),fabric,.048,4,rot=(.218,0,0),taper=(.87,1)))
        if bright:
            parts.append(box((u,y-.246,z+.387),(1.72*w,.107,.099),ENAMEL,.041,3,rot=(.218,0,0)))
        else:
            parts.append(box((u,y-.298,z+.583),(.294,.112,.166),fabric,.047,3,rot=(.162,0,0)))
            for dx in (-.081,.081):
                parts.append(tube([(u+dx,y-.274,z+.433),(u+dx,y-.296,z+.573)],.008,RIM))
    parts += [box((0,bench,z-.034),(4.23*w,.407,.124),fabric,.046,3),
              box((0,bench-.201,z+.209),(4.23*w,.123,.439),fabric,.048,3,rot=(.216,0,0))]
    # Two-spoke steering wheel and central shifter.
    wheel = Matrix.Translation((-x,y+.312,z+.338)) @ Matrix.Rotation(1.086,4,"X")
    for p in [tube([(.171*math.cos(a),.171*math.sin(a),0) for a in np.linspace(0,math.tau,32,False)],
                   .012 if bright else .016,TRIM,8,True),
              box((0,0,0),(.338,.042,.022),RIM if bright else TRIM,.01),
              turned([(-.218,.026),(-.006,.032),(.008,.047),(.026,.039),(.026,0)],
                     18,TRIM,(0,0,0),(0,0,1))]:
        p.data.transform(wheel)
        parts.append(p)
    parts += [tube([(0,y+.178,.261),(0,y+.083,.527)],.009,CHROME),
              turned([(-.026,.018),(-.012,.025),(.013,.023),(.018,0)],12,TRIM,
                     (0,y+.083,.527),(0,-.24,1))]


def steel_wheel(radius,width,rim,cap):
    """24-sided narrow crossplies with a rolled steel flange and punched cooling slots."""
    w = width/2
    half = [(.8*w,rim-.005),(.944*w,.735*radius),(w,.824*radius),(.964*w,.89*radius),
            (.847*w,.967*radius),(.69*w,radius),(.032,radius),(.027,radius-.008),(.023,radius)]
    tire = half+[(-x,r) for x,r in reversed(half)]
    parts = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(tire)],24)]
    dish = w*.5
    inner,outer = rim*.68,rim*.845
    face = ENAMEL if cap else RIM
    if cap:
        hub = [(w+.014,0,None),(w+.014,.013,CHROME),(w+.017,.021,CHROME),(w+.014,.046,CHROME),
               (w+.003,.078,CHROME),(w-.009,.09,CHROME),(w-.011,.096,CHROME),
               (w-.016,.097,TRIM),(dish,inner,face)]
    else:
        hub = [(w+.006,0,None),(w+.006,.022,TRIM),(w,.032,TRIM),(w*.68,.036,TRIM),
               (w*.676,.071,RIM),(w*.761,.081,RIM),(w*.76,.089,RIM),(dish,inner,RIM)]
        for i in range(4):
            _,y,z = polar(0,.054,i*math.pi/2)
            parts.append(spin([(w*.91,0,None),(w*.91,.009,CHROME),(w*.86,.011,RIM),
                               (w*.7,.011,TRIM),(w*.67,.016,TRIM)],6,(y,z)))
    parts.extend([spin(hub,24), vents(dish,inner,outer,8,.41 if cap else .55,face,.6),
                  spin([(dish,outer,None),(w*.61,rim-.02,face),(w*.795,rim-.013,face),
                        (w*.87,rim-.01,face),(w*.89,rim-.004,CHROME),(w*.8,rim,face),
                        (-w*.82,rim,TRIM),(-w*.82,0,TRIM)],24)])
    for o in parts:
        finish(o,38)
    return join("wheel",parts)
