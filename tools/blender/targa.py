"""An open, transverse-engined V8 berlinetta. Build with Blender as in carkit.py."""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grand_touring import *

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.17,.73,.316,.215,.213
WIDTH = Curve((-1.99,.786),(-1.981,.808),(-1.93,.829),(-1.46,.853),(-1.19,.86),
              (-.71,.851),(-.32,.831),(.27,.821),(.765,.844),(1.15,.859),
              (1.486,.852),(1.835,.837),(2.047,.823),(2.102,.805),(2.126,.767))
WING = Curve((-1.99,.788),(-1.98,.812),(-1.953,.821),(-1.84,.816),(-1.29,.825),
             (-.798,.822),(-.31,.793),(.378,.761),(.697,.779),(1.064,.797),
             (1.328,.77),(1.698,.685),(1.975,.593),(2.08,.554),(2.126,.526))
DECK = Curve((-1.99,.817),(-1.949,.827),(-1.884,.807),(-1.18,.801),(-.615,.81),
             (.714,.771),(.933,.765),(1.293,.713),(1.652,.646),(1.96,.572),(2.126,.525))
SCOOP = [(-.714,.758,.029),(-.64,.602,.025),(-.408,.601,.06),(.153,.656,.046),
         (.232,.685,.032),(.088,.717,.038),(-.4,.748,.064)]
ARCH = .36
# Extra headroom for the tallest seated character, held by both headers.
HEADER_LIFT = .024


def section(y,level=None):
    """High front wings drop into the spare wheel cover, then flatten out at the nose."""
    w,h,d = WIDTH(y),WING(y),DECK(y)
    low = .14+.148*smooth(-1.47,-1.99,y)+.026*smooth(1.38,1.96,y)
    waist = .464+.015*smooth(-.36,-1.9,y)
    # A progressively steeper chin underneath the tip of the wedge.
    taper = smooth(1.67,2.126,y)
    def p(x,z):
        retreat = taper*(.094*x*x+.245*smooth(.498,.167,z))
        return x,y-retreat,z
    wing = lambda t: waist+(h-waist)*t
    pts = [(0,low),(w-.183,low),(w-.129,low+.014),(w-.092,low+.055),
           (w-.073,low+.108),(w-.034,.369),(w-.009,waist-.041),(w,waist),
           (w-.0007,wing(.115)),(w-.005,wing(.337)),(w-.017,wing(.637)),
           (w-.033,wing(.803)),(w-.053,wing(.92)),(w-.078,wing(.978)),
           (w-.106,h),(w-.14,h+.001),(w-.2,h-.001),
           (.544,.88*h+.12*d),(.477,.2*h+.8*d),(.439,d-.006),(.377,d-.005),
           (.22,d-.002),(0,d)]
    if level:
        pts = [pts[i] for i in ([0,2,7,12,16,19,22] if level=="far" else [0,2,7,14,22])]
    return [p(x,z) for x,z in pts]


