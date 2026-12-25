"""Transverse V8 targa, shallow front valance and roof stowed."""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grand_touring import *

AXLE, TRACK, RADIUS, TIRE_W, LIP = 1.17,.73,.316,.215,.21
NOSE,TAIL_Y,ARCH = 2.178,-1.97,.353
WIDTH = Curve((TAIL_Y,.784),(-1.961,.803),(-1.91,.833),(-1.68,.846),(-1.296,.86),
              (-1.085,.859),(-.49,.829),(.27,.818),(.75,.843),(1.19,.858),
              (1.57,.848),(1.898,.816),(2.058,.787),(2.13,.77),(2.17,.734),(NOSE,.707))
WING = Curve((TAIL_Y,.819),(-1.958,.837),(-1.923,.843),(-1.837,.846),(-1.36,.846),
             (-.975,.829),(-.565,.793),(-.39,.781),(.125,.752),(.451,.746),
             (.756,.766),(1.051,.789),(1.251,.786),(1.522,.749),(1.83,.679),
             (2.064,.602),(2.153,.575),(2.174,.559),(NOSE,.542))
DECK = Curve((TAIL_Y,.83),(-1.939,.846),(-1.868,.828),(-1.575,.811),(-1.21,.801),
             (-.656,.795),(.718,.739),(.936,.737),(1.347,.698),(1.829,.616),
             (2.084,.57),(2.151,.556),(NOSE,.541))
WAIST = Curve((TAIL_Y,.467),(-1.215,.472),(-.654,.475),(.73,.473),
              (1.664,.48),(2.124,.499),(NOSE,.519))
# The intake starts as a pinch under the mirror and widens gradually into the haunch.
SCOOP = [(-.755,.735,.035),(-.719,.588,.028),(-.551,.589,.05),(-.145,.604,.042),
         (.329,.642,.063),(.357,.653,.019),(.318,.665,.027),(-.323,.72,.061)]
# Horizontal blanking slots under the number panel, at the base of the tail.
TAIL_SLOT = [(-.341,.34),(.341,.34),(.315,.276),(-.315,.276)]
PLATE_TEXT = "5928 VX 75"


def section(y,level=None):
    """The full-length blade is the widest point of the body.
    Round the wing into the wheel cover, but flatten the panel over the pop-ups.
    """
    w,h,d,waist = WIDTH(y),WING(y),DECK(y),WAIST(y)
    aft = smooth(-1.49,TAIL_Y,y)
    taper = smooth(1.46,NOSE,y)
    base = .144+.095*aft+.045*taper
    def p(x,z):
        # Rake the valance right back to the front axle. Make the final ring
        # planar so the aperture below the hood stays continuous across the car.
        retreat = .64*(.54-z)
        return x,y-taper*retreat+aft*.131*smooth(.434,.236,z),z
    wing = lambda t: waist+(h-waist)*t
    pts = [(0,base),(w-.17,base),(w-.078,base+.009),(w-.048,base+.027),
           (w-.036,base+.043),(w-.029,base+.058),(w-.022,base+.084),
           (w-.015,waist-.118),(w-.009,waist-.049),(w-.005,waist-.016),
           (w-.005,waist-.007),(w,waist),(w-.003,wing(.05)),(w-.009,wing(.22)),
           (w-.019,wing(.461)),(w-.032,wing(.68)),(w-.048,wing(.827)),
           (w-.066,wing(.915)),(w-.087,wing(.97)),(w-.113,h),
           (w-.138,h+.0014),(w-.17,h),(.504,.821*h+.179*d),(.462,.443*h+.557*d),
           (.432,.118*h+.882*d),(.421,d-.004),(.327,d-.003),(.16,d-.001),(0,d)]
    if level:
        pts = [pts[i] for i in ([0,3,7,11,16,19,22,25,28] if level=="far" else [0,3,11,18,28])]
    return [p(x,z) for x,z in pts]


