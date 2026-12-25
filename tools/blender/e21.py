"""European twin-lamp two-door, early eighties. See carkit.py to build."""
import os
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from saloon import *
from classic_wheels import spin, vents

AXLE, TRACK, RADIUS = 1.2815,.697,.295
SEAT_AT = (.339,-.133,.438)
FRONT, BACK = 1.911,-2.222
SIDES = (-1,1)
PLATE_TEXT = "2947 NT 75"
WIDTH = Curve((BACK,.744),(-2.212,.763),(-2.185,.777),(-1.966,.791),
              (-1.32,.797),(-.26,.803),(.66,.801),(1.32,.797),
              (1.758,.788),(1.889,.782),(FRONT,.768))
WAIST = Curve((BACK,.779),(-1.751,.793),(-.503,.797),(.693,.786),(1.52,.766),(FRONT,.744))
TOP = Curve((BACK,.795),(-2.215,.836),(-2.186,.863),(-2.133,.877),
            (-1.576,.927),(-1.246,.929),(-.377,.913),(.721,.896),
            (1.264,.859),(1.702,.808),(1.869,.779),(FRONT,.761))


def nose(x,z):
    # Reverse rake above the bumper and the kicked-in lower apron.
    return FRONT-.083*x*x+.326*(z-.623)-.06*smooth(.414,.22,z)


def boot(x,z):
    return BACK+.07*x*x+.103*(z-.612)+.105*smooth(.474,.24,z)


def project(x,y,z):
    delta = (nose(x,z)-FRONT)*smooth(1.46,FRONT,y)+(boot(x,z)-BACK)*smooth(-1.79,BACK,y)
    return x,y+delta,z


def section(y):
    w,h,b = WIDTH(y),TOP(y),WAIST(y)
    low = .194+.076*smooth(-1.24,BACK,y)+.036*smooth(1.44,FRONT,y)
    edge = w-.088
    front = smooth(.736,1.047,y)
    # Undersill return, subtly convex doors and a knife edge following
    # the entire car from the amber lens to the top of the rear lights.
    half = [(0,low),(w-.132,low),(w-.075,low+.014),(w-.052,low+.041),
            (w-.046,low+.069),(w-.029,.388),(w-.015,.483),(w-.006,.552),
            (w-.003,.647),(w-.004,b-.015),(w,b-.004),(w,b),(w-.003,b+.004)]
    for dx,t in [(.016,.54),(.036,.83),(.054,.946),(.071,.99),(.088,1)]:
        half.append((w-dx,b+(h-b)*t))
    # Dipped bonnet seams and a raised central spear widening towards
    # the scuttle. On the deck lid only the transverse crown remains.
    ridge = .107+.199*smooth(FRONT,.783,y)
    half += [(edge-.046,h-.003),(edge-.064,h-.004),(.566,h+.004),(.474,h+.01),
             (ridge+.041,h+.015),(ridge+.008,h+.016),(ridge-.01,h+.017+.011*front),
             (ridge*.6,h+.021+.011*front),(0,h+.023+.011*front)]
    return half


