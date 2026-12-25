"""Noses, tail panels and bumper sections for the passenger cars in classics.py."""
from carkit import (AMBER, CHROME, ENAMEL, LAMP, PAINT, PLATE, REFLECTOR,
                    RIM, SEAT, TAIL, TRIM, Vector, lettering, math,
                    np, number_plate, rail, rounded, tube, turned)

SIDES = (-1, 1)


class End:
    """Local coordinates on the front or rear panel. Depth is positive outwards."""

    def __init__(self, c, parts, sign):
        self.c, self.parts, self.s = c, parts, sign
        self.y = c.f if sign > 0 else c.b

    def at(self, x, z, depth):
        w = self.c.w
        setback = .018*(x/w)**2 + .068*(max(0, abs(x)-w+.164)/.126)**2
        return Vector((x, self.y+self.s*(depth-setback), z))

    def band(self, x, z, width, height, depth, material, thickness=.016, bevel=.004):
        """A raised, round-edged strip that continues around the panel corners."""
        p = x-width/2
        q = x+width/2
        xs = list(np.linspace(p, q, max(2, 1+math.ceil(width/.095))))
        for side in SIDES:
            for dx in (.15, .12, .09, .06, .03):
                a = side*(self.c.w-dx)
                if p+.01 < a < q-.01 and all(abs(a-t)>.009 for t in xs):
                    xs.append(a)
        path = [self.at(t, z, depth).xy for t in sorted(xs)]
        h = height/2
        r = min(bevel, thickness*.44, h*.83)
        loop = [(z-h, thickness), (z-h, r), (z-h+r, 0), (z+h-r, 0), (z+h, r), (z+h, thickness)]
        self.parts.append(rail(path, loop, material, 0))

    def line(self, points, depth, r, material, closed=False):
        self.parts.append(tube([self.at(x, z, depth) for x, z in points], r, material, 6, closed))

    def stud(self, x, z, depth, r, material):
        self.parts.append(turned([(-.007,r), (0,r), (.003,r*.78), (.004,0)],
                                 12, material, self.at(x,z,depth), (0,self.s,0)))

    def plate(self, z, depth):
        back = self.s < 0
        self.parts.extend(number_plate(self.at(0,z,depth), back, TRIM, PLATE, (.455,.112),
                                       edge=RIM, label=self.c.plate))
        for s in SIDES:
            self.stud(.211*s,z,depth+.005,.004,CHROME)

    def badge(self, text, x, z, size, inset=False):
        if inset:
            self.band(x,z,len(text)*size*.62,.049,.015,TRIM,.019)
        obj = lettering(text,(x,self.y,z),self.s < 0,PLATE if inset else CHROME,size)
        for v in obj.data.vertices:
            v.co.y = self.at(v.co.x,z,.017 if inset else .007).y
        self.parts.append(obj)

    def bumper(self, z, h, reach, material):
        # A horizontal return follows the wing, rolled lip on top, deeper lower skirt.
        w, s = self.c.w, self.s
        # Especially on the R5, the wheel is almost at the end of the car.
        reach = min(reach, abs(self.y)-self.c.axle-self.c.radius-.067)
        corner = min(.063, reach-.025)
        right = [(0,.106),(.30,.105),(w-.265,.092),(w-.154,.081)]
        for a in np.linspace(0, math.pi/2, 8):
            right.append((w-.129+.125*math.sin(a), -corner+(.076+corner)*math.cos(a)))
        right.append((w-.004,-reach))
        path = [Vector((x,self.y+s*d)) for x,d in
                [(-x,d) for x,d in right[:0:-1]]+right]
        def layer(profile, mat):
            self.parts.append(rail(path,[(z+t*h,d) for t,d in profile],mat,0))
        layer([(-.50,.071),(-.50,.030),(-.47,.014),(-.38,.006),(-.15,.001),
               (.31,0),(.43,.005),(.49,.016),(.50,.034),(.47,.080),(.37,.087)],material)
        if self.c.name == "w123":
            layer([(-.20,.006),(-.20,-.003),(-.14,-.011),(.13,-.011),(.21,-.006),(.21,.006)],TRIM)
        elif self.c.name == "renault5":
            for v in (-.11, .0, .11, .22):
                layer([(v-.018,.004),(v-.014,-.002),(v+.014,-.002),(v+.021,.003)],TRIM)
        else:
            layer([(-.14,.005),(-.12,-.004),(-.08,-.008),(.09,-.008),(.13,-.004),(.14,.004)],TRIM)
            layer([(.318,.003),(.323,-.003),(.362,-.003),(.372,.003)],CHROME)

    def optic(self, x, z, r, depth):
        # Painted bucket, stainless surround and a fluted, convex lens.
        for profile, mat in [
                ([(-.045,r+.012),(-.008,r+.012),(0,r+.007),(0,r-.004)],TRIM),
                ([(-.009,r+.007),(.001,r+.005),(.003,r),(.001,r-.006)],CHROME),
                ([(0,r),(.004,r*.82),(.010,r*.48),(.013,0)],LAMP)]:
            self.parts.append(turned(profile,32,mat,self.at(x,z,depth),(0,1,0)))
        for i in range(-5,6):
            u = i/6
            h = math.sqrt(1-u*u)*r*.9
            self.parts.append(tube([self.at(x+r*u,z+t*h,depth+.014-.013*(u*u+(t*h/r)**2))
                                    for t in (-1,-.5,0,.5,1)],.0008,ENAMEL,4))

    def rectangular_lamp(self, x, z, w, h):
        self.band(x,z,w+.023,h+.024,.035,TRIM,.055,.009)
        self.band(x,z,w+.012,h+.012,.039,CHROME,.016)
        self.band(x,z,w,h,.043,LAMP,.017,.007)
        for t in np.linspace(-.44,.44,13):
            self.band(x+w*t,z,.0018,h-.018,.045,ENAMEL,.005)
        self.band(x,z-h*.13,w-.009,.005,.046,REFLECTOR,.006)

    def lozenge(self, z, depth):
        for a in (.034,.022):
            self.line([(0,z+a*1.52),(a,z),(0,z-a*1.52),(-a,z)],depth,.004,CHROME,True)