def engine_intake(skin):
    # A true tapered duct. Its inside wall curves into the quarter rather than
    # ending in a straight step across the middle of the door.
    tool = pocket(skin,SIDE_R,rounded(SCOOP,.019),.122,PAINT,.026)
    for v in tool.data.vertices:
        x,y,z = v.co
        if x<.79:
            v.co.x += .117*smooth(-.743,.29,y)**.568
    return tool


def body(parts):
    stations = [TAIL_Y,-1.966,-1.96,-1.941,-1.922,-1.894,-1.845,
                *np.linspace(-1.804,1.932,73),1.978,2.025,2.064,2.096,2.124,2.145,2.16,2.17,2.175,NOSE]
    cabin = [(-.604,.171),(.602,.171),(.729,1),(-.614,1)]
    grille = [(-.688,.514),(.688,.514),(.655,.253,.03),(-.655,.253,.03)]
    lights = [(-.747,.798),(.747,.798),(.761,.562),(-.761,.562)]
    cuts = [prism(cabin,"x",-.676,.676,CABIN),
            prism(rounded(grille,.027),"y",1.883,2.3,TRIM),
            prism(rounded(lights,.055),"y",-2.015,-1.935,PAINT),
            prism(rounded(TAIL_SLOT,.026),"y",-2.015,-1.77,TRIM)]
    hull,skin = shell(section,stations,AXLE,ARCH,.329,cuts,parts,ventilation)
    parts.append(hull)
    face = Skin(hull)
    # Thick rolled lip around the mouth of the duct, finished in body colour.
    one = [ribbon(skin,SIDE_R,rounded(SCOOP,.019),.011,PAINT,.0011,True,.016,crown=.0029)]
    # Turn the mouth forwards and outwards. A straight side view still shows
    # a little of the dark throat at the back of the ramp.
    one.append(sheet([[(x,y+offset,z) for x,offset in [(.712,.11),(.759,.086),(.829,0)]]
                       for y,z in [(-.708,.589),(-.719,.61),(-.744,.717),(-.743,.731)]],
                     TRIM,(-1,-1,0)))
    # Fine black waist channel, separate from the body-colour sill.
    for a,b in [(TAIL_Y+.032,-1.505),(-.849,.847),(1.504,2.131)]:
        path = [(y,WAIST(y)-.011) for y in np.linspace(a,b,13)]
        one.append(ribbon(skin,SIDE_R,path,.017,TRIM,.0028,crown=.001))
    one += [ribbon(skin,SIDE_R,[(-.786,.158),(.786,.158)],.021,TRIM,.002),
            ribbon(skin,SIDE_R,[(-.788,.185),(.788,.185)],.013,PAINT,.002,crown=.002),
            ribbon(skin,SIDE_R,smooth_line([(.68,.754),(.709,.705),(.745,.52),
                                             (.741,.285),(.718,.226),(.664,.215),
                                             (-.263,.215),(-.367,.233),(-.44,.339),
                                             (-.459,.583)],6),.005,TRIM,.0021),
            ribbon(face,SIDE_R,[(-.459,.591),(-.461,.731)],.0045,TRIM,.0018),
            ribbon(skin,SIDE_R,[(-.46,.737),(-.464,.788)],.006,TRIM,.002),
            ribbon(skin,SIDE_R,[(-.531,.755),(-.351,.748)],.017,TRIM,.004,crown=.006)]
    for y,z,m,r in [(-.407,.542,CHROME,.016),(1.785,.537,AMBER,.019)]:
        at,n,_ = SIDE_R.shoot(skin,(y,z))
        one.extend([turned([(-.003,r+.003),(.005,r+.003),(.006,0)],16,TRIM,at,n),
                    turned([(.004,r),(.009,r),(.012,r*.76),(.012,0)],16,m,at,n)])
    # Small coachbuilder plate on the rocker.
    one.append(ribbon(skin,SIDE_R,[(-.642,.267),(-.488,.267)],.023,CHROME,.004))
    one.append(ribbon(skin,SIDE_R,[(-.638,.267),(-.492,.267)],.012,SEAT,.007))
    parts.extend(one+mirrored(one))


