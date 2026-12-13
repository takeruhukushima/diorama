"""// MAGI"""

import math

from studio import Matrix, Vector, cos, pi, pick, rand, rotation, sin, smooth_path, tau, view


def display(frame):
    stand = frame.child('lacquer_stand', (6.113, 8.048, .51), (0,0,.036))
    stand.box((0, 0, .092), (.883, .103, .094), 'umber', .011)
    stand.box((0, -.047, .109), (.869, .017, .027), 'cherry', .003)
    for sign in [-1, 1]:
        side = sign * .396
        stand.box((side,0,.041), (.133,.302,.082), 'umber', .018)
        stand.box((side,0,.09), (.096,.22,.051), 'table', .012)
        stand.tube([(side,-.071,.116), (side,-.01,.227), (side,.007,.392), (side,.071,.526)],
                   [.05,.036,.032,.038], 'umber', 12, 4)
        stand.tube([(side,.022,.372), (side,-.035,.4), (side,-.082,.441), (side,-.104,.528)],
                   [.036,.032,.025,.034], 'table', 12, 4)
        for offset in [-.097,.071]:
            stand.ball((side,offset,.526), (.039,.033,.021), 'oxblood')
    art = stand.child('katana', (0, -.029, .49), (0,-.018,0))
    curve = [(-.522,0,0), (-.32,0,.022), (.138,0,.045), (.57,0,.048), (.901,0,.035), (1.024,0,.021)]
    art.tube(curve, [.061,.061,.058,.054,.051,.046], 'black', 18, 5, .72)
    art.tube([(1.006,0,.025), (1.048,0,.019), (1.066,0,.016)], [.05,.047,.021], 'brushed', 16, 3, .82)
    art.rod((-.548,0,0), (-1.135,0,-.069), .046, 'silk_navy', 14)
    for index in range(10):
        center = -.593 - index * .053
        level = (center + .553) * .115
        art.ball((center,-.041,level), (.018,.007,.019), 'linen', 7, 4)
        art.ring((center-.016,0,level), .044,.009,'black',(0,pi/2-.37,0),16,5)
    for side, level, radius, thickness, mat in [(-1.138,-.068,.049,.045,'brass'), (-.553,0,.067,.048,'brass'),
                                               (-.53,0,.131,.045,'bronze'), (-.513,0,.125,.012,'gold'),
                                               (-.497,0,.067,.03,'antique_gold')]:
        art.cyl((side,0,level),radius,thickness,mat,24,(0,pi/2-.088,0),rim=.006)
    for index in range(12):
        art.ring((-.33 + .026 * index,0,.026 + .00125 * index), .059,.012,'charcoal',(0,pi/2,0),16,6, (.99,.87))
    art.tube([(-.21,-.05,.027),(-.285,-.074,-.035),(-.099,-.066,-.009),(.069,-.069,-.06)],.016,'deep',8,5)
    art.tube([(-.22,-.049,.017),(-.139,-.079,-.023),(-.043,-.076,-.058),(.113,-.071,-.022)],.014,'armour',8,5)


