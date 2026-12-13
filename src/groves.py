"""Cypress sprays and umbrella pines, built in the same metre space as the city.

The rigid trunks and branches carry groups of folded shoots. No alpha cards or
view-dependent billboards. Detail is chosen once for each tree from the whole
camera route, so the geometry never switches during a take.
"""
import math
import random
from math import sin, cos, pi, tau, sqrt
from stone import G, V, X, Y, Z, polar, clamp, log, s, bpy, materials
from pigments import material, node, rgbmix, setv


_CP = ('Cypress shadow', 'Cypress mature', 'Cypress shoot', 'Cypress tip')
_PN = ('Stone pine shadow', 'Stone pine mature', 'Stone pine shoot', 'Stone pine tip')
_DRY = 'Dry sprays'
_BARK = 'Fissured bark'
_PLATE = 'Russet bark'
_SILVER = 'Pale bark'
_GOLDEN = pi * (3 - sqrt(5))


def palette():
    """Run after swatches and before the atmospheric group is added."""
    for key, base in zip(_CP + _PN + (_DRY,), (
            '374329', '4C5F36', '677840', '898D59',
            '404D30', '52653C', '727F4E', '93A966', '976438')):
        # A small translucence term lifts back-lit sprays. Object Info breaks
        # up identical colour on adjacent trees sharing the very same mesh.
        amount = .07 if 'shadow' in key else .135 if 'tip' in key else .105
        m = material(key, base, .81, transmit=amount)
        t = m.node_tree
        bs = t.nodes['Principled BSDF']
        bs.inputs['Specular IOR Level'].default_value = .18
        base_color = tuple(bs.inputs['Base Color'].default_value)
        info = node(t, 'ShaderNodeObjectInfo', -850, 170, 'Individual tree')
        dye = rgbmix(t, 'MIX', (.69, .88, 1., 1.), (1.25, 1.105, .84, 1.),
                     info.outputs['Random'], -605, 174)
        leaf = rgbmix(t, 'MULTIPLY', base_color, dye, 1., -360, 185)
        # Break the highlights across each small tuft of needles. The texture
        # follows the branch in object coordinates and is static over the shot.
        pos=node(t,'ShaderNodeTexCoord',-1207,-264)
        n=node(t,'ShaderNodeTexNoise',-955,-214,'Needle clusters')
        setv(t,n.inputs['Vector'],pos.outputs['Object'])
        n.inputs['Scale'].default_value=9.6
        n.inputs['Detail'].default_value=3.0
        n.inputs['Roughness'].default_value=.646
        tone=node(t,'ShaderNodeValToRGB',-663,-344)
        tone.color_ramp.elements[0].position=.327
        tone.color_ramp.elements[0].color=(.376,.475,.344,1)
        tone.color_ramp.elements[1].position=.682
        tone.color_ramp.elements[1].color=(1.61,1.52,1.22,1)
        setv(t,tone.inputs[0],n.outputs[0])
        leaf=rgbmix(t,'MULTIPLY',leaf,tone.outputs[0],.923,-6,57)
        hair=node(t,'ShaderNodeBump',27,-249)
        hair.inputs['Strength'].default_value=.684
        hair.inputs['Distance'].default_value=.131
        setv(t,hair.inputs['Height'],n.outputs[0]);setv(t,bs.inputs['Normal'],hair.outputs[0])
        setv(t, bs.inputs['Base Color'], leaf)
        for n in t.nodes:
            if n.type == 'BSDF_TRANSLUCENT':
                setv(t, n.inputs['Color'], leaf)
    for key, base in [(_BARK, '55453A'), (_PLATE, '996341'), (_SILVER, 'A2876A')]:
        material(key, base, .91, 0, 'Cedar', (.81, .78, 2.45), .012)


def _perpendicular(d):
    a = d.cross(Z if abs(d.z) < .91 else X).normalized()
    return a, d.cross(a).normalized()