def ventilation(parts,skin):
    # The pop-up covers include a blade bank behind each lid.
    details = [ribbon(skin,FROM_TOP,rounded([(.482,1.31),(.716,1.31),(.716,1.903),(.482,1.903)],
                                           .014),.006,TRIM,.002,True,.016),
               ribbon(skin,FROM_TOP,[(.417,.794),(.419,1.931),(.41,1.946),(0,1.951)],
                      .005,TRIM,.002,False,.018),
               ribbon(skin,FROM_TOP,[(.564,-.703),(.565,-1.78),(.541,-1.81),(0,-1.819)],
                      .005,TRIM,.002),
               ribbon(skin,FROM_TOP,[(.486,1.639),(.714,1.639)],.004,TRIM,.002)]
    parts.extend(details+mirrored(details))
    vents = [(-.369,.369,1.526,1.64,4),(-.712,-.486,1.315,1.634,10),(.486,.712,1.315,1.634,10),
             (-.493,.493,-1.456,-.897,18),(-.523,-.247,-.892,-.706,6),(.247,.523,-.892,-.706,6)]
    port = engine_intake(skin)
    cuts = [port]+mirrored([port])
    for left,right,lo,hi,n in vents:
        line = rounded([(left,lo),(right,lo),(right,hi),(left,hi)],.006,2)
        cuts.append(pocket(skin,FROM_TOP,line,.02,CABIN,.066))
        parts.append(ribbon(skin,FROM_TOP,line,.007,TRIM,.002,True))
        for y in np.linspace(lo,hi,n,False):
            slat = []
            for t,dz in ((.1,-.002),(.13,.006),(.24,.0065),(.86,-.009)):
                row = []
                for x in np.linspace(left-.001,right+.001,8 if lo<0 else 6):
                    p = FROM_TOP.shoot(skin,(x,y+(hi-lo)*t/n))[0]
                    row.append(p+Vector((0,0,dz)))
                slat.append(row)
            blade = sheet(slat,TRIM,(0,0,-1))
            finish(blade,14)
            parts.append(blade)
            parts.append(ribbon(skin,FROM_TOP,[(left,y+.006),(right,y+.006)],.0026,SEAT,.007))
    # Small enamel tag at the tip of the nose. Unlettered, like the wheel centres.
    for width,y,length,m,d in [(.041,2.051,.07,TRIM,.004),(.033,2.051,.063,AMBER,.007),
                                (.02,2.053,.022,SEAT,.009)]:
        parts.append(ribbon(skin,FROM_TOP,[(0,y-length/2),(0,y+length/2)],width,m,d))
    return cuts


def wind(u,t):
    y = .692-.605*t
    z = .738+.435*t+.009*math.sin(math.pi*t)
    return Vector((u*(.724-.127*t),y+(.122-.074*t)*(1-u*u),z+(.018+.018*t)*(1-u*u)))


def rear(u,t):
    return Vector((u*(.637-.087*t),-.621+.046*t-.071*(1-u*u),
                   .794+.383*t+(.015+.014*t)*(1-u*u)))


def side(y,z):
    return Vector((.729-.334*(z-.749)-.022*smooth(-.596,-1.508,y),y,z))


