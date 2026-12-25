"""Early Citroen GS 1220 Club saloon. See carkit.py for build instructions.
Dimensions from workshop manual 810, normal suspension height.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *

AXLE, TRACK, RADIUS = 1.275, .677, .306
SIDES = (-1, 1)
WIDTH = Curve((-1.96,.731),(-1.66,.779),(-1,.798),(0,.804),(1.35,.8),(1.76,.785),(1.89,.731))
TOP = Curve((-1.96,.895),(-1.83,.919),(-1.36,.903),(-.51,.891),(.75,.884),
            (1.22,.846),(1.71,.769),(1.89,.732))


def shell(parts):
    # A full, high shoulder rolls down to the tucked-in sill. The bonnet
    # falls between the wings, with a shallower lip over the grille.
    vs, fs = [], []
    for j,y in enumerate(np.linspace(-1.96,1.89,68)):
        h,w = TOP(y),WIDTH(y)
        bottom = .184+.112*max(0,abs(y)-1.12)
        dip = .061*smooth(1.48,1.89,y)
        half = [(0,bottom),(w-.133,bottom),(w-.09,bottom+.019),(w-.055,bottom+.064),
                (w-.028,.385),(w-.008,.485),(w,.607),(w-.002,h-.146),
                (w-.01,h-.095),(w-.027,h-.057),(w-.052,h-.024),
                (w-.079,h-.009),(w-.115,h-.005),(w-.147,h-.004),
                (w-.247,h-dip*.37),(.35,h+.006-dip),(.15,h+.01-dip),(0,h+.011-dip)]
        loop = half+[(-x,z) for x,z in reversed(half[1:-1])]
        n = len(loop)
        vs.extend((x,y,z) for x,z in loop)
        if j:
            for i in range(n):
                a,b = j*n+i,j*n+(i+1)%n
                fs.append([a-n,b-n,b,a])
    fs.extend([list(range(n)),list(range(j*n,(j+1)*n))])
    hull = solid(make("shell",vs,fs,PAINT))
    skin = Skin(hull)
    parts.append(hull)
    arch = [(AXLE+.354*math.cos(a),.31+.378*math.sin(a)) for a in np.linspace(0,math.pi,36)]
    skirt = rounded([(-1.645,.12),(-1.638,.402),(-1.61,.426),(-.948,.405),(-.92,.378),(-.91,.12)],.02)
    # Behind the skirt the rear wheel still needs its full travel.
    cuts = [prism([(-1.21,.715),(-.88,.332),(.63,.332),(.734,1),(-1.21,1)],"x",-.677,.677,CABIN)]
    for s in SIDES:
        cuts.extend([prism([(1.63,.105)]+arch+[(.92,.105)],"x",s*.46,s*1,TRIM),
                     prism(skirt,"x",s*.45,s*1,TRIM),
                     prism([(-1.64,.15),(-1.64,.67),(-.91,.67),(-.91,.15)],"x",s*.48,s*.762,TRIM)])
    cut_body(hull,cuts)
    detail = [ribbon(skin,SIDE_R,arch,.018,PAINT,.003,crown=.004),
              ribbon(skin,SIDE_R,[(-1.63,.415),(-1.6,.434),(-.949,.412),(-.924,.388)],.015,PAINT,.003,crown=.004)]
    for line in [[(.739,.876),(.769,.706),(.775,.419),(.726,.252),(-.873,.252),(-.933,.398),
                  (-.972,.663),(-.939,.89)],[(-.18,.88),(-.172,.568),(-.161,.249)]]:
        detail.append(ribbon(skin,SIDE_R,line,.0045,TRIM))
    detail.append(ribbon(skin,SIDE_R,[(-.908,.23),(.905,.23)],.043,TRIM,.005))
    for y in (-.795,-.044):
        detail.extend([box((.789,y,.792),(.023,.136,.045),TRIM,.009),
                       box((.808,y,.8),(.024,.146,.027),CHROME,.008)])
    detail += [tube([(.719,.616,.882),(.825,.576,.966)],.012,CHROME),
               box((.85,.569,.989),(.14,.046,.09),CHROME,.021,3,rot=(0,0,-.18)),
               box((.846,.546,.989),(.122,.009,.071),RIM,.004,rot=(0,0,-.18))]
    parts.extend(detail+mirrored(detail))
    parts.append(turned([(0,.057),(.011,.054),(.016,.043),(.009,.038),(.018,0)],24,CHROME,
                        (.771,-1.7,.734),(1,-.08,.14)))
    for s in SIDES:
        parts.append(ribbon(skin,FROM_TOP,[(s*.569,1.888),(s*.626,1.48),(s*.652,.809)],.006,TRIM))


def cabin(parts, panes):
    # The roof, screens and side lights share their outside edges.
    def side(y,z):
        return Vector((.716-.346*(z-.88)-.05*max(0,-y-1.24),y,z))

    def panel(poly,material):
        v,f,_ = fill(rounded(poly,.013,3),.08)
        o = make("panel",[side(*p) for p in v],f,material)
        if sum(p.normal.x*p.area for p in o.data.polygons)<0:
            o.data.flip_normals()
        return o

    frames, glass = [], []
    for outline in [[(.684,.886),(.254,1.249),(.143,1.271),(-.27,1.28),(-.166,.89)],
                    [(-.222,.89),(-.321,1.28),(-.655,1.275),(-.848,1.25),(-.912,.899)],
                    [(-.977,.902),(-.919,1.229),(-1.651,.93),(-1.594,.915)]]:
        glass.append(panel(outline,GLASS))
        line = [side(*p) for p in rounded(outline,.033,6)]
        frames.extend([tube(line,.014,TRIM,8,True),tube([p+Vector((.012,0,0)) for p in line],.005,CHROME,6,True)])
    for outline in [[(.811,.865),(.324,1.269),(.228,1.257),(.67,.869)],
                    [(-.149,.873),(-.259,1.299),(-.33,1.298),(-.234,.877)],
                    [(-.899,.886),(-.84,1.279),(-.94,1.252),(-.994,.88)],
                    [(-.875,1.262),(-1.806,.908),(-1.641,.895),(-.928,1.208)],
                    [(.33,1.243),(.296,1.288),(-.28,1.327),(-.72,1.314),(-.955,1.255),
                     (-.889,1.229),(-.68,1.266),(.136,1.261)],
                    [(.807,.862),(.686,.897),(-1.76,.92),(-1.82,.885)]]:
        pillar = panel(outline,PAINT)
        thicken(pillar,.025)
        frames.append(pillar)
    frames.append(tube([side(y,z) for y,z in [(.747,.89),(.296,1.268),(.135,1.293),
                       (-.36,1.306),(-.704,1.3),(-.924,1.25),(-1.715,.921)]],.008,CHROME))
    parts.extend(frames+mirrored(frames))
    panes.extend(glass+mirrored(glass))
    us = np.linspace(-1,1,25)
    roofline = Curve((-.938,1.254),(-.69,1.309),(-.3,1.321),(.13,1.311),(.305,1.28))
    roof = sheet([[(u*(side(y,roofline(y)).x+.011),y,roofline(y)+.028*(1-u*u))
                   for u in us] for y in np.linspace(-.938,.305,25)],PAINT,(0,0,-1))
    thicken(roof,.029)
    parts.append(roof)
    for s,y0,y1,z0,z1 in [(1,.788,.292,.886,1.269),(-1,-1.802,-.92,.924,1.25)]:
        def screen(u,t):
            z = z0+(z1-z0)*t
            y = y0+(y1-y0)*t
            return Vector((u*(side(y,z).x-.022),y+s*.063*(1-u*u)*(1-t),
                           z+.027*(1-u*u)*t))
        panes.append(sheet([[screen(u,t) for u in us] for t in np.linspace(0,1,7)],GLASS,(0,-s,0)))
        for t in (0,1):
            parts.append(tube([screen(u,t) for u in us],.018,TRIM))
        for u in SIDES:
            parts.append(tube([screen(u,t) for t in np.linspace(0,1,9)],.024,PAINT))
        if s>0:
            for u in (-.45,.42):
                parts.append(tube([screen(u+v,.072+.066*v)+Vector((0,.009,0))
                                   for v in np.linspace(-.376,.376,12)],.008,TRIM))
    for x in np.linspace(-.194,.194,23):
        parts.append(box((x,.939,.889),(.008,.1,.009),TRIM,.002,rot=(-.06,0,0)))


def ends(parts):
    # Slim bumpers and rubber inserts return along the wings.
    for s,y,z in [(1,1.934,.391),(-1,-2.024,.353)]:
        parts.append(box((0,y,z),(1.552,.134,.109),CHROME,.044,5))
        for k in SIDES:
            parts.extend([box((k*.741,y-s*.143,z),(.089,.349,.102),CHROME,.037,4),
                          box((k*.533,y+s*.052,z),(.055,.058,.127),TRIM,.019)])
    grille = [(-.427,.456),(-.324,.664),(.324,.664),(.427,.456)]
    parts.append(prism(rounded(grille,.015),"y",1.877,1.931,TRIM))
    parts.append(tube([(x,1.934,z) for x,z in rounded(grille,.015)],.009,CHROME,8,True))
    for z in np.linspace(.479,.641,6):
        w = .404-.49*(z-.479)
        parts.append(box((0,1.936,z),(2*w,.012,.005),CHROME,.002))
    for z in (.497,.551):
        for s in SIDES:
            parts.append(box((s*.038,1.952,z+.035),(.105,.022,.021),CHROME,.004,rot=(0,s*.735,0)))
    front = []
    for shape,m in [([(.335,.661),(.438,.734),(.688,.728),(.721,.686),(.726,.516),(.412,.532)],HEAD),
                    ([(.416,.522),(.721,.506),(.714,.459),(.454,.462)],AMBER)]:
        outline = rounded(shape,.022)
        front.extend([prism(outline,"y",1.872,1.924,m),
                      tube([(x,1.926,z) for x,z in outline],.009,CHROME,8,True)])
    # Early GS lamp stacks follow the chamfer of the boot lid.
    for shape,m in [([(.536,.395),(.704,.395),(.694,.647),(.645,.707),(.535,.772)],TRIM),
                    ([(.548,.61),(.685,.61),(.673,.65),(.549,.745)],AMBER),
                    ([(.548,.508),(.69,.508),(.685,.602),(.548,.602)],TAIL),
                    ([(.548,.418),(.692,.418),(.69,.497),(.548,.497)],REFLECTOR)]:
        outline = rounded(shape,.017)
        front.append(prism(outline,"y",-1.945,-1.993 if m==TRIM else -2.004,m))
        if m==TRIM:
            front.append(tube([(x,-2.003,z) for x,z in outline],.009,CHROME,8,True))
    parts.extend(front+mirrored(front))
    parts += [box((0,-1.965,.767),(1.105,.019,.012),CHROME,.005),
              box((0,-1.971,.549),(.568,.025,.173),PAINT,.012),
              box((.406,-1.976,.523),(.192,.02,.046),TRIM,.005),
              lettering("GS 1220 Club",(.406,-1.988,.523),True,PLATE,.028),
              lettering("C I T R O E N",(0,-1.964,.831),True,CHROME,.036),
              turned([(0,.027),(.023,.024),(.025,0)],18,CHROME,(0,-1.961,.428),(0,-1,0)),
              tube([(-.421,-1.699,.221),(-.421,-2.069,.197)],.024,TRIM,14)]
    for y,z,s in [(2.002,.375,1),(-1.994,.549,-1)]:
        parts.extend([box((0,y,z),(.476,.018,.112),TRIM,.005),
                      lettering("8124 LV 75",(0,y+s*.01,z),s<0,PLATE,.082)])


def interior(parts):
    parts += [box((0,.524,.724),(1.35,.372,.191),CABIN,.06),
              box((-.34,.402,.814),(.446,.224,.128),TRIM,.045),
              box((0,-.8,.452),(1.335,.494,.166),SEAT,.062),
              box((0,-1.034,.693),(1.327,.146,.414),SEAT,.058,rot=(.288,0,0)),
              box((0,-1.402,.875),(1.344,.649,.05),CABIN,.019)]
    for x in (-.332,.332):
        parts += [box((x,-.088,.39),(.566,.482,.127),SEAT,.055),
                  box((x,-.329,.685),(.553,.134,.597),SEAT,.059,rot=(.229,0,0))]
        for i in range(6):
            parts.append(box((x,-.269-.018*i,.53+.07*i),(.418,.057,.063),SEAT,.022))
    parts += [tube([(-.332+.18*math.cos(a),.218+.075*math.sin(a),.799+.163*math.sin(a))
                    for a in np.linspace(0,math.tau,36,False)],.015,TRIM,8,True),
              tube([(-.332,.43,.703),(-.332,.218,.799),(-.369,.145,.643)],.029,TRIM,12)]


def wheel():
    tire = [(-.057,.195),(-.074,.243),(-.072,.284),(-.051,.306),(-.024,.306),
            (-.02,.297),(-.016,.306),(.016,.306),(.02,.297),(.024,.306),
            (.051,.306),(.072,.284),(.074,.243),(.057,.195)]
    rim = [(-.057,0),(-.057,.197),(.057,.2),(.063,.194),(.043,.178),
           (.032,.163),(.043,.142),(.053,.133),(.068,.13),(.082,.104),(.092,.055),(.095,0)]
    objs = [lathe(tire,40,lambda i:TIRE),
            lathe(rim,40,lambda i: CHROME if i>=7 else ENAMEL)]
    # Profiles run from the inboard edge to the hubcap.
    for o in objs:
        o.data.flip_normals()
    for a in np.linspace(0,math.tau,12,False):
        objs.append(box((.039,.162*math.cos(a),.162*math.sin(a)),(.012,.023,.042),TRIM,.005,2,rot=(a,0,0)))
    for o in objs:
        finish(o,32)
    return join("wheel",objs)


def build():
    parts,panes = [],[]
    shell(parts)
    cabin(parts,panes)
    ends(parts)
    interior(parts)
    for o in parts:
        finish(o,36)
    return join("body",parts),join("glass",panes),wheel()


if __name__ == "__main__":
    run(Spec("gs",AXLE,RADIUS,.145,TRACK,.198,
             lambda p: abs(p.x)<.666 and -1.32<p.y<.657 and p.z<1.225,lift=.016,disc=ENAMEL),build)
