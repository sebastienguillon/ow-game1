"""Peugeot J7 fourgon. Both the sliding doors and the cargo panels have pressed ribs."""
from carkit import *


def _section(c, z):
    # The sides break inwards above the corrugation. The nose starts sloping
    # lower down than the back and the windscreen wraps around the corners.
    t = max(0, z - 1.18)
    w = .983 - .083 * t - .028 * smooth(.59, .25, z)
    b = c.b + .087 * t
    f = c.f - .332 * max(0, z - .96) - .04 * smooth(.61, .26, z)
    r = .221 - .045 * t
    pts = [(x, b) for x in np.linspace(0, w - r, 7)]
    pts += [(w - r + r * math.sin(a), b + r * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 9)[1:]]
    pts += [(w, y) for y in np.linspace(b + r, f - .21, 22)[1:]]
    pts += bend((w, f - .32), (w, f - .112), (w - .29, f - .045), .082, 6)
    pts += [(x, f - .112 * (x / w) ** 2) for x in np.linspace(w - .081, 0, 15)]
    return mirror_x(pts)


def _glazing(skin, parts, panes, frame, line):
    panes.append(patch("glass", skin, frame, line, GLASS, .001, .122))
    parts.append(sweep(skin, frame, line,
                       [(-.022, -.006), (-.019, .008), (-.01, .014), (.009, .014), (.017, .007), (.018, -.012)],
                       TRIM, step=.073))


def _body(c, parts, panes):
    heights = [.275, .293, .36, .51, .63, .735, .806, .91, .96, 1.03, 1.121,
               1.169, 1.18, 1.193, 1.306, 1.45, 1.627, 1.83, 2.013, 2.142, 2.189]
    vs, fs = [], []
    for j, z in enumerate(heights):
        pts = _section(c, z)
        n = len(pts)
        vs.extend((x, y, z) for x, y in pts)
        if j:
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                fs.append([a - n, b - n, b, a])
    fs.extend([list(range(n)), list(range(j * n, (j + 1) * n))])
    hull = solid(make("J7", vs, fs, PAINT))
    skin = Skin(hull)
    parts.append(hull)
    front = rounded([(-.886, 1.409), (.886, 1.409), (.795, 2.089), (-.795, 2.089)], .102, 7)
    side = rounded([(.866, 1.36), (1.828, 1.36), (1.566, 2.064), (.866, 2.064)], .071)
    back = rounded([(-.555, 1.442), (.555, 1.442), (.555, 2.017), (-.555, 2.017)], .123, 7)
    cuts = [
        prism([(c.b + .101, .806), (1.879, .806), (1.512, 2.143), (c.b + .178, 2.143)], "x", -.872, .872, CABIN),
        prism(front, "y", 1.419, 2.31, TRIM), prism(side, "x", -1.11, 1.11, TRIM),
        prism(back, "y", -2.52, -2.04, TRIM)]
    arches = []
    for y in (-c.axle, c.axle):
        lip = smooth_line([(y - .462, .269), (y - .426, .48), (y - .339, .642),
                           (y - .204, .699), (y, .714), (y + .204, .699), (y + .339, .642),
                           (y + .426, .48), (y + .462, .269)], 4)
        arches.append(lip)
        profile = [(y - .46, .11), *lip, (y + .46, .11)]
        for s in (-1, 1):
            cuts.append(prism(profile, "x", s * .523, s * 1.152, TRIM))
    cut_body(hull, cuts)
    for frame, line in ((FROM_FRONT, front), (FROM_BACK, back), (SIDE_R, side), (SIDE_R.mirrored(), side)):
        _glazing(skin, parts, panes, frame, line)
    return skin, arches