def roll_bar(parts,panes,level=None):
    """Thin hook-shaped sail panels sweep down into the rear wings.
    With the top stowed the curved backlight and short transverse hoop stay in place.
    """
    detail = level is None
    windscreen(parts,panes,wind,PAINT,1,detail,True)
    windscreen(parts,panes,rear,TRIM,-1,detail)
    top = sheet([[(u*(.583+.012*t),-.596+.177*t-.066*(1-u*u),
                   1.179+.032*(1-u*u)+.006*math.sin(math.pi*t))
                  for u in np.linspace(-1,1,21 if detail else 7)]
                 for t in np.linspace(0,1,7 if detail else 2)],PAINT,(0,0,-1))
    if detail:
        thicken(top,.024)
        parts.extend([tube([wind(u,1) for u in np.linspace(-1,1,28)],.016,TRIM),
                      tube([(0,.127,1.187),(0,.105,1.088)],.009,TRIM),
                      box((0,.091,1.089),(.191,.034,.064),TRIM,.014,3),
                      box((0,.072,1.089),(.172,.007,.052),RIM,.003)])
    parts.append(top)
    one = []
    # The upper and inner seams have different sweep and taper towards the tail.
    rear_line = Curve((-1.868,.844),(-1.715,.873),(-1.428,.946),(-.773,1.132),
                      (-.619,1.172),(-.558,1.18),(-.435,1.182),(-.42,1.171))
    stations = [-1.868,-1.715,-1.428,-.773,-.619,-.558,-.435,-.42]
    if detail:
        stations = sorted(stations+list(np.linspace(-1.81,-.452,21)))
    rings = []
    for y in stations:
        h = rear_line(y)
        lo = WING(y)-.028
        thickness = min(h-lo,.056)
        x = side(y,h).x
        b = side(y,lo)
        # Rolled edge turns into a nearly vertical wall beside the engine cover.
        if detail:
            rings.append([b,side(y,h-.42*thickness),side(y,h-.12*thickness)-Vector((.004,0,0)),
                          (x-.012,y,h-.024*thickness),(x-.024,y,h),(x-.043,y,h-.003*thickness),
                          (x-.058,y,h-.06*thickness),(x-.062,y,h-.217*thickness),
                          (x-.061,y,h-.56*thickness),(.559,y,lo-.012)])
        else:
            rings.append([b,(x,y,h),(x-.057,y,h),(.559,y,lo-.012)])
    one.append(loft(rings,PAINT))
    if detail:
        # Rounded triangular extractor with vertical satin slats. The outer
        # edge of the rear sail rolls over the perforated panel.
        shape = rounded([(-.478,.808,.023),(-.507,1.104,.032),(-.584,1.096),
                         (-.828,1.018),(-1.028,.93),(-1.093,.852,.035)],.024)
        def panel(y,z):
            return side(y,z)+Vector((.013,0,0))
        one.extend([curved(shape,panel,TRIM,(-1,0,0),.043),
                    tube([panel(*p) for p in resample(shape,.032)],.009,TRIM,6,True)])
        for k in range(19):
            t = k/18
            y,z = -.532-.51*t,1.082-.109*t-.079*t*t
            foot = .824+.036*t
            blade = sheet([[panel(y+.02*v+dy,z+(foot-z)*v)+Vector((dx,0,0))
                           for dx,dy in ((.002,-.012),(.011,.005),(.01,.012))]
                           for v in (0,1)],SEAT,(-1,0,0))
            finish(blade,9)
            one.append(blade)
        one += [tube([side(-.424,.769),side(-.42,1.172)],.017,TRIM),
                tube([side(-.451,.786),side(-.286,.772),side(.118,.754),
                      side(.417,.747),side(.686,.758)],.012,TRIM)]
        window = []
        side_window(one,window,[(.664,.756),(.286,.758),(.251,1.038)],side)
        panes.extend(window+mirrored(window))
        # Tapered mirror shell with its black stalk joining the quarterlight.
        rings = []
        for y,scale in [(.239,.955),(.245,1),(.279,1),(.307,.874),(.325,.6),(.331,.264)]:
            rings.append([(.832+scale*x,y-.13*x,.866+scale*z+.113*x) for x,z in
                          rounded([(-.086,-.041),(.079,-.048),(.088,.045),(-.086,.041)],.027,3)])
        one += [tube([(.715,.314,.761),(.744,.287,.819),(.807,.277,.851)],.022,TRIM,8),
                loft(rings,TRIM),
                box((.832,.238,.866),(.144,.008,.072),REFLECTOR,.004,2,rot=(0,-.116,-.126))]
    else:
        one.append(sheet([[side(y,z)+Vector((.017,0,0)) for y,z in row] for row in
                          [[(-1.076,.845),(-.481,.804)],[(-1.023,.932),(-.524,1.115)]]],TRIM,(-1,0,0)))
        parts.append(sheet([[(u*.669,y,.789) for u in SIDES] for y in (-.622,.707)],CABIN,(0,0,-1)))
    parts.extend(one+mirrored(one))