def _twig(g, pts, radii, n, material_name=_BARK):
    """A tapered, curving piece of wood with a transported ring frame."""
    g.wire(pts, lambda j: radii[j], material_name, n, True)


def _trunk(g, rng, height, radius, bend, pine, detail):
    """Swept bole, flared roots and a scatter of peeling reddish bark plates."""
    U = rng.uniform
    phase = rng.random() * tau
    sway = polar(phase, bend)
    kink = polar(phase + 1.35, bend * U(.32, .78))
    spread = .16 if pine else .075

    def middle(f):
        return (Z * (f * height) + sway * (f * f + .113 * sin(7.21 * f))
                + kink * (sin(4.713 * f) + .17 * sin(13.71 * f)))

    def bark(t, f):
        flute = 1 + .051 * sin(7 * t + f) + .026 * cos(13 * t - f * 3.75)
        taper = 1 - .58 * clamp(f) + .62 * math.exp(-7 * height * max(0, f))
        return middle(f) + polar(t, radius * taper * flute)

    sides = (7, 11, 17)[detail]
    samples = (7, 12, 21)[detail]
    levels = [-1.4 / height, 0, .29 / height] + [j / samples for j in range(1, samples + 1)]
    g.patch([[bark(tau * i / sides, q) for i in range(sides)] for q in levels],
            _BARK, True, True, True)
    if detail:
        # A shallow raised plate at an irregular interval along a furrow.
        for i in range((38 if detail == 1 else 146) if pine else (9 if detail == 1 else 37)):
            angle = i * _GOLDEN + U(-.24, .24)
            high = U(.04, .94) * (1 if pine else .24)
            length = U(.12, .62) / height
            width = U(.127, .335)
            rise = U(.007, .019)
            p = bark(angle, high) + polar(angle, rise)
            contour = [bark(angle + dx * width, high + dy * length)
                       for dx, dy in ((-.62, -.4), (.49, -.52), (1., -.16),
                                      (.77, .31), (.13, .52), (-.88, .22))]
            m = rng.choice((_PLATE, _PLATE, _BARK, _SILVER))
            k = len(g.v)
            g.v.extend([p] + contour)
            for j in range(6):
                g.face((k, k + j + 1, k + 1 + (j + 1) % 6), m)
        for i in range(6):
            a = i * _GOLDEN
            _twig(g, [Z * (.28 if pine else .13), polar(a, radius * 1.52, .023),
                      polar(a + .19, radius * U(2.6, 4.1), -.13)],
                  [spread, spread * .71, .022], 5)
    return middle


def _thicket(g, rng, p, d, length, wide, deep, colors, detail):
    """Uneven inner tuft. Several rings on a branch spine, never spheres."""
    u, v = _perpendicular(d)
    n = (5, 6, 7)[detail]
    phase = rng.random() * tau
    rows = []
    for f, r in (((-.66, .52), (.07, 1.), (.6, .36)) if detail != 2 else
                 ((-.81, .31), (-.26, .93), (.16, 1.), (.61, .57))):
        row = []
        for i in range(n):
            a = phase + tau * i / n + .24 * f
            shift = rng.uniform(.72, 1.24) * r
            row.append(p + u * (cos(a) * wide * shift) + v * (sin(a) * deep * shift)
                       + d * (length * (f + rng.uniform(-.135, .135))))
        rows.append(row)
    g.patch(rows, lambda i, j: colors[min(len(colors)-1, j)], True, True, True)


