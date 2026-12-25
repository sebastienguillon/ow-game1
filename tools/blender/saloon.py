"""Body pressings and upholstery shared by the E21 and BX generators."""
from carkit import *


def pressing(stations, section, project):
    """Loft the changing transverse sections, then continue both end
    rakes around the wings. Give the end panels their own interior grid.
    """
    verts, faces = [], []
    for j,y in enumerate(stations):
        half = section(y)
        loop = half+[(-x,z) for x,z in reversed(half[1:-1])]
        n = len(loop)
        verts.extend(project(x,y,z) for x,z in loop)
        if j:
            for k in range(n):
                a,b = j*n+k,j*n+(k+1)%n
                faces.append([a-n,b-n,b,a])
        if j==0:
            rear = loop

    for start,y,outline in [(0,stations[0],rear),(j*n,y,loop)]:
        pts = [Vector(p) for p in outline]
        lo,hi = min(z for x,z in outline),max(z for x,z in outline)
        for z in np.arange(lo+.025,hi-.04,.048):
            xs = [x+(a-x)*(z-v)/(b-v) for (x,v),(a,b) in zip(outline,outline[1:]+outline[:1])
                  if min(v,b)<=z<max(v,b)]
            pts.extend(Vector((x,z)) for x in np.linspace(-.72,.72,25) if abs(x)<max(xs)-.018)
        v,_,f,*_ = delaunay_2d_cdt(pts, [(i,(i+1)%n) for i in range(n)], [], 1, 1e-6)
        ids = list(range(start,start+n))+list(range(len(verts),len(verts)+len(v)-n))
        verts.extend(project(x,y,z) for x,z in v[n:])
        faces.extend([[ids[i] for i in tri] for tri in f])
    return solid(make("shell",verts,faces,PAINT))


def rolled_edge(skin,path,depth,width):
    """Raised pressing around a wheel opening. Turn the lip into the tub."""
    rows = []
    for i,p in enumerate(path):
        t = Vector(path[min(len(path)-1,i+1)])-Vector(path[max(0,i-1)])
        out = Vector((t.y,-t.x)).normalized()*width
        row = []
        for u,v in [(-.038,-.5),(0,.91),(.12,1),(.38,.81),(.78,.21),(1,-.12)]:
            hit = SIDE_R.shoot(skin,Vector(p)+out*u)
            if hit:
                row.append(hit[0]+Vector((depth*v,0,0)))
        if len(row)==6:
            rows.append(row)
    return sheet(rows,PAINT,(-1,0,0))


def panel(path, point, look, material, step=.06):
    v,f,_ = fill(path,step)
    piece = make("panel",[point(*p) for p in v],f,material)
    if sum(poly.normal.dot(Vector(look))*poly.area for poly in piece.data.polygons)>0:
        piece.data.flip_normals()
    return piece


def lens(point,left,right,material,depth=.009,flutes=12):
    """A fluted convex lens over the reflector. left and right give
    the two (x,z) corners at each end, in order from bottom to top.
    """
    rows = []
    for i,t in enumerate(np.linspace(0,1,2*flutes+1)):
        a,b = [Vector(p).lerp(Vector(q),t) for p,q in zip(left,right)]
        row = []
        for u in (0,.085,.38,.72,.93,1):
            x,z = a.lerp(b,u)
            d = depth*4*(t*(1-t)+u*(1-u)) + .00082*(i%2)
            row.append(point(x,z,d))
        rows.append(row)
    o = sheet(rows,material,(0,-1 if rows[0][0][1]>0 else 1,0))
    finish(o,6)
    return o