def shell(parts):
    hull = pressing([BACK,-2.219,-2.211,-2.197,-2.177,-2.14,-2.079,
                     *np.linspace(-2.016,1.768,58),1.821,1.863,1.891,1.905,FRONT],section,project)
    skin = Skin(hull)
    cuts = [prism([(-1.156,1.056),(-1.156,.784),(-.888,.308),(.47,.308),
                   (.692,.834),(.709,1.056)],"x",-.657,.657,CABIN)]
    detail = []
    for axle,rise in [(AXLE,.362),(-AXLE,.32)]:
        arch = [(axle+.364,.241)]
        arch.extend((axle+.35*math.cos(a),.313+rise*math.sin(a)) for a in np.linspace(0,math.pi,36))
        arch.append((axle-.367,.241))
        for s in SIDES:
            cuts.append(prism([(axle+.36,.099)]+arch+[(axle-.36,.099)],"x",s*.43,s*1.1,TRIM))
        detail.append(rolled_edge(skin,arch,.026,.067))
    cut_body(hull,cuts)
    parts.append(hull)
    # Door trailing edge meets the B post. Rubbing strip in three
    # sections, with a second polished line over the rubber insert.
    for path in [[(.672,.89),(.714,.782),(.722,.602),(.709,.296),(.696,.258)],
                 [(-.388,.909),(-.418,.783),(-.425,.62),(-.434,.293),(-.421,.258)]]:
        detail.append(ribbon(skin,SIDE_R,smooth_line(path,5),.005,TRIM,.002))
    detail += [ribbon(skin,SIDE_R,[(-.901,.222),(.906,.222)],.066,TRIM,.003),
               ribbon(skin,SIDE_R,[(-.905,.257),(.907,.257)],.011,CHROME,.005,crown=.002),
               ribbon(skin,SIDE_R,[(y,WAIST(y)-.005) for y in np.linspace(-2.145,1.856,47)],
                      .005,TRIM,.0017)]
    for a,b in [(-2.103,-1.62),(-.944,.931),(1.633,1.777)]:
        detail += [ribbon(skin,SIDE_R,[(a,.532),(b,.532)],.038,TRIM,.006,crown=.007),
                   ribbon(skin,SIDE_R,[(a,.547),(b,.547)],.007,CHROME,.012)]
    handle = rounded([(-.35,.831),(-.317,.814),(-.203,.814),(-.178,.831),
                      (-.173,.868),(-.36,.868)],.013,3)
    detail += [patch("cup",skin,SIDE_R,handle,TRIM,.003,.021),
               box((.798,-.266,.855),(.03,.176,.029),TRIM,.011,3),
               box((.811,-.266,.848),(.007,.139,.007),CHROME,.003)]
    p,n,_ = SIDE_R.shoot(skin,(-.318,.753))
    detail += [turned([(-.003,.016),(.005,.016),(.007,.012),(.007,0)],14,CHROME,p,n),
               tube([p+Vector((.008,0,dz)) for dz in (-.007,.007)],.002,TRIM,5)]
    for path in [[(.613,1.886),(.637,1.419),(.667,.921),(.668,.741)],
                 [(.645,-1.543),(.639,-2.115),(.625,-2.172)]]:
        detail.append(ribbon(skin,FROM_TOP,path,.005,TRIM,.002,step=.016))
    for x in np.linspace(.128,.515,18):
        detail.append(ribbon(skin,FROM_TOP,[(x,.849),(x,.936)],.009,TRIM,.002))
    parts.extend(detail+mirrored(detail))
    parts.append(ribbon(skin,SIDE_R,rounded([(-1.886,.632),(-1.705,.632),(-1.705,.771),
                                              (-1.886,.771)],.027),.005,TRIM,.002,True))
    return skin


EAVE = Curve((-1.539,.919),(-1.167,1.235),(-1.072,1.298),(-.87,1.323),
             (-.458,1.335),(.037,1.327),(.23,1.299),(.345,1.213),(.714,.886))
WINDOWS = [
    [(.598,.914,.025),(.237,1.23,.071),(.155,1.272,.062),(-.406,1.288),(-.389,.927)],
    [(-.446,.928),(-.469,1.288),(-.909,1.278,.113),(-1.18,.994,.131),(-1.088,.939,.028)]]


def side(y,z):
    dz = z-.909
    return Vector((.737-.261*dz-.174*dz*dz-.04*smooth(-.837,-1.55,y)-.013*smooth(.21,.72,y),y,z))


CAB = Canopy((-1.539,-1.072,.23,.714),EAVE,side,.045,(.081,.068),WINDOWS,True)


def cabin(parts,panes,skin):
    CAB.build(parts,panes)
    # The outer edge of the opening returns forward at the foot of the
    # C pillar. Its broad brightwork continues under both windows.
    kink = rounded(WINDOWS[1],.023,4)[10:]
    detail = [tube([side(*p)+Vector((.011,0,0)) for p in resample(kink,.04,False)],.009,CHROME),
              tube([side(-.416-.06*(z-.92),z)+Vector((.009,0,0)) for z in np.linspace(.919,1.295,9)],
                   .014,CHROME,7),
              tube([side(y,.911-.013*y)+Vector((.009,0,0)) for y in np.linspace(-1.106,.655,31)],
                   .008,CHROME)]
    parts.extend(detail+mirrored(detail))
    # Single driver's mirror, attached through the triangular vent frame.
    parts += [panel([(.428,.915),(.626,.903),(.456,1.064)],
                    lambda y,z:Vector((-.006-side(y,z).x,y,z)),(1,0,0),TRIM,.033),
              tube([(-.709,.506,.953),(-.779,.486,.976),(-.836,.469,1.009)],.019,TRIM),
              box((-.864,.469,1.018),(.167,.077,.113),TRIM,.029,4,rot=(0,0,.243)),
              box((-.855,.431,1.018),(.145,.009,.09),REFLECTOR,.004,rot=(0,0,.243))]
    for x in (-.476,.352):
        path = [CAB.screen(1,x+t,.081+.084*t)+Vector((0,.012,.007)) for t in np.linspace(-.358,.358,13)]
        parts += [tube(path,.008,TRIM,6),tube([CAB.screen(1,x+.248,0),path[6]+Vector((0,.012,.006))],.006,TRIM,6)]
    for a,b in [(-1.533,-1.119),(.647,.734)]:
        parts.append(patch("shelf",skin,FROM_TOP,[(-.64,a),(.64,a),(.64,b),(-.64,b)],CABIN,.005,.071))