def _feather(g, rng, p, d, length, breadth, m, accent, detail):
    """A compressed cupressus shoot with lateral, ascending pairs of pinnae."""
    u, v = _perpendicular(d)
    a = rng.uniform(0, pi)
    wing = u * cos(a) + v * sin(a)
    blade = d.cross(wing)
    tip = p + d * length
    mid = p.lerp(tip, .525)
    w = wing * breadth * .41
    # Folded central fan. Offset ridge catches a narrow strip of the low sun.
    h = mid + blade * (.205 * breadth)
    g.poly([p, mid + w, tip, h], m)
    g.poly([p, h, tip, mid - w], m)
    for side in (-1, 1):
        count = (1, 2, 4)[detail]
        for j in range(count):
            f = .066 + j / count * .86 + rng.uniform(0, .074)
            base = p.lerp(tip, f)
            span = breadth * rng.uniform(.61, 1.28) * (.93 - .58 * f)
            spread = wing * side + blade * rng.uniform(-.72, .72)
            edge = base + spread * span + d * length * (.4 - .15 * f)
            flap = spread * (.295 * breadth) - d * (.12 * breadth)
            base = base - d * (.099 * length)
            g.poly([base, base.lerp(edge, .38) + flap, edge,
                    base.lerp(edge, .55) - flap * .66], accent if j == count-1 else m)


def _cypress(which, detail):
    g = G()
    rng = random.Random(9580 + which * 179)
    U = rng.uniform
    h = (16.9, 14.2, 17.65, 12.62, 15.82)[which]
    w = (1.27, .978, 1.136, .937, 1.386)[which]
    collar = (.125, .094, .147, .18, .11)[which]
    shaft = _trunk(g, rng, h, .199, U(.12, .43), False, detail)
    notch = U(.38, .78)
    az = U(0, tau)
    top = .98

    def surface(t, a):
        r = w * ((1 - (1 - clamp(t)) ** 16) ** .42)
        r *= max(0, 1 - t ** 2.8) ** .614 * (1 - .15 * t)
        r *= 1 + .073 * sin(5*a + 4.6*t) + .077 * sin(3*a - 13*t)
        r *= 1 + .066 * cos(31*t + which) + .028 * sin(37*t - 6*a)
        notch_falloff = math.exp(-91 * (t - notch) ** 2 - 3.7 * (1 - cos(a - az)))
        return r * (1 - .294 * notch_falloff)

    def level(t):
        return collar + (top - collar) * t

    # A dark, broken inner whorl, nested inside the finer sprays.
    n = (9, 12, 16)[detail]
    layers = (17, 26, 45)[detail]
    rings = []
    for j in range(layers + 1):
        t = .001 + .998 * j / layers
        row = []
        for k in range(n):
            a = k * tau / n + .118 * sin(j)
            r = surface(t, a) * U(.496, .774)
            row.append(shaft(level(t)) + polar(a, r, U(-.128, .125)))
        rings.append(row)
    g.patch(rings, _CP[0], True, True, True)

    count = (85, 125, 178)[detail]
    for i in range(count):
        a = i * _GOLDEN + U(-.135, .135)
        t = .011 + .963 * (i + rng.random()) / count
        r = surface(t, a)
        z = level(t)
        center = shaft(z)
        modifier = U(.77, 1.15)
        head = center + polar(a, r * modifier)
        length = U(.92, 1.67) * (.68 + .343 * r)
        length *= clamp((h-center.z) / 1.16, .43, 1)
        w1 = U(.23, .389) * (.27 + .73 * min(1., r / .76))
        base = shaft(z - length * .938 / h)
        bend = head - polar(a, r*.31, length * .596)
        d = (Z + polar(a, U(.065,.28) * min(1, r))).normalized()
        if detail:
            _twig(g, [base, bend, head], [.04, .029, .012], 4)
        mature = 0 if t < .26 and rng.random() < .63 else 1
        if rng.random() < .122: mature = 2
        _thicket(g, rng, head - polar(a, .246*r), d, length*.931, w1*.914, w1*.694,
                 [_CP[0],_CP[mature],_CP[mature]], detail)
        if detail == 0:
            _feather(g, rng, head - d*.21, d, U(.35,.76), w1*.776,
                     _CP[mature], _CP[2], 0)
            continue
        # The outer branchlets split three times and gradually turn upright.
        n_sprays = (0, 4, 15)[detail]
        wing = polar(a + pi/2, 1)
        for j in range(n_sprays):
            f = (j + rng.random()) / n_sprays
            side = (-1 if j%2 else 1) * U(.17, 1.043)
            anchor = head + d*length*(f-.5)
            anchor += wing*side*w1 - polar(a, U(.046,.167)*r)
            vec = (d + wing*(side*.46) + polar(a, U(.03,.46))).normalized()
            ll = U(.226,.491) * (1.16 if detail==1 else 1.) * (1.06 - .25*t)
            tint = min(3, mature + (1 if rng.random() < .425 else 0))
            m = _CP[tint]
            if t < .46 and rng.random() < .026: m = _DRY
            accent = _CP[min(3, tint + (1 if rng.random()<.28 else 0))]
            _feather(g, rng, anchor, vec, ll, U(.068,.135) * (1.28 if detail==1 else 1),
                     m, accent, detail)

    # Uneven terminal leaders extend through the last two whorls.
    for j in range(7):
        a = j * _GOLDEN
        p = shaft(.933) + polar(a, U(.018, .096))
        q = shaft(1) + polar(a, U(.014, .19), U(-.348, .142))
        d = (q-p).normalized()
        _feather(g, rng, p, d, (q-p).length, .162, _CP[1], _CP[2], detail)
    return g