def star(e, z, depth, r):
    e.line([(r*math.cos(t),z+r*math.sin(t)) for t in np.linspace(0,math.tau,28,False)],
           depth,.0035,CHROME,True)
    for t in np.linspace(0,math.tau,3,False):
        e.line([(0,z),(r*math.sin(t),z+r*math.cos(t))],depth,.0045,CHROME)


def mercedes(f, b):
    # Pre-facelift European W123, round optics behind a rectangular surround.
    for e in (f,b):
        e.bumper(.411,.118,.392,CHROME)
    f.plate(.385,.125)
    f.band(0,.669,.614,.337,.044,TRIM,.073,.017)
    for x in np.linspace(-.277,.277,24):
        f.band(x,.669,.005,.315,.048,SEAT,.007)
    for z in np.linspace(.521,.817,13):
        f.band(0,z,.585,.005,.050,SEAT,.009)
    for z in np.linspace(.55,.792,5):
        f.band(0,z,.587,.011,.058,CHROME,.016)
    f.band(0,.67,.015,.327,.066,CHROME,.021)
    outline = rounded([(-.293,.502),(.293,.502),(.318,.852),(-.318,.852)],.028)
    f.line(outline,.057,.017,CHROME,True)
    f.band(0,.855,.065,.022,.057,CHROME,.089,.009)
    star(f,.909,.027,.046)
    for s in SIDES:
        f.band(s*.526,.665,.427,.226,.018,TRIM,.039)
        f.band(s*.526,.665,.414,.213,.023,ENAMEL,.033)
        f.optic(s*.435,.661,.075,.039)
        f.optic(s*.626,.661,.091,.042)
        f.band(s*.796,.661,.113,.212,.031,AMBER,.053,.013)
        for z in np.linspace(.578,.745,8):
            f.band(s*.795,z,.108,.004,.034,AMBER,.007)
        f.band(s*.45,.297,.276,.041,.013,TRIM,.047)
        for v in (.35,.42,.49,.56):
            f.band(s*v,.299,.012,.049,.016,PAINT,.009)
    b.band(0,.632,.663,.197,.012,TRIM,.02)
    b.band(0,.741,1.58,.018,.023,CHROME,.03)
    b.plate(.631,.026)
    star(b,.822,.012,.047)
    b.badge("230 E",-.518,.816,.053)
    for s in SIDES:
        b.band(s*.586,.632,.527,.19,.021,TRIM,.048)
        for x,w,mat in [(.386,.092,REFLECTOR),(.546,.226,TAIL),(.750,.176,AMBER)]:
            b.band(s*x,.631,w,.164,.03,mat,.028)
            # W123 lens ribs extend across all three colours, around the corner.
            for z in np.linspace(.562,.701,6):
                b.band(s*x,z,w,.017,.039,mat,.011,.005)