def bumpers(parts,detail=True):
    # Slender front blade follows the nose between the two painted edges.
    for s,y,z in [(1,2.185,.472),(-1,-2.047,.465)]:
        path = [Vector(p) for p in mirror_x([(.807,y-.171*s),(.793,y-.097*s),(.765,y-.047*s),
                                             (.705,y-.019*s),(.469,y-.005*s),(0,y)])]
        if detail:
            path = smooth_line(path,5)
            section = [(z+h,d) for h,d in [(.041,.125),(.045,.037),(.041,.015),
                                           (.03,0),(.011,-.003),(-.035,.001),
                                           (-.048,.021),(-.046,.125)]]
        else:
            section = [(z+.046,.13),(z+.044,0),(z-.045,0),(z-.045,.13)]
        parts.append(rail(path,section,TRIM,s*1.52))


def lens(x,y,z,w,h,m):
    rows = []
    for i,u in enumerate(np.linspace(-1,1,25)):
        depth = y-.042*w*u+.0012*(i%2)
        rows.append([(x+.5*w*u,depth+.007*(2-u*u-v*v),z+.5*h*v)
                     for v in (-1,-.67,0,.67,1)])
    piece = sheet(rows,m,(0,-1,0))
    finish(piece,4)
    return piece


def front(parts):
    # Keep the grille and both driving lights exposed above the number plate.
    parts.append(box((0,1.912,.343),(1.34,.034,.187),TRIM,.012))
    for z in np.linspace(.269,.411,5):
        parts.append(box((0,1.963,z),(.974,.025,.006),RIM,.002,1))
    for x in np.linspace(-.477,.477,8):
        parts.append(box((x,1.965,.34),(.007,.024,.165),RIM,.002,1))
    # A small abstract pair of chrome vanes on the central grille slats.
    vanes = [prism([(.005,.315),(.046,.361),(.092,.361),(.041,.35)],
                   "y",1.979,1.987,CHROME)]
    parts.extend(vanes+mirrored(vanes))
    one = [box((.573,1.96,.346),(.188,.082,.139),TRIM,.022,3),
           box((.573,2.001,.346),(.168,.016,.096),RIM,.008,2),
           lens(.573,2.011,.346,.155,.086,LAMP),
           box((.589,2.172,.471),(.254,.025,.085),TRIM,.012,3,rot=(0,0,-.08))]
    for x,w,m in ((.524,.083,REFLECTOR),(.646,.142,AMBER)):
        one.append(lens(x,2.188-.08*(x-.589),.47,w,.062,m))
    # Short rolled edge, blended into the valance below the driving lights.
    path = smooth_line(mirror_x([(.793,1.537),(.784,1.688),(.757,1.832),
                                 (.714,1.936),(.684,1.969),(.554,1.981),(0,1.986)]),5)
    parts.append(rail(path,[(.214,.073),(.208,.027),(.201,.003),(.19,0),
                            (.181,.008),(.18,.072)],PAINT,1.25))
    parts.append(rail(path,[(.181,.005),(.181,.087),(.171,.087),(.17,.012)],TRIM,1.25))
    parts.extend(one+mirrored(one))
    parts.extend(number_plate(Vector((0,2.006,.212)),False,TRIM,PLATE,(.368,.076),RIM,PLATE_TEXT))