def _pine_shoot(g, rng, root, d, length, breadth, body, bright, detail):
    """Bundles of curved, divergent needle pairs radiating from a short shoot.

    At these distances a single 1–2 mm needle would be below the pixel filter.
    Each folded lance stands for a bundle and two finer tips split at its end.
    """
    a, b = _perpendicular(d)
    ph = rng.random() * tau
    tip = root + d * length
    mid = root.lerp(tip, .48)
    w, v = a * breadth, b * breadth
    # A three-dimensional bud keeps the tuft visible when seen edge-on.
    k = len(g.v)
    g.v.extend((root, mid - w, mid + v, mid + w, mid - v, tip))
    for j in range(4):
        x = k + 1 + j
        y = k + 1 + (j + 1) % 4
        g.face((k, x, y), body)
        g.face((k + 5, y, x), bright if j == 1 else body)
    for i in range((0, 4, 8)[detail]):
        theta = ph + i * _GOLDEN
        us = a * cos(theta) + b * sin(theta)
        side = d.cross(us)
        f = rng.uniform(.066, .584)
        base = root.lerp(tip, f)
        splay = breadth * rng.uniform(1.63, 3.27) * (1.22 - .52 * f)
        end = base + d * (length * rng.uniform(.41, .816)) + us * splay
        knee = base.lerp(end, .48) + us * (.071 * length)
        edge = side * (breadth * rng.uniform(.316, .615))
        end2 = end + edge * rng.uniform(.44, 1.2) + d * (.054 * length)
        k = len(g.v)
        g.v.extend((base, knee-edge, end, knee, end2, knee+edge))
        g.face((k, k+1, k+2, k+3), body)
        g.face((k, k+3, k+4, k+5), bright if i % 3 == 2 else body)