class Canopy:
    """Draw the side windows in elevation, then form the whole assembly
    around the roof. Each screen's two side edges follow the same eave.
    """

    def __init__(self,stations,eave,side,crown,bow,windows,bright=False):
        self.b,self.q,self.p,self.a = stations
        self.eave,self.side,self.crown = eave,side,crown
        self.bow,self.windows,self.bright = bow,windows,bright

    def height(self,u):
        return self.crown*(1-.65*u*u-.35*u**6)

    def roof(self,steps,cols):
        rows = []
        for y in np.linspace(self.q,self.p,steps):
            z = self.eave(y)
            rows.append([(u*self.side(y,z).x,y,z+self.height(u)) for u in np.linspace(-1,1,cols)])
        return sheet(rows,PAINT,(0,0,-1))

    def screen(self,s,u,t):
        foot,top = (self.a,self.p) if s>0 else (self.b,self.q)
        y = foot+(top-foot)*t
        z = self.eave(y)
        curve = self.bow[0 if s>0 else 1]*(1-t)+.014*math.sin(math.pi*t)
        return Vector((u*(self.side(y,z).x-.02),y+s*curve*(1-u*u),z+self.height(u)*(.67+.33*t)))

    def build(self,parts,panes):
        side = self.side
        path = list(np.linspace(self.b,self.a,57))
        border = [(y,self.eave(y)) for y in path]+[(self.a,.77),(self.b,.77)]
        holes = [rounded(line,.023,4) for line in self.windows]
        pressing = prism(border,"x",-.032,0,PAINT)
        cut(pressing,[prism(o,"x",-.1,.1,TRIM) for o in holes])
        bm = bmesh.new()
        bm.from_mesh(pressing.data)
        bmesh.ops.triangulate(bm,faces=bm.faces)
        bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.148],cuts=3)
        for v in bm.verts:
            v.co.x += side(v.co.y,v.co.z).x
        bm.to_mesh(pressing.data)
        bm.free()
        detail,glass = [pressing],[]
        for hole in holes:
            glass.append(panel(hole,lambda y,z:side(y,z)-Vector((.008,0,0)),(-1,0,0),GLASS,.154))
            line = [side(*p) for p in resample(hole,.066)]
            detail.append(tube(line,.012,TRIM,7,True))
            if self.bright:
                detail.append(tube([p+Vector((.01,0,0)) for p in line],.005,CHROME,6,True))
        # Thin gutter following the roof in side elevation.
        edge = [side(y,self.eave(y)-.009)+Vector((.003,0,0)) for y in path[1:-1]]
        detail.append(tube(edge,.009,CHROME if self.bright else TRIM,7))
        parts.extend(detail+mirrored(detail))
        panes.extend(glass+mirrored(glass))
        roof = self.roof(19,23)
        thicken(roof,.023)
        parts.append(roof)
        for s in (-1,1):
            us = np.linspace(-1,1,15)
            rows = [[self.screen(s,u,t) for u in us] for t in np.linspace(0,1,6)]
            panes.append(sheet(rows,GLASS,(0,-s,0)))
            for row in [rows[0],rows[-1]]:
                parts.append(tube(row,.017,TRIM,7))
                if self.bright:
                    parts.append(tube([p+Vector((0,s*.012,.009)) for p in row],.005,CHROME,6))
            for u in (-1,1):
                line = [self.screen(s,u,t) for t in np.linspace(0,1,17)]
                parts.append(tube(line,.023,PAINT,9))
                trim = [p+Vector((-.019*u,s*.014,.005)) for p in line]
                parts.append(tube(trim,.012,TRIM,7))
                if self.bright:
                    parts.append(tube([p+Vector((-.006*u,s*.008,.003)) for p in trim],.005,CHROME,5))

    def distant(self):
        # Traffic glass is opaque. Back it with an unbroken inset panel
        # so the thin posts survive and no sky leaks around the windows.
        roof = self.roof(5,7)
        stations = [self.b,(self.b+self.q)*.5,self.q,(self.q+self.p)*.5,
                    self.p,(self.p+self.a)*.5,self.a]
        rows = []
        for y in stations:
            h = self.eave(y)
            rows.append([self.side(y,z)-Vector((.028 if z<h else 0,0,0))
                         for z in (.797,h-.03,h)])
        sides = [sheet(rows,PAINT,(-1,0,0))]
        for s in (-1,1):
            rows = [[self.screen(s,u,t)+Vector((.004,s*.006,0)) for u in (.966,1.043)]
                    for t in np.linspace(0,1,5)]
            sides.append(sheet(rows,PAINT,(0,-s,-1)))
        return [roof]+sides+mirrored(sides)