def grilles(parts):
    def front(x,z,d=.006):
        return (x,nose(x,z)+d,z)

    frame = rounded([(-.762,.534),(-.743,.746),(-.087,.758),(.087,.758),
                     (.743,.746),(.762,.534)],.014,4)
    parts.append(panel(frame,front,(0,-1,0),TRIM,.039))
    detail = []
    for z in np.linspace(.553,.737,10):
        # Tuck the horizontal blades into the lamp sockets.
        end = .684
        if abs(z-.643)<.086:
            end = .391-math.sqrt(.086**2-(z-.643)**2)
        path = [front(x,z,.021) for x in np.linspace(.11,end,6)]
        detail.append(tube(path,.0048,CABIN,6))
    for x in (.154,.229,.278):
        detail.append(tube([front(x,z,.015) for z in (.54,.748)],.004,TRIM,5))
    # Twin chrome surrounds, subtly pinched at the bottom, with deep
    # vertical slats and a dark recess between the metal returns.
    path = rounded([(.005,.537,.022),(.096,.539,.027),(.115,.752,.032),(.005,.754,.02)],.018,6)
    detail += [panel(path,lambda x,z:front(x,z,.035),(0,-1,0),TRIM,.027),
               tube([front(x,z,.034) for x,z in resample(path,.03)],.016,TRIM,8,True),
               tube([front(x,z,.047) for x,z in resample(path,.028)],.01,CHROME,9,True)]
    for i in range(5):
        x = .021+i*.0156
        detail.append(tube([front(x,.552,.039),front(x+.002*i,.739,.039)],.0045,CABIN,6))
    # Turned reflector, retaining ring and slightly quilted circular lens.
    for x in (.391,.573):
        center = (x,nose(x,.643)+.035,.643)
        aim = (x*.053,1,-.116)
        detail += [turned([(-.056,.087),(-.009,.09),(.002,.086),(.004,.072),(-.034,.062)],
                          32,TRIM,center,aim),
                   turned([(-.007,.08),(.005,.081),(.009,.077),(.009,.071),(-.004,.069)],
                          32,CHROME,center,aim),
                   turned([(.004,.072),(.009,.065),(.014,.041),(.017,.018),(.018,0)],
                          32,LAMP,center,aim)]
        for dx in np.linspace(-.063,.063,15):
            h = math.sqrt(.071**2-dx**2)
            path = []
            for dz in np.linspace(-h,h,7):
                d = .019-.014*(dx*dx+dz*dz)/.072**2+.116*dz
                path.append(Vector(center)+Vector((dx,d,dz)))
            detail.append(tube(path,.00092,REFLECTOR,4))
    detail.append(lens(lambda x,z,d:front(x,z,.016+d),[(.694,.55),(.68,.728)],
                       [(.756,.55),(.75,.728)],AMBER,.005,8))
    # Continue the flasher around the wedge-shaped tip of the wing.
    detail.append(sheet([[(x,nose(x,z)+d,z) for x,d in [(a,.017),(.772,.011),(.785,.001),
                                                         (.789,-.017),(.791,-w)]]
                         for z,a,w in [(.55,.756,.103),(.641,.753,.078),(.728,.75,.049)]],AMBER,(-1,-1,0)))
    for z in (.338,.385):
        path = rounded([(.058,z),(.596,z),(.61,z+.027),(.058,z+.027)],.008,3)
        detail.append(panel(path,lambda x,z:front(x,z,.009),(0,-1,0),TRIM,.025))
    parts.extend(detail+mirrored(detail))