def _pinus(which, detail):
    g = G()
    rng = random.Random(788 + which * 179)
    U = rng.uniform
    height = (13.19, 11.82, 14.19, 10.77)[which]
    radius = (5.66, 4.78, 6.05, 5.29)[which]
    depth = (.172, .202, .124, .211)[which]
    tilt = U(0,tau)
    # The upper crown is swept slightly off-axis. The sky can be seen
    # between the radiating forks below the outer clusters of needles.
    trunk_top = height * U(.677, .762)
    shaft = _trunk(g, rng, trunk_top, U(.296, .415), U(.354, .847), True, detail)
    trunk_tip = shaft(1)
    for j in range(3 if detail == 0 else 6):
        a = j * _GOLDEN + tilt
        f = U(.26,.64)
        base = shaft(f)
        q = base + polar(a, U(.324, .742), U(.11, .355))
        _twig(g, [base, q], [.115, U(.035,.081)], 6)
        if detail:
            _twig(g, [q, q+polar(a,.022,.005)], [.047, .045], 6, _SILVER)
    # Seven lateral limbs, four interior limbs, and the leading fork.
    for i in range(12):
        outer = i < 7
        a = (tilt + tau * (i / 7 if outer else .059 + i / 4) + U(-.168,.168))
        extent = U(.723,.87) if outer else U(.372,.542) if i < 11 else .091
        length = extent * radius
        height1 = height*(1 - depth*extent**1.59) + U(-.34,.34) + .386*cos(tilt-a)
        center = V((trunk_tip.x, trunk_tip.y, height1)) + polar(a, length)
        start = shaft(U(.637,.89) if outer else U(.875,1.))
        elbow = start.lerp(center,.334) + polar(a+1.57,U(-.313,.422),U(.146,.616))
        fork = start.lerp(center,.717) + polar(a+1.57,U(-.317,.228),U(-.614,-.246))
        _twig(g, [start, elbow, fork], [.19 if outer else .156, .119, .076],
              7 if detail else 5)
        if detail:
            mid = elbow.lerp(fork, U(.26, .791))
            hook = mid + polar(a+1.171, U(.27,.631), U(-.172,.138))
            _twig(g, [mid,hook,hook+polar(a+.68,.212,.12)], [.042,.029,.009], 5)
        for j in (-1, 0, 1):
            # The central extension and its two lateral forks each bear an
            # irregular hummock subdivided into smaller sunlit clumps.
            if j:
                pad = center + polar(a+j*U(1.436,2.126), U(.9,1.422), U(-.49,.258))
            else:
                pad = center + polar(a, U(.27,.732), U(.011,.327))
            bend = fork.lerp(pad,.52) + polar(a+.94*j,.277,U(-.332,-.119))
            _twig(g, [fork,bend,pad], [.078,.052,.025], 5 if detail else 4)
            shade = rng.choice((0,1,1,1,1,2))
            thick = U(.734,1.132)
            pods = (4,5,7)[detail]
            phase = U(0,tau)
            for k in range(pods):
                aa = phase + k*tau/(pods-1)
                step = U(.529,1.171)*thick if k else .161
                rise = U(-.193,.226) + (.17 if not k else -.088)
                q = pad + polar(aa, step, rise)
                d = (Z*U(.43,1.37) + polar(aa, U(.19,.62))).normalized()
                if detail:
                    _twig(g, [bend.lerp(pad,.635), q], [.029,.013], 4)
                width = U(.404,.658) * (1.43,1.212,1.)[detail] * thick
                broad = width * U(.77,1.17)
                height2 = U(.526,.818) * (1.25,1.13,1.)[detail]
                mat = shade if rng.random() < .738 else rng.choice((1,1,2))
                shell=(1.01,.934,.692)[detail]
                _thicket(g,rng,q,d,height2*shell,width*shell,broad*shell,[_PN[0],_PN[mat],_PN[mat]],detail)
                # Surface shoots are biased toward the outside of each spray,
                # giving a flat but ragged umbrella rather than a solid disc.
                u,v = _perpendicular(d)
                n = (2,6,26)[detail]
                e = U(0,tau)
                for m in range(n):
                    angle = e + m*_GOLDEN
                    z = -.42 + 1.39*(m+rng.random())/n
                    r = sqrt(max(.03, 1-z*z))
                    ray = (u * cos(angle) + v * sin(angle)) * r + d * z
                    vec = (ray + Z*U(.23,.813)).normalized()
                    start2 = q + (u * (width*cos(angle)*r) + v*(broad*sin(angle)*r)
                                  + d*(height2*z*.54)) * U(.59,.919)
                    tint = min(3, max(0, mat + (1 if z>.27 and rng.random()<.563 else 0)))
                    tint2 = min(3, tint + (1 if rng.random() < .486 else 0))
                    pigment = _PN[tint] if z>-.16 or rng.random() < .975 else _DRY
                    ll = U(.226,.411)*(1.26,1.166,1.)[detail]
                    w = U(.037,.081)*(1.912,1.286,1.)[detail]
                    _pine_shoot(g,rng,start2,vec,ll,w,pigment,_PN[tint2],detail)
    return g


