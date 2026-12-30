"""Formers, glazing and fittings for the two low, wide sports cars."""
from carkit import *
from classic_wheels import spin

SIDES = (-1, 1)


def loft(sections, material):
    """Skin closed sections in order. Connect corresponding points at rounded corners."""
    n = len(sections[0])
    faces = [[i+k, i+(k+1)%n, i+(k+1)%n+n, i+k+n]
             for i in range(0,(len(sections)-1)*n,n) for k in range(n)]
    end = (len(sections)-1)*n
    faces += [list(range(n)), list(range(end,end+n))]
    return solid(make("loft", [p for row in sections for p in row], faces, material))


def plate(parts,y,z,label):
    parts.extend(number_plate(Vector((0,y,z)),y<0,TRIM,PLATE,(.466,.103),edge=RIM,label=label))


def exhaust(x,y,z):
    return [turned([(-.295,.039),(-.01,.039),(.006,.036),(.006,.032),(-.045,.032)],18,
                   CHROME,(x,y,z),(0,-1,0)),
            turned([(0,.033),(.002,0)],18,TRIM,(x,y+.042,z),(0,-1,0))]


def cockpit(parts,x,y,z,open_top,dash_end=.68,spokes=None,console=TRIM,leather=None,ahead=0,lean=.15,hoop=(TRIM,.165,.015)):
    """Low bucket seats built around the driver's hip point. Front of car = +Y. dash_end: how far the dash reaches ahead of the hips.
    spokes, console, leather: the materials of the steering wheel's spokes, of the box between the seats and of the seats themselves.
    ahead: by how much the wheel, the dash and the gear lever stand further ahead than usual. lean: by how much the backrest leans back over its height.
    hoop: material, radius and thickness of the steering wheel's rim. The driver's hands lie on one of .165."""
    upholstery = leather if leather is not None else ENAMEL if open_top else SEAT
    for s in SIDES:
        rings = []
        # Raised shoulders at the sides and narrow vertical flutes in the centre.
        profile = [(-.257,-.025),(-.26,.035),(-.23,.112),(-.205,.125),(-.175,.105)]
        for i in range(8):
            c = -.14+.04*i
            profile += [(c-.018,.056),(c,.065),(c+.018,.056)]
        profile += [(.175,.105),(.205,.125),(.23,.112),(.26,.035),(.257,-.025),
                    (.213,-.056),(0,-.071),(-.213,-.056)]
        for t,scale in [(0,.94),(.16,1),(.41,.961),(.81,.939),(.95,.918),(1,.788)]:
            rings.append([(s*x+u*scale, y-.138-lean*t+v*(1-.46*t),z-.036+.535*t)
                          for u,v in profile])
        parts.extend([loft(rings,upholstery),
                      box((s*x,y+.105,z-.097),(.51,.486,.119),upholstery,.05,3,rot=(.13,0,0)),
                      box((s*x,y-.15-lean,z+.59),(.293,.121,.155),upholstery,.056,4,rot=(lean-.01,0,0))])
        parts += [box((s*.656,y+.096,z+.24),(.08,.674,.069),upholstery,.03,2),
                  box((s*.651,y+.2,z+.307),(.097,.049,.12),TRIM,.013,2)]
        for k in SIDES:
            parts.extend([tube([(s*x+k*.071,y-.146-lean*.77,z+.411),(s*x+k*.071,y-.149-lean,z+.59)],.009,RIM),
                          box((s*x+k*.229,y+.11,z-.044),(.082,.44,.101),upholstery,.039,3,rot=(.13,0,0))])
    h, y = z+.38, y+ahead
    dash = [(-.667,h-.122),(-.668,h+.045),(-.569,h+.055),(-.522,h+.126),
            (-.197,h+.126),(-.146,h+.066),(.657,h+.053),(.667,h-.123)]
    parts.extend([prism(rounded(dash,.046),"y",y+.414,y+dash_end,CABIN),
                  box((.261,y+.408,h-.046),(.764,.015,.013),RIM,.004),
                  box((0,y+.151,z+.001),(.171,.696,.193),console,.039),
                  box((0,y+.202,z+.105),(.117,.136,.013),RIM,.005),
                  tube([(0,y+.228,z+.097),(0,y+.18,z+.261)],.008,CHROME),
                  turned([(-.023,.014),(-.014,.024),(.009,.024),(.021,.017),(.024,0)],14,
                         TRIM,(0,y+.18,z+.252),(0,-.216,1))])
    for u,r in [(-.46,.058),(-.331,.058),(-.211,.032),(-.066,.034),(.033,.034),(.132,.034)]:
        at = (u,y+.414,h+(.041 if u<-.15 else 0))
        parts.extend([turned([(-.01,r),(.007,r),(.011,r-.003),(.009,r-.006)],20,CHROME,at,(0,-1,0)),
                      turned([(0,r-.004),(.007,0)],20,TRIM,at,(0,-1,0)),
                      tube([(at[0],at[1]-.009,at[2]),(at[0]-.67*r,at[1]-.009,at[2]+.35*r)],.002,PLATE,5)])
    wheel = Matrix.Translation((-x,y+.303,z+.379)) @ Matrix.Rotation(1.121,4,"X")
    hand = [tube([(hoop[1]*math.cos(a),hoop[1]*math.sin(a),0) for a in np.linspace(0,math.tau,36,False)],
                 hoop[2],hoop[0],8,True),turned([(-.185,.044),(-.019,.043),(.022,.048),(.026,0)],
                 18,CABIN,(0,0,0),(0,0,1))]
    for a in (.135,math.pi-.135,-math.pi/2):
        hand.append(box((.095*math.cos(a),.095*math.sin(a),0),(.137,.03,.013),
                        spokes if spokes is not None else RIM if open_top else SEAT,.005,rot=(0,0,a)))
    for piece in hand:
        piece.data.transform(wheel)
    parts.extend(hand)