def rear(parts):
    def at(x,z,d=.007):
        return x,boot(x,z)-d,z

    path = rounded([(-.763,.644),(.763,.644),(.735,.782),(-.735,.782)],.014,3)
    parts.append(panel(path,at,(0,1,0),TRIM,.044))
    for z in np.linspace(.653,.774,10):
        parts.append(tube([at(x,z,.012) for x in np.linspace(-.338,.338,10)],.0032,CABIN,5))
    parts.append(turned([(-.012,.02),(.008,.02),(.013,.015),(.013,0)],16,CHROME,at(0,.745,.01),(0,-1,.1)))
    detail = []
    for a,b,m in [(.339,.403,REFLECTOR),(.41,.648,TAIL),(.654,.757,AMBER)]:
        detail.append(lens(lambda x,z,d:at(x,z,.013+d),[(a,.65),(a,.776)],
                           [(b,.65),(min(.739,b),.776)],m,.006,12))
    detail += [sheet([[(x,boot(x,z)+d,z) for x,d in [(a,-.014),(.768,-.011),(.781,.003),
                                                      (.786,.032),(.789,w)]]
                      for z,a,w in [(.65,.757,.091),(.705,.749,.08),(.776,.739,.071)]],AMBER,(-1,1,0)),
               tube([at(.635,z,.004) for z in (.781,.816,.853)],.003,TRIM,6),
               tube([at(x,.575,.003) for x in np.linspace(.001,.746,18)],.003,TRIM,6)]
    parts.extend(detail+mirrored(detail))
    parts += [turned([(-.294,.062),(.003,.062),(.008,.056),(.008,0)],18,RIM,(-.534,-2.111,.259),(0,-1,0)),
              tube([(-.534,-2.105,.259),(-.534,-2.286,.246)],.026,CHROME,16),
              turned([(0,.023),(.003,.023),(.003,0)],16,TRIM,(-.534,-2.286,.246),(0,-1,-.06))]


def bumpers(parts):
    for s,y,z in [(1,2.0065,.479),(-1,-2.3485,.525)]:
        half = [(0,y),(.411,y-s*.009),(.694,y-s*.027),(.77,y-s*.047),
                (.798,y-s*.086),(.801,y-s*.159),(.793,y-s*.254),(.789,y-s*.312)]
        path = smooth_line(mirror_x(half[::-1]),4)
        trim = [(z+h,d) for h,d in [(.052,.126),(.051,.032),(.043,.013),(.03,.009),
                                    (-.029,.009),(-.044,.019),(-.052,.049),(-.052,.122)]]
        parts += [rail(path,trim,CHROME,s*1.446),
                  rail(path,[(z+h,d) for h,d in [(.028,.016),(.024,.002),(.017,0),
                                                 (-.017,0),(-.025,.003),(-.029,.022)]],TRIM,s*1.446)]
        parts.append(box((0,y-s*.141,z-.098),(.411,.159,.087),TRIM,.012))
        parts.extend(number_plate(Vector((0,y-s*.056,z-.107)),s<0,TRIM,PLATE,(.475,.107),label=PLATE_TEXT))


def interior(parts):
    seats(parts,SEAT_AT,6)
    steering(parts,SEAT_AT,[-1.571,.164,2.978])
    panel = rounded([(-.589,.723),(-.55,.873),(-.489,.901),(-.086,.892),(.033,.735)],.047)
    parts += [box((0,.521,.733),(1.31,.351,.206),CABIN,.042,3),
              prism(panel,"y",.312,.501,CABIN),box((.336,.341,.763),(.523,.016,.018),RIM,.007),
              box((.066,.329,.718),(.194,.041,.199),TRIM,.012,rot=(.21,0,.16)),
              tube([(0,.189,1.314),(0,.148,1.21)],.01,TRIM),
              box((0,.145,1.217),(.216,.027,.063),TRIM,.012),
              box((0,.131,1.217),(.194,.006,.052),RIM,.002)]
    for x,r in [(-.521,.032),(-.421,.064),(-.262,.064),(-.149,.033)]:
        parts.append(turned([(-.018,r),(.009,r),(.01,r*.88),(.004,0)],20,TRIM,(x,.307,.799),(0,-1,0)))
        parts.append(tube([(x,.295,.799),(x-r*.66,.295,.799+r*.32)],.002,AMBER,5))