def body(parts):
    stations = [-1.99,-1.986,-1.98,-1.963,-1.948,-1.914,-1.862,
                *np.linspace(-1.812,1.933,65),1.983,2.036,2.079,2.103,2.119,2.126]
    cabin = [(-.604,.171),(.602,.171),(.749,1),(-.614,1)]
    cuts = [prism(cabin,"x",-.676,.676,CABIN)]
    # Set back the grille, rear lights and the long blade of the bumper.
    intake = rounded([(-.709,.401),(-.616,.24),(.616,.24),(.709,.401)],.026)
    cuts += [prism(intake,"y",1.886,2.234,TRIM),
             prism(rounded([(-.714,.563),(.714,.563),(.782,.792),(-.782,.792)],.058),
                   "y",-2.018,-1.945,PAINT)]
    hull,skin = shell(section,stations,AXLE,ARCH,.337,cuts,parts,ventilation)
    parts.append(hull)
    parts.append(ribbon(Skin(hull),SIDE_R,[(-.435,.601),(-.447,.752)],.005,TRIM,.002))
    parts.extend(mirrored(parts[-1:]))
    details = []
    # The throat is a dark, backward-sloping slot inside the outer lip.
    details.append(sheet([[(x,y,z) for x in (.715,.784)]
                          for y,z in [(-.631,.616),(-.677,.707),(-.69,.742)]],TRIM,(0,-1,0)))
    details.extend([ribbon(skin,SIDE_R,[(-.799,.466),(.803,.465)],.022,TRIM,.002),
                    ribbon(skin,SIDE_R,[(-1.95,.477),(-1.508,.475)],.022,TRIM,.002),
                    ribbon(skin,SIDE_R,[(1.501,.466),(2.071,.466)],.022,TRIM,.002),
                    ribbon(skin,SIDE_R,[(-.793,.202),(.794,.202)],.105,TRIM,.006),
                    ribbon(skin,SIDE_R,smooth_line([(.68,.775),(.72,.717),(.754,.52),
                                                    (.72,.247),(.674,.237),(-.211,.237),
                                                    (-.361,.359),(-.434,.59)],6),.005,TRIM,.0019),
                    ribbon(skin,SIDE_R,[(-.441,.753),(-.447,.796)],.006,TRIM,.002),
                    box((.84,-.466,.767),(.019,.129,.014),TRIM,.005)])
    for y,z,m,r in [(-.339,.547,CHROME,.017),(1.719,.527,AMBER,.023)]:
        at,n,_ = SIDE_R.shoot(skin,(y,z))
        details.extend([turned([(-.003,r+.003),(.005,r+.003),(.006,0)],16,TRIM,at,n),
                        turned([(.004,r),(.009,r),(.012,r*.76),(.012,0)],16,m,at,n)])
    parts.extend(details+mirrored(details))


def wind(u,t):
    y = .706-.575*t
    z = .756+(.38+HEADER_LIFT)*t+.01*math.sin(math.pi*t)
    return Vector((u*(.724-.136*t),y+(.117-.067*t)*(1-u*u),z+(.014+.024*t)*(1-u*u)))


def rear(u,t):
    return Vector((u*(.672-.102*t),-.612+.031*t-.051*(1-u*u),
                   .792+(.361+HEADER_LIFT)*t+(.018+.019*t)*(1-u*u)))


def side(y,z):
    return Vector((.727-.351*(z-.76)-.024*smooth(-.55,-1.506,y),y,z))