def bonsai(frame):
    tree = frame.child('bonsai', (8.252, 8.268, .514), (0,0,-.08))
    vessel = tree.child('bonsai_pot')
    for side in [-1,1]:
        for end in [-1,1]:
            vessel.box((side*.309,end*.147,.032), (.106,.085,.06), 'glaze', .016)
    vessel.box((0,0,.064),(.724,.41,.049),'glaze',.016)
    vessel.box((0,0,.155),(.792,.452,.176),'glaze',.034)
    vessel.box((0,0,.234),(.901,.536,.053),'glaze',.022)
    vessel.box((0,0,.262),(.81,.473,.019),'soil',.009)
    for index in range(205):
        side, depth = rand(-.382,.382), rand(-.212,.212)
        size = rand(.017,.044)
        vessel.ball((side,depth,.269 + .048 * math.exp(-17 * (side * side + depth * depth))),
                    (size,size * .83,size * .62), pick(['moss','moss','leaf','needle','soil','moss_light']), 6, 4)
    trunk = tree.child('pine_trunk')
    def woody(points, radii, weathered=False):
        trunk.tube(points, radii, 'root', 12 if weathered else 8, 5, .87)
        if weathered:
            for line in range(9):
                phase = line * tau/9
                knurled = [(side + .87*radius*cos(phase+level*4), depth + .83*radius*sin(phase+level*4), level)
                           for (side, depth, level), radius in zip(points, radii)]
                trunk.tube(knurled, [radius * rand(.09,.22) for radius in radii], pick(['root','umber','walnut']), 5, 4)
    woody([(-.074,.011,.298),(-.046,0,.463),(.085,.015,.576),(.124,.026,.674),(.093,.038,.755),
           (-.048,0,.911),(-.068,0,1.036),(.067,.022,1.197),(.056,.012,1.312),(-.026,.009,1.482),
           (-.031,-.008,1.619),(.021,0,1.717)], [.105,.085,.077,.071,.063,.059,.057,.047,.043,.035,.026,.009], True)
    for index in range(8):
        angle = index * tau/8
        woody([(-.06,0,.427),(-.068+.072*cos(angle),.072*sin(angle),.357),
               (-.06+.174*cos(angle),.14*sin(angle),.309),(-.053+.265*cos(angle+.24),.184*sin(angle),.277)],
              [.035,.032,.021,.003])
    needles = tree.child('pine_needles')
    def tuft(center, size):
        pivot = Vector(center)
        needles.ball(pivot, (size*.73,size*.659,size*.276), pick(['leaf_shadow','leaf','leaf']), 9, 5)
        petals = {mat: ([], []) for mat in ['leaf','needle','tips','leaf_shadow']}
        for index in range(86):
            angle = rand(0, tau)
            length = rand(.23,1.32)
            rise = rand(-.25, 1.19) * (1 - length * .38)
            shaft = size * Vector((length*cos(angle), length*sin(angle)*.9, rise))
            start = pivot + shaft * rand(.12,.53) - Vector((0,0,.07*size))
            tip = pivot + shaft
            normal = Vector((-sin(angle), cos(angle), .34)) * size * rand(.049,.084)
            tint = pick(['leaf','needle','tips','tips']) if rise > .36 else pick(['leaf_shadow','leaf','needle'])
            vertices, triangles = petals[tint]
            offset = len(vertices)
            mid = start.lerp(tip,.48)
            vertices.extend([start, mid - normal, mid + normal, tip, tip + normal * 1.43 - Vector((0,0,.016))])
            triangles.extend([(offset,offset+1,offset+2), (offset+1,offset+2,offset+3), (offset,offset+2,offset+4)])
        for mat, (vertices, triangles) in petals.items():
            needles.put(vertices,triangles,mat)
    for start, finish, span, count in [
        ((.11,0,.73), (-.607,-.04,.79), .33, 13), ((.077,0,.767), (.481,.016,.843), .25, 10),
        ((-.061,0,1.015), (.523,.025,1.001), .253, 11), ((-.042,0,1.049), (-.349,.104,1.075), .195, 7),
        ((.059,0,1.225),(-.296,-.056,1.256), .29, 10), ((.065,0,1.224),(.283,.081,1.31),.239,8),
        ((-.025,0,1.488),(-.141,0,1.562),.292,12), ((-.027,0,1.579),(.058,.017,1.728),.196,8)]:
        junction = Vector(start).lerp(Vector(finish), .47) + Vector((0,.016,-.091))
        woody([start,junction,finish],[.038,.027,.01])
        for index in range(count):
            angle = tau * index/count
            scale = span * rand(.1,1.04)
            tip = Vector(finish) + Vector((cos(angle)*scale,sin(angle)*scale*.75,.075 - .25*scale + rand(-.033,.043)))
            base = Vector(finish).lerp(junction, rand(.19,.7))
            woody([base,base.lerp(tip,.67)-Vector((0,0,.038)),tip],[.014,.01,.002])
            tuft(tip,rand(.091,.146))


def butterfly(frame):
    morpho = frame.child('blue_butterfly', (7.176, 7.174, 1.963), rotation(view) @ Matrix.Rotation(-.49,3,'Z'))
    morpho.ball((0,0,.011), (.018,.112,.016), 'wing_edge', 14, 10)
    morpho.ball((0,.049,.014), (.022,.043,.022), 'wing_shadow', 14, 8)
    morpho.ball((0,.089,.014),.02,'wing_edge',12,7)
    for sign in [-1,1]:
        morpho.tube([(0,.091,.013), (sign*.028,.131,.019), (sign*.053,.151,.016),
                     (sign*.072,.168,.023)], [.0037,.003,.0024,.002], 'black', 5, 4)
        morpho.ball((sign*.072,.168,.023),.0043,'black',7,5)
        wing = morpho.child('morpho_wing', (0,0,0), (0, -sign * (.47 if sign == 1 else .317), 0))
        for upper in [False, True]:
            outline = ([(.01,.069),(.087,.179),(.198,.276),(.308,.313),(.358,.296),(.347,.238),(.319,.16),
                        (.286,.075),(.249,.013),(.177,-.04),(.072,-.056),(.01,-.026)] if upper else
                       [(.018,.028),(.182,.051),(.263,.01),(.269,-.058),(.246,-.128),(.188,-.175),
                        (.16,-.192),(.126,-.196),(.097,-.202),(.06,-.188),(.028,-.137),(.008,-.054)])
            border = smooth_path(outline, 4)
            def position(index, scale):
                lateral, length = border[index]
                return Vector((sign*lateral*scale, length*scale + (.014 if upper else -.018)*(1-scale),
                               sin(scale * pi)*.025 + (.009 if upper else 0) + .04*lateral*sin(length*6)))
            for low, high, shade in [(0,.163,'wing_shadow'),(.163,.314,'azure'),(.314,.513,'cyan'),(.513,.70,'azure'),
                                     (.70,.816,'wing'),(.816,.912,'wing_shadow'),(.912,1,'wing_edge')]:
                for index in range(len(border)-1):
                    jitter = .018 * sin(1.64 * index) if high < .99 else 0
                    wing.put([position(index,low),position(index,high+jitter),position(index+1,high+jitter),position(index+1,low)],
                             [(0,1,2,3)],shade)
            for index in range(3, len(border) - 1, 4):
                route = [position(max(0,index-2), .136),position(index-1,.55),position(index, .966)]
                wing.tube([point + Vector((0,0,.003)) for point in route], [.0037,.002,.0014], 'wing_shadow', 5, 3)
                if (upper and index > 8) or (not upper and index > 11):
                    wing.ball(position(index,.95) + Vector((0,0,.002)), (.005,.004,.0022), 'cream', 7,4)


def furnish_alcove(frame):
    display(frame)
    bonsai(frame)
    butterfly(frame)


"""// /MAGI"""