def alloy(radius,width,rim,star):
    """Turned rim, sloping barrel, recessed brake disc and five bolt seats."""
    w = width/2
    tire = [(w*.77,rim-.005),(w*.94,rim+.008),(w*.987,rim+.019),(w,radius*.817),
            (w*.956,radius*.905),(w*.819,radius*.982),(w*.685,radius),(.032,radius),
            (.029,radius-.006),(.025,radius)]
    tire += [(-x,r) for x,r in reversed(tire)]
    parts = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(tire)],24)]
    # Only the rolled flange is polished. Keep the dark barrel visible through the spokes.
    parts.append(spin([(.025,0,None),(.025,.123,CABIN),(.015,.133,RIM),
                       (-.013,.134,TRIM),(-.027,rim-.023,TRIM),
                       (w*.586,rim-.023,TRIM),(w*.731,rim-.016,RIM),(w*.738,rim-.009,RIM),
                       (w*.82,rim-.005,CHROME),(w*.84,rim+.001,CHROME),
                       (-w*.83,rim+.001,TRIM),(-w*.83,0,TRIM)],24))
    dish = w*.74
    parts.append(spin([(dish+.011,0,None),(dish+.011,.024,TRIM),(dish+.009,.028,CHROME),
                       (dish,.035,RIM),(dish,.066,RIM),(dish-.006,.072,RIM),
                       (.018,.072,TRIM)],24))
    if star:
        for a in np.linspace(math.pi/2,math.pi*2.5,5,False):
            # Taper the spoke into a broad bifurcated foot at the rim.
            line = [(.052,-.044),(.083,-.035),(.145,-.021),(.186,-.033),
                    (.194,0),(.186,.033),(.145,.021),(.083,.035),(.052,.044)]
            spoke = prism(rounded(line,.009,2),"x",dish-.031,dish-.002,RIM)
            for v in spoke.data.vertices:
                v.co.x += .009*math.sin((v.co.y-.052)*23)-.012*smooth(.107,.188,v.co.y)
            spoke.data.transform(Matrix.Rotation(a,4,"X"))
            parts.append(spoke)
    else:
        from classic_wheels import vents
        parts.append(spin([(dish,.066,None),(dish-.005,.086,RIM),(dish-.018,.109,RIM)],24))
        parts.append(vents(dish-.018,.109,rim-.026,8,.64,RIM,.67))
        parts.append(spin([(dish-.018,rim-.026,None),(dish-.012,rim-.016,RIM)],24))
    for a in np.linspace(0,math.tau,5,False):
        centre = (.05*math.cos(a),.05*math.sin(a))
        parts += [spin([(dish+.011,0,None),(dish+.011,.009,CHROME),(dish+.008,.011,RIM),
                        (dish,.011,RIM)],6,centre),
                  spin([(dish+.004,.01,None),(dish+.004,.015,TRIM),(dish-.003,.016,RIM)],10,centre)]
    for o in parts:
        finish(o,34)
    return join("wheel",parts)