def roll_bar(parts,panes,level=None):
    """Short roof bridge. The flat backlight lies between the two flying buttresses."""
    detail = level is None
    windscreen(parts,panes,wind,PAINT,1,detail,True)
    windscreen(parts,panes,rear,TRIM,-1,detail)
    top = sheet([[(u*(.57+.025*t),-.581+.155*t-.051*(1-u*u),
                   1.153+HEADER_LIFT+.037*(1-u*u)+.007*math.sin(math.pi*t))
                  for u in np.linspace(-1,1,17 if detail else 7)]
                 for t in np.linspace(0,1,7 if detail else 2)],PAINT,(0,0,-1))
    if detail:
        thicken(top,.024)
        parts.extend([tube([wind(u,1) for u in np.linspace(-1,1,22)],.016,TRIM),
                      tube([(0,.17,1.17+HEADER_LIFT),(0,.134,1.079)],.009,TRIM),
                      box((0,.121,1.08),(.191,.034,.064),TRIM,.014,3),
                      box((0,.102,1.08),(.172,.007,.052),RIM,.003)])
    parts.append(top)
    one = []
    # Taper the buttress down to the engine lid, turning its inner edge over the deck.
    stations = [(-1.86,.814,.79),(-1.57,.899,.801),(-1.012,1.027,.81),
                (-.702,1.117,.801),(-.58,1.154,.789),(-.43,1.15,.781)]
    rings = []
    for y,h,low in stations:
        h += HEADER_LIFT*smooth(-1.72,-.58,y)
        p = side(y,h)
        b = side(y,low)
        rings.append([b,p,p-Vector((.056,0,.001)),Vector((.547,y,low-.012))])
    one.append(loft(rings,PAINT))
    if detail:
        # Louvres on the outside of the quarter panels, a fixed glass triangle
        # on each door. Leave the removable top and door glass open.
        shape = rounded([(-.476,.801),(-.525,1.086),(-.651,1.054),(-.981,.882),(-1.014,.821)],.022)
        def panel(y,z):
            return side(y,z)+Vector((.006,0,0))
        one.extend([curved(shape,panel,TRIM,(-1,0,0),.05),
                    tube([panel(*p) for p in resample(shape,.032)],.009,TRIM,6,True)])
        for k in range(17):
            t = k/16
            y,z = -.519-.448*t,1.063-.187*t
            one.append(sheet([[panel(y+.033*v+dy,z+(.823-z-.011*(1-t))*v)+Vector((dx,0,0))
                               for dx,dy in ((.002,-.009),(.014,.004),(.012,.009))]
                              for v in (0,1)],CABIN,(-1,0,0)))
        one += [tube([side(-.446,.78),side(-.428,1.152+HEADER_LIFT)],.016,TRIM),
                tube([side(-.46,.79),side(.344,.757),side(.692,.769)],.009,TRIM)]
        window = []
        side_window(one,window,[(.664,.777),(.367,.772),(.292,1.013)],side)
        panes.extend(window+mirrored(window))
        one += [tube([(.719,.356,.779),(.773,.324,.816),(.81,.324,.895)],.018,TRIM,8),
                box((.844,.302,.895),(.168,.077,.098),TRIM,.031,4,rot=(0,.061,-.19)),
                box((.836,.265,.895),(.145,.013,.081),REFLECTOR,.006,2,rot=(0,.061,-.19))]
    else:
        one.append(sheet([[side(y,z)+Vector((.015,0,0)) for y,z in row] for row in
                          [[(-1,.822),(-.493,.807)],[(-.978,.864),(-.533,1.083)]]],TRIM,(-1,0,0)))
        parts.append(sheet([[(u*.671,y,.812) for u in SIDES] for y in (-.622,.786)],CABIN,(0,0,-1)))
    parts.extend(one+mirrored(one))


def ventilation(parts,skin):
    # Three rows in the spare-wheel lid and inset extractors aft of the pop-ups.
    details = [ribbon(skin,FROM_TOP,rounded([(.494,1.341),(.725,1.341),(.725,1.928),(.494,1.928)],
                                           .014),.006,TRIM,.002,True,.016),
               ribbon(skin,FROM_TOP,[(.441,.854),(.445,1.867),(.438,1.926),(0,1.933)],
                      .005,TRIM,.002,False,.018),
               ribbon(skin,FROM_TOP,[(.61,-.711),(.62,-1.917),(.618,-1.963),(0,-1.966)],
                      .006,TRIM,.002)]
    parts.extend(details+mirrored(details))
    vents = [(-.368,.368,1.586,1.719,4),(-.721,-.499,1.345,1.693,10),(.499,.721,1.345,1.693,10),
             (-.492,.492,-1.497,-.917,17),(-.518,-.251,-.915,-.731,5),(.251,.518,-.915,-.731,5)]
    # Mill a progressively deeper pocket across the door. Its mouth sits just
    # ahead of the rear wheel. Keep the scooped ramp in body colour.
    port = pocket(skin,SIDE_R,rounded(SCOOP,.019),.092,PAINT,.035)
    for v in port.data.vertices:
        x,y,z = v.co
        if x < .814:
            v.co.x += .087*smooth(-.602,.235,y)
    cuts = [port]+mirrored([port])
    for left,right,lo,hi,n in vents:
        line = rounded([(left,lo),(right,lo),(right,hi),(left,hi)],.006,2)
        cuts.append(pocket(skin,FROM_TOP,line,.017,TRIM,.075))
        for y in np.linspace(lo,hi,n,False):
            slat = []
            for t,dz in ((.04,.003),(.13,.006),(.945,-.007)):
                row = []
                for x in np.linspace(left-.001,right+.001,7 if lo<0 else 5):
                    p = FROM_TOP.shoot(skin,(x,y+(hi-lo)*t/n))[0]
                    row.append(p+Vector((0,0,dz)))
                slat.append(row)
            parts.append(sheet(slat,TRIM,(0,0,-1)))
    return cuts