def rear_lights(parts):
    # The four lenticular lenses sit in a single inset across the tail, flush
    # with the lip of the boot. Amber outer rings carry clear reverse centres.
    one = []
    for x,m in ((.501,TAIL),(.669,AMBER)):
        at = (x,-1.925,.679)
        one.extend([turned([(-.022,.083),(.034,.083),(.047,.079),(.047,0)],32,TRIM,at,(0,-1,0)),
                    turned([(.043,.077),(.05,.076),(.056,.067),(.059,.045),(.059,.033),
                            (.058,0)],32,m,at,(0,-1,0)),
                    turned([(.059,.032),(.063,.031),(.064,0)],24,
                           TAIL if m==TAIL else REFLECTOR,at,(0,-1,0))])
        for r in (.048,.058,.069):
            one.append(turned([(.055,r+.003),(.06,r+.001),(.057,r)],24,m,at,(0,-1,0)))
    # Paired pipes in a dark cutout with a shrouded transverse silencer.
    for x in (.408,.496):
        one += exhaust(x,-2.038,.269)
    one.extend([box((.452,-1.907,.285),(.213,.1,.132),TRIM,.031,3),
                box((.444,-1.946,.375),(.218,.014,.026),TAIL,.006)])
    parts += [box((0,-1.845,.224),(.739,.157,.094),TRIM,.038,3),
              box((0,-1.876,.304),(.627,.029,.056),TRIM,.014)]
    for x in np.linspace(.016,.29,9):
        one.append(box((x,-1.908,.305),(.006,.037,.046),CABIN))
    parts.extend(one+mirrored(one))
    plate(parts,-1.949,.683,PLATE_TEXT)


def star_wheel():
    # The five forged lobes have broad feet that curve into the inner barrel.
    # A rolled edge, five recessed bolt seats and shallow centre complete the dish.
    tire = [(.087,.205),(.103,.222),(.108,.256),(.105,.282),(.089,.306),(.067,.316),
            (.036,.316),(.033,.31),(.03,.316)]
    tire += [(-x,r) for x,r in reversed(tire)]
    parts = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(tire)],24),
             spin([(.023,0,None),(.021,.116,RIM),(.015,.133,RIM),(-.02,.134,TRIM),
                   (-.033,.167,TRIM),(.063,.169,TRIM),(.065,.183,PLATE),(.078,.19,PLATE),
                   (.088,.192,PLATE),(.096,.205,CHROME),(.098,.211,PLATE),
                   (-.088,.211,TRIM),(-.088,0,TRIM)],24),
             spin([(.098,0,None),(.098,.022,AMBER),(.099,.026,CHROME),(.097,.03,TRIM),
                   (.092,.037,PLATE),(.091,.077,PLATE),(.081,.082,ENAMEL),(.018,.082,TRIM)],24)]
    for a in np.linspace(math.pi/2,math.pi*2.5,5,False):
        outline = [(.053,-.048),(.088,-.039),(.134,-.029),(.159,-.037),(.166,-.05),
                   (.18,0),(.166,.05),(.159,.037),(.134,.029),(.088,.039),(.053,.048)]
        blade = prism(rounded(outline,.008,1),"x",.04,.09,PLATE)
        for v in blade.data.vertices:
            v.co.x += .005*math.sin((v.co.y-.052)*23)-.022*smooth(.102,.182,v.co.y)
        blade.data.transform(Matrix.Rotation(a,4,"X"))
        parts.append(blade)
        centre = (.054*math.cos(a),.054*math.sin(a))
        parts += [spin([(.098,0,None),(.098,.009,CHROME),(.094,.011,RIM),(.091,.011,RIM)],6,centre),
                  spin([(.095,.01,None),(.094,.015,TRIM),(.089,.016,ENAMEL)],10,centre)]
    for o in parts:
        finish(o,34)
    return join("wheel",parts)