def golf(f,b):
    for e in (f,b):
        e.bumper(.379,.141,.327,SEAT)
    f.plate(.374,.124)
    f.band(0,.591,1.535,.232,.017,TRIM,.048)
    for z in np.linspace(.498,.684,8):
        f.band(0,z,1.508,.011,.031,SEAT,.023)
    for x in (-.39,-.285,-.177,.177,.285,.39):
        f.band(x,.591,.008,.201,.026,SEAT,.016)
    for z in (.484,.699):
        f.band(0,z,1.509,.008,.028,CHROME,.015)
    f.stud(0,.591,.038,.078,TRIM)
    f.line([(.066*math.cos(t),.591+.066*math.sin(t)) for t in np.linspace(0,math.tau,32,False)],
           .048,.006,CHROME,True)
    f.line([(-.028,.648),(0,.597),(.028,.648)],.048,.006,CHROME)
    f.line([(-.054,.622),(-.026,.542),(0,.585),(.026,.542),(.054,.622)],.048,.006,CHROME)
    for s in SIDES:
        f.optic(s*.619,.591,.091,.040)
        f.band(s*.565,.375,.182,.065,.113,TRIM,.019)
        f.band(s*.565,.375,.161,.049,.118,AMBER,.012)
        for i in range(3):
            f.band(s*(.299+.101*i),.285,.087,.032,.006,TRIM,.046)
    b.band(0,.563,1.503,.184,.011,TRIM,.032)
    b.plate(.566,.021)
    b.stud(0,.762,.014,.023,TRIM)
    b.stud(0,.762,.019,.012,CHROME)
    b.badge("VOLKSWAGEN",-.546,.766,.038,True)
    b.badge("GOLF CL",.574,.766,.041,True)
    for s in SIDES:
        for x,w,up,lo in [(.34,.119,TAIL,REFLECTOR),(.493,.175,TAIL,TAIL),(.665,.156,AMBER,TAIL)]:
            b.band(s*x,.609,w,.073,.029,up,.023)
            b.band(s*x,.526,w,.073,.029,lo,.023)
        for z in (.506,.544,.589,.626):
            b.band(s*.51,z,.46,.003,.031,TRIM,.005)


def saab(f,b):
    for e in (f,b):
        e.bumper(.387,.151,.418,TRIM)
    f.plate(.375,.126)
    f.band(0,.592,1.325,.218,.019,TRIM,.055)
    for z in np.linspace(.507,.672,9):
        f.band(0,z,.726,.009,.029,SEAT,.021)
    f.line(rounded([(-.345,.487),(.345,.487),(.409,.697),(-.409,.697)],.021),.038,.009,CHROME,True)
    f.band(0,.586,.729,.012,.038,CHROME)
    f.band(0,.599,.153,.056,.046,TRIM)
    f.parts.append(lettering("SAAB",f.at(0,.598,.049),False,PLATE,.047))
    for s in SIDES:
        f.rectangular_lamp(s*.533,.593,.231,.157)
        f.band(s*.738,.636,.146,.094,.035,AMBER,.07,.012)
        f.band(s*.735,.543,.141,.078,.035,ENAMEL,.07,.009)
        f.band(s*.741,.591,.143,.009,.039,CHROME)
        f.band(s*.753,.563,.032,.027,.042,REFLECTOR)
    b.plate(.588,.023)
    b.band(0,.677,.521,.024,.021,CHROME,.028)
    b.stud(0,.724,.015,.015,CHROME)
    b.badge("SAAB 99",-.512,.747,.045,True)
    b.badge("GL",.624,.747,.048,True)
    for s in SIDES:
        b.band(s*.6,.597,.419,.173,.019,TRIM,.045)
        for x,w,m in [(.438,.076,REFLECTOR),(.555,.145,TAIL),(.714,.163,AMBER)]:
            b.band(s*x,.62,w,.086,.036,m,.028,.009)
        b.band(s*.598,.546,.393,.05,.034,TAIL,.025)
        for z in (.51,.684):
            b.band(s*.598,z,.417,.007,.03,CHROME)