def bumpers(parts,detail=True):
    for s,y,z in [(1,2.19,.454),(-1,-2.06,.459)]:
        path = [Vector(p) for p in mirror_x([(.847,y-.166*s),(.829,y-.074*s),(.791,y-.044*s),
                                             (.681,y-.028*s),(0,y)])]
        if detail:
            path = smooth_line(path,5)
            section = [(z+h,d) for h,d in [(.047,.154),(.051,.031),(.047,.011),
                                             (.034,0),(-.033,.001),(-.051,.021),(-.05,.155)]]
        else:
            section = [(z+.051,.15),(z+.046,0),(z-.05,0),(z-.05,.15)]
        parts.append(rail(path,section,TRIM,s*1.52))


def front(parts):
    details = []
    # Close-set fog lamps in the grille light the road with the pop-ups lowered.
    for z in np.linspace(.252,.389,5):
        w = .607+.46*(z-.246)
        parts.append(box((0,1.974,z),(2*w,.042,.006),RIM,.002,1))
    for x in np.linspace(-.476,.476,9):
        parts.append(box((x,1.981,.319),(.007,.039,.159),RIM,.003,1))
    parts.append(box((0,1.932,.321),(1.32,.052,.171),TRIM,.017))
    details.extend([box((.591,2.003,.323),(.191,.071,.122),TRIM,.019,3),
                    box((.591,2.041,.323),(.166,.031,.102),LAMP,.014,3),
                    box((.633,2.182,.458),(.254,.044,.089),TRIM,.011,3,rot=(0,0,-.077))])
    for x,w,m in ((.568,.083,LAMP),(.68,.134,AMBER)):
        details.append(box((x,2.205-.077*(x-.633),.458),(w,.017,.065),m,.006,2,rot=(0,0,-.077)))
    for x in np.linspace(.524,.66,11):
        details.append(box((x,2.058,.323),(.002,.003,.085),REFLECTOR))
    # The chin returns under both driving lamps and curves up at its ends.
    parts.append(rail(smooth_line(mirror_x([(.772,1.67),(.751,1.907),(.689,2.049),
                                            (.536,2.073),(0,2.099)]),4),
                      [(.233,.245),(.238,.035),(.224,.018),(.171,0),(.163,.029),(.159,.212)],PAINT,1.2))
    details.append(rail([Vector(p) for p in [(.778,1.745),(.754,1.931),(.721,2.049)]],
                        [(.209,.112),(.211,.012),(.273,.002),(.405,-.006),(.441,.014),
                         (.441,.06),(.294,.065)],PAINT,1.3))
    parts.extend(details+mirrored(details))
    plate(parts,2.061,.274,"5928 VX 75")


def rear_lights(parts):
    details = []
    for x,m in ((.5,TAIL),(.683,AMBER)):
        at = (x,-1.951,.678)
        details += [turned([(-.022,.088),(.032,.09),(.049,.084),(.049,0)],32,TRIM,at,(0,-1,0)),
                    turned([(.043,.082),(.053,.081),(.059,.073),(.062,.065),(.064,.037),
                            (.06,.033),(.06,0)],32,m,at,(0,-1,0)),
                    turned([(.059,.032),(.064,.031),(.066,0)],24,
                           TAIL if m==TAIL else REFLECTOR,at,(0,-1,0))]
        for r in (.053,.07):
            details.append(turned([(.061,r+.003),(.066,r+.002),(.062,r)],32,m,at,(0,-1,0)))
    for x in (.406,.496):
        details += exhaust(x,-2.043,.292)
    parts.extend(details+mirrored(details))
    plate(parts,-1.954,.669,"5928 VX 75")