def wheel():
    # 13-inch rolled steel rims with dark vent slots and chrome lug caps.
    tire = [(.067,.171),(.08,.191),(.085,.207),(.086,.219),(.0875,.238),
            (.082,.264),(.071,.288),(.056,.295),(.032,.295),(.027,.287),(.022,.295)]
    profile = tire+[(-x,r) for x,r in tire[::-1]]
    out = [spin([(x,r,TIRE if i else None) for i,(x,r) in enumerate(profile)],24),
           spin([(.096,0,None),(.095,.023,TRIM),(.09,.029,CHROME),(.083,.033,CHROME),
                 (.063,.034,TRIM),(.063,.063,RIM),(.067,.072,RIM),(.063,.091,RIM),
                 (.046,.106,RIM)],24),vents(.046,.106,.147,8,.643,RIM,.56),
           spin([(.046,.147,None),(.059,.151,RIM),(.072,.157,RIM),(.076,.163,CHROME),
                 (.074,.17,CHROME),(.067,.176,RIM),(-.067,.176,TRIM),(-.067,0,TRIM)],24)]
    for a in np.linspace(0,math.tau,4,False):
        out.append(spin([(.085,0,None),(.084,.01,CHROME),(.079,.012,CHROME),
                         (.066,.012,TRIM),(.063,.017,TRIM)],6,(.05*math.cos(a),.05*math.sin(a))))
    return out


def distant(level):
    parts = CAB.distant()
    xs = [-.752,-.404,0,.404,.752]
    parts += [sheet([[(x,nose(x,z)+.024,z) for x in xs] for z in (.53,.747)],TRIM,(0,-1,0)),
              sheet([[(x,boot(x,z)-.023,z) for x in xs] for z in (.642,.781)],TRIM,(0,1,0))]
    for s,y,z in [(1,2.0065,.479),(-1,-2.3485,.525)]:
        half = [(.793,y-s*.267),(.799,y-s*.091),(.732,y-s*.026),(0,y)]
        path = mirror_x(half)
        parts += [rail([Vector(p) for p in path],[(z+h,d) for h,d in
                       [(.05,.101),(.05,0),(-.05,0),(-.05,.101)]],CHROME,s*1.446),
                  sheet([[(x,y-s*.047,h) for x in (-.237,.237)] for h in (z-.161,z-.055)],TRIM,(0,-s,0))]
    for s in SIDES:
        for x in (.391,.573):
            parts.append(turned([(0,.077),(.013,.054),(.016,0)],12,LAMP,(s*x,nose(x,.643)+.052,.643),(0,1,-.17)))
        for a,b,lo,hi,m in [(.688,.764,.54,.73,AMBER),(.404,.652,.65,.778,TAIL),(.652,.761,.65,.778,AMBER)]:
            front = lo<.6
            parts.append(sheet([[(s*x,nose(x,z)+.033 if front else boot(x,z)-.037,z)
                                 for x in (a,b)] for z in (lo,hi)],m,(0,-1 if front else 1,0)))
        path = [(.007,.534),(.093,.542),(.113,.75),(.007,.75),(.007,.534)]
        parts += [sheet([[(s*(x+(x-.056)*t),nose(x,z)+.059,z+(z-.643)*t) for x,z in path]
                         for t in (-.14,.11)],RIM,(0,-1,0)),
                  sheet([[(s*x,nose(x,z)+d,z) for x,d in [(.75,.033),(.787,.016),(.795,-.088)]]
                         for z in (.54,.73)],AMBER,(-s,-1,0)),
                  sheet([[(s*x,boot(x,z)+d,z) for x,d in [(.75,-.037),(.781,-.019),(.793,.079)]]
                         for z in (.65,.778)],AMBER,(-s,1,0)),
                  sheet([[(s*.812,y,z) for y in (-.947,.938)] for z in (.514,.551)],TRIM,(-s,0,0))]
    for z in (.338,.385):
        parts.append(sheet([[(x,nose(x,h)+.038,h) for x in xs] for h in (z,z+.024)],TRIM,(0,-1,0)))
    parts.append(box((-.851,.472,1.015),(.192,.074,.114),TRIM))
    return parts


def build():
    parts,panes = [],[]
    skin = shell(parts)
    cabin(parts,panes,skin)
    grilles(parts)
    rear(parts)
    bumpers(parts)
    interior(parts)
    return assemble(parts,panes,wheel())


if __name__ == "__main__":
    run(Spec("e21",AXLE,RADIUS,.175,TRACK,.176,replace_trim,lift=.016,far_only=distant),build)