def cinq(f,b):
    for end in (f,b):
        end.bumper(.354,.234,.273,SEAT)
    f.plate(.328,.121)
    f.band(0,.506,1.33,.071,.015,TRIM,.029)
    f.band(0,.513,.769,.012,.021,SEAT)
    f.lozenge(.607,.015)
    for s in SIDES:
        f.rectangular_lamp(s*.531,.568,.252,.161)
        f.band(s*.517,.391,.196,.073,.118,TRIM,.017)
        f.band(s*.474,.391,.082,.054,.121,ENAMEL,.012)
        f.band(s*.562,.391,.077,.054,.121,AMBER,.012)
        b.band(s*.648,.663,.138,.352,.023,TRIM,.048,.009)
        for z,h,m in [(.542,.079,REFLECTOR),(.665,.151,TAIL),(.788,.081,AMBER)]:
            b.band(s*.648,z,.112,h,.042,m,.027,.007)
        for z in np.linspace(.61,.721,5):
            b.band(s*.648,z,.11,.008,.046,TAIL,.008)
        b.band(s*.298,.622,.058,.103,.024,TRIM,.034)
        b.band(s*.298,.626,.046,.078,.032,CHROME)
    b.band(0,.624,.665,.136,.013,TRIM,.019)
    b.plate(.624,.029)
    b.stud(0,.727,.018,.018,CHROME)
    b.badge("RENAULT",-.445,.637,.032,True)
    b.badge("5 TL",.456,.637,.042,True)


def alliance(f,b):
    hatch = f.c.name == "renault11"
    for end in (f,b):
        end.bumper(.381,.153,.335,SEAT)
    f.plate(.372,.124)
    f.band(0,.59,1.565,.208,.016,TRIM,.039)
    for z in np.linspace(.501,.679,8):
        f.band(0,z,.688 if hatch else .769,.009,.028,SEAT,.019)
    f.lozenge(.595,.042)
    for s in SIDES:
        if hatch:
            for x in (.438,.65):
                f.rectangular_lamp(s*x,.589,.183,.141)
            f.band(s*.555,.382,.207,.068,.116,TRIM,.018)
            f.band(s*.555,.382,.186,.049,.119,AMBER,.012)
        else:
            f.rectangular_lamp(s*.512,.591,.247,.158)
            f.band(s*.715,.591,.127,.181,.036,AMBER,.055,.009)
        f.band(s*.369,.287,.225,.037,.007,TRIM,.056)
    b.band(0,b.c.tail-.036,1.488,.039,.042,TRIM,.078,.012)
    b.stud(0,.804 if hatch else .783,.018,.017,CHROME)
    if hatch:
        b.band(0,.547,1.351,.057,.017,TRIM,.03)
        b.band(0,.383,.53,.141,.119,TRIM,.026)
        b.plate(.381,.128)
        for s in SIDES:
            b.band(s*.662,.704,.259,.26,.019,TRIM,.041)
            for z,m in [(.618,TAIL),(.686,AMBER),(.753,REFLECTOR),(.805,TAIL)]:
                b.band(s*.663,z,.244,.056 if z<.8 else .033,.036,m,.028)
            b.band(s*.594,.334,.162,.026,.103,TAIL,.018)
        b.badge("RENAULT",-.359,.668,.048,True)
        b.badge("11 GTL",.382,.668,.047,True)
    else:
        b.plate(.632,.022)
        for s in SIDES:
            b.band(s*.582,.607,.417,.202,.019,TRIM,.044)
            b.band(s*.582,.568,.402,.109,.036,TAIL,.031)
            b.band(s*.448,.666,.137,.071,.036,REFLECTOR,.029)
            b.band(s*.652,.666,.262,.071,.036,AMBER,.029)
        b.badge("RENAULT 9",-.529,.746,.043,True)
        b.badge("GTL",.636,.746,.043,True)


def face(c,parts):
    draw = {"w123":mercedes, "saab99":saab, "golf1":golf, "renault5":cinq,
            "renault9":alliance, "renault11":alliance}
    draw[c.name](End(c,parts,1), End(c,parts,-1))
    parts.append(turned([(-.31,.026),(0,.026),(.001,.022),(-.07,.022),(-.07,0)],
                        16, TRIM, (-.419,c.b-.08,.19),(0,-1,-.08)))