def replace_trim(p):
    # Keep only the continuous body shell (the piece touching the centre
    # of the floor). Each car supplies its own fascia and glass surrounds
    # at both distances, without the near model's thin overlapping strips.
    return p.z>.205 or abs(p.x)>.25


def seats(parts,seat,pleats):
    x,y,z = seat
    for u in (-x,x):
        # Pleated seat back with raised side bolsters. Roll the shoulders
        # inward just below the tubular head restraint mounts.
        profile = [(-1,-.024),(-.98,.058),(-.87,.096),(-.69,.092),(-.60,.053),
                   (0,.046),(.60,.053),(.69,.092),(.87,.096),(.98,.058),
                   (1,-.024),(.91,-.054),(0,-.064),(-.91,-.054)]
        rings = [(0,.93,0),(.09,1,0)]
        for i in range(pleats):
            rings.extend([(.12+.75*(i+t)/pleats,1-.092*(i+t)/pleats,d)
                          for t,d in [(0,0),(.2,.009),(.85,.009)]])
        rings.extend([(.873,.902,0),(.961,.867,0),(1,.788,0)])
        vs,fs,n = [],[],len(profile)
        for j,(t,width,rib) in enumerate(rings):
            for i,(a,b) in enumerate(profile):
                d = b*(1-.47*smooth(.90,1,t))+(rib if abs(a)<.65 else 0)
                vs.append((u+.262*a*width,y-.185-.123*t+d,z+.491*t-.021))
                if j:
                    a,b = j*n+i,j*n+(i+1)%n
                    fs.append((a-n,b-n,b,a))
        fs.extend([list(range(n)),list(range(j*n,(j+1)*n))])
        parts += [solid(make("seat",vs,fs,SEAT)),
                  box((u,y+.041,z-.051),(.524,.467,.121),SEAT,.048,3,rot=(.073,0,0)),
                  box((u,y-.325,z+.576),(.278,.115,.159),SEAT,.049,4,rot=(.22,0,0))]
        for dx in (-.078,.078):
            parts.append(tube([(u+dx,y-.301,z+.441),(u+dx,y-.322,z+.581)],.009,CHROME))
    parts += [box((0,-.795,.432),(1.282,.471,.162),SEAT,.06,3),
              box((0,-.992,.648),(1.271,.157,.488),SEAT,.062,3,rot=(.239,0,0)),
              box((0,.042,.354),(.154,.66,.085),TRIM,.027),
              turned([(0,.057),(.015,.051),(.048,.019)],12,TRIM,(0,.082,.388),(0,0,1)),
              tube([(0,.082,.424),(0,.033,.566)],.009,RIM),
              turned([(-.021,.014),(-.012,.025),(.013,.024),(.023,0)],
                     14,TRIM,(0,.033,.566),(0,-.26,1))]


def steering(parts,seat,spokes):
    x,y,z = seat
    wheel = Matrix.Translation((-x,y+.312,z+.338)) @ Matrix.Rotation(1.16,4,"X")
    items = [tube([(.177*math.cos(a),.177*math.sin(a),0)
                   for a in np.linspace(0,math.tau,36,False)],.015,TRIM,8,True),
             turned([(-.167,.043),(-.031,.037),(.009,.051),(.022,.042),(.023,0)],
                    18,CABIN,(0,0,0),(0,0,1))]
    for a in spokes:
        items.append(box((.09*math.cos(a),.09*math.sin(a),.002),
                         (.177,.076 if len(spokes)==1 else .043,.032),TRIM,.013,rot=(0,0,a)))
    for o in items:
        o.data.transform(wheel)
    parts.extend(items)


def assemble(parts,panes,wheels):
    for o in parts+panes+wheels:
        if not o.data.polygons[0].use_smooth:
            finish(o,35)
    return join("body",parts),join("glass",panes),join("wheel",wheels)