def trim_cockpit(parts):
    # The low sills and open roof expose the console and seat backs even in
    # the standard chase camera. Add the inset gate and switch row at hand level.
    for x in (-.032,0,.032):
        parts.append(box((x,.122,.431),(.008,.099,.003),TRIM,.001,1))
    parts.append(box((0,.121,.431),(.076,.009,.004),TRIM,.001,1))
    for x in (-.049,.049):
        parts.append(box((x,-.017,.416),(.04,.081,.017),SEAT,.006))
        for y in (-.038,-.014,.011):
            parts.append(box((x,y,.427),(.026,.009,.013),RIM,.003,1))
    details = [tube([(.58,-.514,.789),(.615,-.527,.726),(.625,-.424,.451),
                     (.609,-.325,.338)],.018,TRIM,7),
               box((.615,-.504,.722),(.057,.025,.034),RIM,.005),
               box((.136,-.238,.322),(.032,.039,.079),TRIM,.007,2,rot=(.16,0,0)),
               box((.134,-.244,.363),(.027,.024,.012),RIM,.003,1),
               tube([(.581,-.313,.766),(.596,-.264,.66),(.611,-.228,.511),
                     (.599,-.18,.333)],.006,SEAT,6)]
    for x in (.568,.593):
        details.append(tube([(x,-.493,.783),(x,-.547,.781)],.006,TRIM,6))
    parts.extend(details+mirrored(details))


def traffic(level):
    # Rebuild with the same silhouette and wheel openings. The glazed panels
    # are reused directly and the sunken fittings become low-cost inserts.
    near = level=="far"
    stations = [TAIL_Y,-1.899,-1.34,-.846,-.214,.435,1.08,1.55,1.921,NOSE]
    hull,skin = shell(lambda y: section(y,level),stations,AXLE,ARCH,.329,[])
    parts = [hull]
    roll_bar(parts,None,level)
    bumpers(parts,False)
    def apron(x,z,d=.0):
        return x,NOSE-.64*(.54-z)+.012+d,z
    parts += [sheet([[apron(k*x,z) for k in SIDES] for x,z in [(.656,.25),(.69,.427)]],TRIM,(0,-1,0)),
              box((0,2.01,.211),(.37,.042,.082),TRIM),
              sheet([[(x,-1.989,z) for x in (-.241,.241)] for z in (.612,.728)],TRIM,(0,1,0)),
              box((0,-1.904,.295),(.624,.09,.089),TRIM)]
    one = []
    for x,m in ((.501,TAIL),(.669,AMBER)):
        one.append(turned([(0,.081),(.01,0)],10,m,(x,-1.978,.679),(0,-1,0)))
    one.extend([sheet([[(x,2.201,z) for x in (.49,.718)] for z in (.441,.504)],AMBER,(0,-1,0)),
                sheet([[apron(x,z,.009) for x in (.496,.657)] for z in (.29,.386)],LAMP,(0,-1,0)),
                sheet([[SIDE_R.shoot(skin,(y,z))[0]+Vector((.008,0,0)) for y,z in row] for row in
                       [[(-.714,.588),(-.21,.599),(.298,.64)],
                        [(-.738,.737),(-.21,.71),(.298,.668)]]],TRIM,(-1,0,0))])
    if near:
        one += [box((.842,.31,.89),(.16,.073,.093),TRIM),
                tube([(.728,.349,.742),(.811,.314,.89)],.023,TRIM,4),
                box((.351,-.377,.909),(.287,.111,.144),ENAMEL,.04,1)]
        for z in (.273,.316,.359,.402):
            parts.append(sheet([[apron(x,z+d,.009) for x in (-.48,.48)]
                                 for d in (-.007,.007)],RIM,(0,-1,0)))
        for a,b in [(-.828,.828),(-1.921,-1.517),(1.519,2.056)]:
            one.append(sheet([[SIDE_R.shoot(skin,(y,WAIST(y)+d))[0]+Vector((.006,0,0))
                               for y in np.linspace(a,b,7)] for d in (-.02,0)],TRIM,(-1,0,0)))
    parts += one+mirrored(one)
    for a,b,y1,y2 in [(-.489,.489,-1.456,-.897),(-.712,-.486,1.315,1.634),(.486,.712,1.315,1.634),
                      (-.369,.369,1.526,1.64)]:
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
    trim_cockpit(parts)
    return assemble(parts,panes,star_wheel())


if __name__ == "__main__":
    run(Spec("targa",AXLE,RADIUS,TIRE_W,TRACK,LIP,lambda p: True,
             lift=.025,far_only=traffic,disc=PLATE),build)
