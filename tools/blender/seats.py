"""Seats and steering wheels shared by several cars."""
from carkit import *


def seats(parts,seat,pleats,bench=0):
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
    parts += [box((0,-.795+bench,.432),(1.282,.471,.162),SEAT,.06,3),
              box((0,-.992+bench,.648),(1.271,.157,.488),SEAT,.062,3,rot=(.239,0,0)),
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


def seating(parts,x,y,z,bench):
    """Pleated cloth seats with head restraints, a bench, a steering wheel with two spokes and the gear lever, for a small hatchback."""
    fabric,w,h = SEAT,.257,.558
    for u in (-x,x):
        parts.append(box((u,y+.034,z-.074),(w*2,.412,.12),fabric,.053,3))
        for k in range(7):
            parts.append(box((u+w*(k-3)*.204,y-.177,z+.207),(w*.205,.079,.367),
                             fabric,.017,2,rot=(.218,0,0)))
        parts.append(box((u,y-.212,z+.204),(2*w,.108,h),fabric,.048,4,rot=(.218,0,0),taper=(.87,1)))
        parts.append(box((u,y-.298,z+.583),(.294,.112,.166),fabric,.047,3,rot=(.162,0,0)))
        for dx in (-.081,.081):
            parts.append(tube([(u+dx,y-.274,z+.433),(u+dx,y-.296,z+.573)],.008,RIM))
    parts += [box((0,bench,z-.034),(4.23*w,.407,.124),fabric,.046,3),
              box((0,bench-.201,z+.209),(4.23*w,.123,.439),fabric,.048,3,rot=(.216,0,0))]
    wheel = Matrix.Translation((-x,y+.312,z+.338)) @ Matrix.Rotation(1.086,4,"X")
    for p in [tube([(.171*math.cos(a),.171*math.sin(a),0) for a in np.linspace(0,math.tau,32,False)],
                   .016,TRIM,8,True),
              box((0,0,0),(.338,.042,.022),TRIM,.01),
              turned([(-.218,.026),(-.006,.032),(.008,.047),(.026,.039),(.026,0)],
                     18,TRIM,(0,0,0),(0,0,1))]:
        p.data.transform(wheel)
        parts.append(p)
    parts += [tube([(0,y+.178,.261),(0,y+.083,.527)],.009,CHROME),
              turned([(-.026,.018),(-.012,.025),(.013,.023),(.018,0)],12,TRIM,
                     (0,y+.083,.527),(0,-.24,1))]