def _roof(c, parts):
    # Gently crowned pressed roof with transverse ribs, rolled perimeter and
    # overhanging gutter above the screen. The ribs follow the full curvature.
    def point(u, v, dz):
        y = -.268 + v * (2.026 - .074 * u ** 6) + .069 * v * (1 - u ** 2) * max(v, 0)
        x = u * (.928 - .089 * v ** 14)
        z = 2.328 - .045 * u ** 2 - .029 * v ** 6 - .064 * u ** 16 - .033 * v ** 32
        return Vector((x, y, z + dz * (1 - .7 * u ** 12)))

    us = np.linspace(-1, 1, 21)
    rows = []
    for v in np.linspace(-.9, .9, 20):
        for d, h in [(-.022, 0), (-.014, .014), (0, .017), (.014, .014), (.022, 0)]:
            rows.append([point(u, v + d, h) for u in us])
    for s in (1, -1):
        for v in (.948, .966, .983, .997, 1):
            row = [point(u, s * v, 0) for u in us]
            if s < 0:
                rows.insert(0, row)
            else:
                rows.append(row)
    cap = sheet(rows, ENAMEL, (0, 0, -1))
    parts.append(cap)
    border = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[-2:0:-1]]
    rim = [Vector((p.x, p.y, 2.174)) for p in border]
    n = len(rim)
    fs = [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    parts.append(make("roof edge", border + rim, fs, ENAMEL))
    parts.append(tube(rim, .014, ENAMEL, 6, True))
    parts.append(make("headliner", rim, [list(reversed(range(len(rim))))], CABIN))


def _sides(c, skin, arches, parts):
    detail = []
    for lip in arches:
        detail.append(sweep(skin, SIDE_R, lip[1:-1], [(-.012, -.012), (0, .01), (.012, .012), (.033, -.003)],
                            PAINT, False, .05))
    # Each horizontal pressing continues round the rear corner.
    for z in np.linspace(.777, 1.082, 7):
        line = [(x, y) for x, y in _section(c, z) if x >= .803 and y < 1.903]
        line.append((.983, 1.934 - max(0, z - .96) * .32))
        rows = []
        for dz, d in [(-.018, -.002), (-.009, .009), (.008, .009), (.018, -.002)]:
            rows.append([(x + d * min(1, (x - .762) / .221), y - d * max(0, 1 - (y - c.b) / .221), z + dz)
                         for x, y in line])
        detail.append(sheet(rows, PAINT, (-1, 1, 0)))

    # Recessed outlines of the two blanked window bays and sliding cab door.
    for y1, y2 in [(-2.082, -.664), (-.551, .698)]:
        path = rounded([(y1, 1.426), (y2, 1.426), (y2, 2.083), (y1, 2.083)], .084)
        detail.append(sweep(skin, SIDE_R, path,
                            [(-.021, -.003), (-.013, .008), (.015, .008), (.022, -.003)], PAINT, step=.142))
    for y in (-2.141, -.609):
        detail.append(ribbon(skin, SIDE_R, [(y, .3), (y, 2.16)], .006, VINYL, .011, step=.086))
    for seam in [[(.81, .487), (.81, 2.16)], [(1.925, .29), (1.966, .622), (1.966, .957), (1.56, 2.16)]]:
        detail.append(ribbon(skin, SIDE_R, seam, .014, TRIM, .011, step=.057))
        detail.append(sweep(skin, SIDE_R, [(y + .019, z) for y, z in seam],
                            [(-.013, .001), (-.009, .015), (.001, .018), (.014, -.001)], PAINT, False, .076))
    detail += [ribbon(skin, SIDE_R, [(1.221, 1.359), (1.403, 2.068)], .03, TRIM, .016),
               ribbon(skin, SIDE_R, [(1.221, 1.359), (1.403, 2.068)], .008, RIM, .018),
               box((.935, .765, 2.133), (.04, 1.483, .049), TRIM, .008),
               box((.953, .765, 2.145), (.028, 1.487, .041), PAINT, .01),
               box((.99, .106, .777), (.073, .164, .071), PAINT, .021, 3),
               box((.996, .106, .746), (.061, .148, .023), TRIM, .009),
               box((.823, -1.719, .247), (.24, .038, .219), TRIM, .011),
               box((.811, 1.838, .256), (.294, .263, .054), PAINT, .02)]
    recess = rounded([(1.684, 1.108), (1.832, 1.108), (1.795, 1.283), (1.659, 1.283)], .039)
    detail += [patch("handle", skin, SIDE_R, recess, VINYL, .003),
               sweep(skin, SIDE_R, recess, [(-.008, -.001), (0, .007), (.012, .003)], PAINT),
               turned([(0, .035), (.036, .029), (.044, 0)], 14, CHROME, (.985, 1.766, 1.157), (1, 0, 0)),
               tube([(1.021, 1.766, 1.156), (1.027, 1.744, 1.254)], .014, CHROME),
               tube(resample([(.904, 1.692, 1.978), (.981, 1.728, 1.953), (1.148, 1.628, 1.971)], .036, False),
                    .012, RIM),
               box((1.148, 1.615, 1.971), (.158, .047, .284), RIM, .022, 4, rot=(0, 0, -.26)),
               box((1.142, 1.593, 1.971), (.137, .013, .264), TRIM, .005, rot=(0, 0, -.26)),
               box((1.14, 1.586, 1.971), (.127, .009, .252), CHROME, .004, rot=(0, 0, -.26))]
    parts.extend(detail + mirrored(detail))
    parts.append(box((0, -.13, .274), (1.39, 3.891, .11), TRIM, .027))


def _bumper(half):
    return [(-x, y) for x, y in half[:0:-1]] + half


def _front(c, skin, parts):
    # The grille and lower intake sit inside a separate trapezoidal cover.
    cover = rounded([(-.495, .523), (.495, .523), (.548, .666), (.548, .971),
                     (.481, 1.156), (-.481, 1.156), (-.548, .971), (-.548, .666)], .04)
    parts.append(ribbon(skin, FROM_FRONT, cover, .009, TRIM, .003, True))
    for w, z, h in [(.468, .804, .131), (.263, .595, .035)]:
        path = rounded([(-w, z-h), (w, z-h), (w, z+h), (-w, z+h)], .054)
        parts += [patch("grille", skin, FROM_FRONT, path, TRIM, .004, .064),
                  sweep(skin, FROM_FRONT, path, [(-.03, -.002), (-.014, .014), (-.004, .017), (.004, .004)], PAINT)]
    for z in np.linspace(.694, .916, 8):
        parts.append(ribbon(skin, FROM_FRONT, [(-.462, z), (.462, z)], .01, PAINT, .014, step=.084, crown=.004))
    for x in (-.217, .217):
        parts.append(ribbon(skin, FROM_FRONT, [(x, .676), (x, .935)], .011, PAINT, .012))
    parts.append(lettering("P E U G E O T", (0, c.f - .016, 1.038), False, CHROME, .054))
    parts.append(box((0, c.f - .013, 1.015), (.352, .007, .005), CHROME))
    for s in (-1, 1):
        # Stamped steel pods, enamel rims and round fluted optics.
        at = (s * .724, c.f - .102, .812)
        for profile, material in [
            ([(0, .146), (.067, .141), (.103, .122)], PAINT),
            ([(.102, .122), (.119, .116), (.123, .1)], ENAMEL),
            ([(.122, .101), (.127, .099), (.128, .093)], CHROME),
            ([(.127, .093), (.134, .073), (.139, .04), (.14, 0)], LAMP)
        ]:
            parts.append(turned(profile, 32, material, at, (0, 1, 0)))
        parts.extend([box((s * .843, c.f - .077, .608), (.157, .046, .088), TRIM, .018, rot=(0, 0, s * .18)),
                      box((s * .847, c.f - .053, .608), (.144, .037, .071), REFLECTOR, .012, rot=(0, 0, s * .18)),
                      box((s * .88, c.f - .049, .608), (.058, .042, .068), AMBER, .009, rot=(0, 0, s * .18))])
        x = .41 * s
        for line, width, offset in [([(x - .269, 1.325), (x + .095, 1.47)], .014, .033),
                                    ([(x - .112, 1.46), (x + .283, 1.49)], .016, .021)]:
            parts.append(ribbon(skin, FROM_FRONT, line, width, TRIM, offset, crown=.004))
        pivot = FROM_FRONT.shoot(skin, (x - .269, 1.325))[0]
        parts.append(turned([(0, .019), (.036, .017), (.04, 0)], 12, TRIM, pivot, (0, 1, 0)))
    path = [(x, c.f + .109 - .126 * x * x) for x in np.linspace(0, .884, 13)]
    path.extend(bend(path[-1], (.992, c.f - .012), (.992, c.f - .214), .089, 7))
    path.append((.992, c.f - .226))
    parts.append(rail([Vector(p) for p in _bumper(path)], [(.354, .118), (.359, .061), (.405, .008),
                                                            (.433, 0), (.459, .004), (.527, .044), (.532, .143)], ENAMEL, 0))
    parts.extend(number_plate(Vector((0, c.f + .08, .312)), False, TRIM, PLATE, (.49, .113), label=c.plate))


def _rear(c, skin, parts):
    b = c.b
    # Top-hinged hatch and low barn doors. The plate, lamp and badging are
    # on the bottom doors, clear of the horizontal seam.
    for line in [[(-.755, 1.229), (.755, 1.229)], [(0, .301), (0, 1.229)]]:
        parts.append(ribbon(skin, FROM_BACK, line, .012, TRIM, .004, step=.07))
    for s in (-1, 1):
        parts.append(ribbon(skin, FROM_BACK, [(.756 * s, .302), (.756 * s, 1.179), (.692 * s, 2.172)],
                            .01, TRIM, .003, step=.07))
        panel = rounded([(s * .066, .368), (s * .685, .368), (s * .685, 1.167), (s * .066, 1.167)], .093)
        parts.append(sweep(skin, FROM_BACK, panel, [(-.024, -.003), (-.01, .011), (.013, .011), (.022, -.002)],
                           PAINT, step=.107))
        x = s * .827
        parts += [box((x, b + .002, .83), (.15, .057, .216), TRIM, .023, 3, rot=(0, 0, s * .276)),
                  box((x + s * .012, b - .03, .879), (.134, .041, .093), AMBER, .015, rot=(0, 0, s * .276)),
                  box((x + s * .012, b - .03, .779), (.134, .041, .095), TAIL, .015, rot=(0, 0, s * .276))]
        for z in (.484, 1.076):
            parts += [box((s * .759, b - .013, z), (.151, .029, .042), RIM, .009),
                      tube([(s * .753, b - .032, z + d) for d in (-.039, .039)], .015, RIM)]
        parts += [box((s * .452, b + .071, 2.106), (.067, .017, .121), RIM, .007),
                  tube([(s * .452 + d, b + .058, 2.159) for d in (-.052, .052)], .017, RIM),
                  turned([(0, .043), (.03, .043), (.034, .04)], 20, RIM, (x, b + .02, .38), (0, -1, 0)),
                  turned([(0, .034), (.016, .031), (.019, 0)], 20, TAIL, (x, b - .011, .38), (0, -1, 0))]
    parts += [turned([(0, .036), (.039, .034), (.043, 0)], 18, CHROME, (0, b + .012, 1.292), (0, -1, 0)),
              tube([(0, b - .026, 1.292), (0, b - .034, 1.397)], .013, RIM),
              lettering("PEUGEOT", (.389, b - .006, .566), True, CHROME, .075),
              lettering("J 7", (.476, b - .006, .483), True, CHROME, .054),
              box((-.378, b - .027, 1.044), (.168, .083, .058), RIM, .016)]
    parts.extend(number_plate(Vector((-.38, b - .019, .931)), True, TRIM, PLATE, (.508, .115), label=c.plate))
    path = [(0, b - .086), (.72, b - .086)] + bend((.72, b - .086), (.981, b - .086), (.981, b + .352), .212, 9)
    path.append((.981, b + .345))
    parts.append(tube([(x, y, .263) for x, y in _bumper(path)], .021, RIM, 10))
    for x in (-.615, .615):
        parts.append(tube([(x, b - .077, .261), (x, b + .168, .273)], .017, TRIM))
    parts.append(tube([(-.488, b + .273, .228), (-.488, b - .021, .211)], .026, TRIM, 14))


def build_j7(c, parts, panes):
    skin, arches = _body(c, parts, panes)
    _roof(c, parts)
    _sides(c, skin, arches, parts)
    _front(c, skin, parts)
    _rear(c, skin, parts)