def traffic(level):
    # Rebuild the shell from the same curves. This preserves the open cockpit,
    # wheel cutouts and lights even when there are only a few dozen pixels per car.
    stations = [-1.99,-1.91,-1.34,-.846,-.214,.435,1.08,1.55,1.921,2.126]
    hull,skin = shell(lambda y: section(y,level),stations,AXLE,ARCH,.337,[])
    parts = [hull]
    roll_bar(parts,None,level)
    bumpers(parts,False)
    # Carry the chin back into the wings, including on the very small version.
    parts += [box((0,1.976,.321),(1.39,.191,.187),TRIM,taper=(1.03,1)),
              box((0,1.937,.204),(1.423,.317,.071),PAINT,taper=(.993,.974)),
              box((0,2.081,.271),(.462,.051,.104),TRIM),
              sheet([[(x,-2,z) for x in (-.241,.241)] for z in (.612,.728)],TRIM,(0,1,0))]
    near = level=="far"
    one = []
    for x,m in ((.5,TAIL),(.683,AMBER)):
        one.append(turned([(0,.087),(.01,0)],10,m,(x,-2.006,.678),(0,-1,0)))
    one.extend([box((.639,2.175,.458),(.213,.055,.067),AMBER),
                box((.563,2.205,.458),(.057,.009,.067),LAMP,rot=(.18,0,0)),
                box((.71,1.923,.324),(.069,.281,.191),PAINT,taper=(1.14,1.1)),
                box((.591,2.079,.32),(.161,.04,.109),LAMP,rot=(.287,0,0)),
                sheet([[SIDE_R.shoot(skin,(y,z))[0]+Vector((.008,0,0)) for y,z in row] for row in
                       [[(-.637,.614),(-.21,.648),(.21,.676)],
                        [(-.68,.754),(-.21,.734),(.216,.702)]]],TRIM,(-1,0,0))])
    if near:
        one += [box((.842,.31,.89),(.16,.073,.093),TRIM),
                tube([(.728,.349,.742),(.811,.314,.89)],.023,TRIM,4),
                box((.351,-.377,.909),(.287,.111,.144),ENAMEL,.04,1)]
        for z in (.271,.325,.378):
            parts.append(sheet([[(x,2.09,z+d) for x in (-.48,.48)]
                                 for d in (-.007,.007)],RIM,(0,-1,0)))
    parts += one+mirrored(one)
    for a,b,y1,y2 in [(-.489,.489,-1.51,-.889),(-.719,-.5,1.35,1.68),(.5,.719,1.35,1.68),
                      (-.362,.362,1.585,1.721)]:
        parts.append(sheet([[FROM_TOP.shoot(skin,(x,y))[0]+Vector((0,0,.011))
                             for x in np.linspace(a,b,5)] for y in np.linspace(y1,y2,3)],TRIM,(0,0,-1)))
    return parts


def build():
    parts,panes = [],[]
    body(parts)
    roll_bar(parts,panes)
    bumpers(parts)
    front(parts)
    rear_lights(parts)
    cockpit(parts,.351,-.08,.318,True)
    return assemble(parts,panes,alloy(RADIUS,TIRE_W,LIP,True))


if __name__ == "__main__":
    # Keep the glazed panels and stock wheels but replace the entire decimated shell.
    run(Spec("targa",AXLE,RADIUS,TIRE_W,TRACK,LIP,lambda p: True,lift=.016,far_only=traffic),build)