def _lenses():
    # Active cameras for shots with visible exterior planting. Hide flags on
    # the production cameras already exclude the city in the interior shots.
    from flight import solve
    lenses = []
    for first, last in ((1,120),(121,200),(641,760),(761,880),(881,1000)):
        for frame in list(range(first,last,9)) + [last]:
            eye, q, focal = solve(frame)[:3]
            lenses.append((eye, q.inverted(), focal * 1920/36))
    return lenses


def _tier(ob, pine, lenses):
    # Estimate the largest scale in pixels per metre at 1080p. Include the
    # whole crown at frame edges and thin trunks seen through the foreground.
    scale = abs(ob.scale.z)
    center = ob.location + Z * (scale * (9.6 if pine else 8.6))
    margin = (8.5 if pine else 2.3) * scale
    extent = (10.4 if pine else 11.4) * scale
    large = 0.
    for eye, inv, lens in lenses:
        p = inv @ (center-eye)
        if p.z >= -1: continue
        per_m = lens / -p.z
        if ((abs(p.x)-margin)*per_m>965 or (abs(p.y)-extent)*per_m>548):
            continue
        large = max(large, per_m*scale)
    return 2 if large >= 9.2 else 1 if large >= 4.3 else 0


def replant():
    """Replace the generated tree meshes after the roof and garden survey.

    Selected foreground trees are pruned. The root positions do not move. Each
    shared mesh is built at most once and is used by every matching instance.
    """
    from latium import TREES
    lenses = _lenses()
    trees = list(bpy.data.collections[TREES].objects)
    cache, counts, variants = {}, [0,0,0], {}
    vertices = 0
    for ob in trees:
        if ob.type != 'MESH' or not ob.name.startswith(('Garden','Cupressus','Pinus')):
            continue
        # Prune the two nearest courtyards for a clear view of the terracotta.
        for x,y,fac in ((74.47,-134.621,.716),(92.619,-140.556,.68),(110.103,-86.976,.861),(115.624,-114.417,.891),(48.132,-141.288,.917),(40.015,-109.117,.713),(94.812,-71.766,.883),(93.082,-140.85,.743)):
            if abs(ob.location.x-x)<.062 and abs(ob.location.y-y)<.062:ob.scale*=fac
        pine = ob.name.startswith('Pinus')
        detail = _tier(ob, pine, lenses)
        n = (3,4,3)[detail] if pine else (4,5,4)[detail]
        # Pick an alternate crown when the same silhouette would be adjacent.
        x,y = ob.location.xy
        code = round(x*73856) ^ round(y*19346) ^ round(ob.rotation_euler.z*83492)
        bank = variants.setdefault((pine,detail), [[] for _ in range(n)])
        which = code % n
        for j in range(n):
            opt = (code+j)%n
            if all((px-x)**2+(py-y)**2 > (13 if pine else 7)**2 for px,py in bank[opt]):
                which = opt
                break
        bank[which].append((x,y))
        key = pine, detail, which
        if key not in cache:
            g = (_pinus if pine else _cypress)(which,detail)
            vertices += len(g.v)
            species = 'Umbrella pine' if pine else 'Cypress'
            tier = ('district','street','foreground')[detail]
            mesh = g.mesh(f'{species} • {tier} {which+1}')
            mesh['Planting'] = 'Pinus pinea' if pine else 'Cupressus sempervirens'
            mesh['Detail'] = tier
            cache[key] = mesh
            del g
        ob.data = cache[key]
        counts[detail] += 1
    s['Groves'] = ('Two species, %d shared crowns, %d trees, %d original vertices. '
                   'Each crown has fixed detail across every shot.' %
                   (len(cache), sum(counts), vertices))
    log('Cypresses and stone pines',len(cache),'masters',vertices,'vertices',
        counts,'district, street and foreground instances')
    return dict(masters=len(cache),vertices=vertices,trees=sum(counts),counts=counts)
