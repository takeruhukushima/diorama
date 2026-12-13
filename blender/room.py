"""// MAGI"""

from math import cos, pi, sin

from studio import Vector, groups, pick, rand, section


def mat_floor(base):
    base.box((4.43, 4.55, -.365), (11.95, 9.88, .27), 'cut', .045)
    base.box((4.43, 4.5, -.20), (11.69, 9.53, .145), 'ebony', .025)
    base.box((4.43, 4.5, -.114), (11.35, 9.15, .155), 'umber', .015)
    base.box((4.4, -.06, -.074), (11.48, .21, .176), 'oak', .014)
    base.box((-1.17, 4.55, -.038), (.25, 9.11, .13), 'walnut', .015)
    base.box((2.25, 2.2, -.598), (16.63, 14.6, .12), 'walnut', .02)
    base.box((-.035,3.055,.038),(.23,6.47,.145),'walnut',.018,(0,0,-.294))
    base.box((-1.554,3.544,.007),(3.068,6.62,.025),'ebony',.003,(0,0,-.294))
    floor = base.child('tatami_mats')
    def straw(left, right, front, back, north):
        width, depth = right - left, back - front
        middle, level = (left + right) * .5, (front + back) * .5
        floor.box((middle, level, -.037), (width - .006, depth - .006, .075), 'tatami', .018, grain=int(north))
        for sign in [-1, 1]:
            if north:
                floor.box((middle + sign * (width * .5 - .045), level, -.009), (.087, depth - .007, .03), 'hem', .008)
            else:
                floor.box((middle, level + sign * (depth * .5 - .052), -.009), (width - .007, .101, .03), 'hem', .008)
    for left, right in [(-1.06,2.139), (7.22,9.9)]:
        straw(left, right, .04, 5.54, True)
    for row in [0, 1]:
        straw(2.139, 7.22, .04 + 2.75 * row, 2.79 + 2.75 * row, False)
    for side in [-1.06, 4.42]:
        straw(side, side + 5.48, 5.54, 8.99, False)


def architecture():
    frame = section('castle_study')
    mat_floor(frame)
    wall = frame.child('tokonoma')
    wall.box((5.15, 9.135, 2.89), (9.8, .23, 5.9), 'plaster', .012)
    wall.box((9.99, 8.53, 2.82), (.23, 1.06, 5.75), 'plaster', .014)
    wall.box((6.88, 8.34, .246), (6.16, 1.52, .42), 'walnut', .026)
    wall.box((6.88, 7.575, .251), (6.15, .116, .32), 'cedar', .012)
    wall.box((6.88, 7.528, .062), (6.15, .05, .048), 'ebony', .007)
    for row in range(3):
        wall.box((6.88, 7.79 + .49 * row, .467), (6.16, .488, .084), 'oak', .011)
    wall.box((6.87, 8.965, .559), (6.15, .112, .13), 'walnut', .014)
    for lateral in [4.21, 9.73]:
        wall.box((lateral, 8.975, 2.97), (.143, .2, 4.89), 'umber', .012)
    wall.box((6.865, 7.45, 5.29), (6.33, .14, .88), 'plaster', .01)
    wall.box((6.855, 7.365, 4.997), (6.31, .247, .32), 'walnut', .015, rot=(0,.044,0))
    wall.box((6.86, 7.345, 4.851), (6.33, .26, .036), 'umber', .007, rot=(0,.044,0))
    wall.box((6.93, 7.333, 5.343), (.236, .245, .574), 'umber', .01)
    wall.box((5.36, 7.21, 5.52), (9.64, .32, .24), 'umber', .02)
    wall.box((5.47, 8.21, 5.66), (9.39, 2.26, .1), 'umber')
    wall.box((5.15, 6.99, 5.724), (10.31, .74, .23), 'umber', .018)
    wall.box((.435, 6.718, 5.583), (.986, 1.124, .476), 'walnut', .018)
    wall.box((9.643,7.639,2.773),(.221,.255,5.667),'walnut',.015)
    ceiling = frame.child('cutaway_ceiling')
    ceiling.box((5.373, 5.173, 7.421), (9.926, 8.24, .213), 'umber', rot=(-.245, 0, 0))
    wall.box((3.79, 8.14, 2.81), (.21, 1.76, 5.62), 'cedar', .01)
    for lateral in [1.105, 3.825]:
        wall.box((lateral, 7.175, 2.747), (.244, .324, 5.52), 'cedar', .025)
        wall.box((lateral, 7.006, .139), (.247, .035, .278), 'umber', .005)
        for level in [.15, 1.53, 2.56, 4.52]:
            wall.cyl((lateral, 7.004, level), .028, .018, 'ebony', 12, (pi/2, 0, 0), rim=.005)
    wall.box((3.726, 6.998, 4.44), (.091, .122, .16), 'umber', .012)
    wall.rod((3.73,6.99,4.42), (3.73,6.838,4.48), .031, 'iron', rim=.007)
    wall.box((2.44, 7.24, 5.058), (2.63, .17, 1.12), 'plaster')
    wall.box((2.44, 7.164, 4.563), (2.625, .259, .25), 'walnut', .018)
    shelf = frame.child('bookshelf')
    shelf.box((2.43, 8.615, 2.4), (2.88, .12, 4.38), 'umber', .016)
    shelf.box((1.117, 7.911, 2.33), (.16, 1.49, 4.6), 'walnut', .016)
    shelf.box((2.45, 7.845, .264), (2.65, 1.25, .471), 'walnut', .015)
    for level in [.553, 1.59, 2.67]:
        shelf.box((2.45, 7.89, level - .053), (2.64, 1.414, .106), 'walnut', .014)
        shelf.box((2.45, 7.18, level - .051), (2.64, .071, .097), 'oak', .012)
    shelf.box((2.46, 7.203, .15), (2.61, .084, .226), 'oak', .013)
    left = frame.child('return_screen', (.902, 6.71, 0), (0, 0, -.17))
    left.box((0, 0, 2.78), (.21, 1.12, 5.56), 'walnut', .017)
    left.box((0, -.514, 3.444), (.266, .222, 6.891), 'cedar', .02)
    left.box((-.74, -.43, 2.66), (1.4, .095, 5.36), 'umber')
    left.box((-.73, -.51, 2.69), (1.29, .06, 3.48), 'paper')
    for col in range(7):
        left.box((-.15 - col * .2, -.569, 2.69), (.028, .044, 3.52), 'walnut', .004)
    for row in range(14):
        left.box((-.73, -.566, .935 + row * .27), (1.29, .032, .024), 'cedar', .003)
    left.box((-.74, -.54, .46), (1.305, .12, .927), 'walnut', .012)
    for level in [.92, 2.28, 4.45]:
        left.box((-.74, -.59, level), (1.3, .067, .091), 'umber', .004)
    for part in (wall, left):
        for batch in part.batches.values():
            for point in batch.verts:
                height = min(1, max(0, (point.z - 5.31) / .16))
                point.z += height * max(0, .849 - .096 * (point.x + part.root.location.x))
    return frame, shelf


def shoji(frame):
    first = len(groups)
    door = frame.child('shoji')
    door.box((10, 3.13, 6.25), (.208, 11.88, 3.25), 'plaster')
    door.box((9.972, 3.14, 6.207), (.36, 11.98, .314), 'umber', .012)
    door.box((9.973, 3.09, 4.744), (.34, 11.8, .316), 'walnut', .018)
    door.box((9.961, 3.09, 4.59), (.35, 11.8, .04), 'umber', .006)
    for depth in [.01, 8.384]:
        door.box((9.983, depth, 3.994), (.285, .27, 8.09), 'walnut', .021)
    for depth in [2.55, 5.61]:
        door.box((9.899, depth, 5.435), (.136, .13, 1.2), 'walnut', .01)
    door.box((9.998, 4.38, .042), (.353, 8.83, .097), 'cedar', .01)
    for offset in [-.071, .062]:
        door.box((9.988 + offset, 4.36, .087), (.028, 8.73, .021), 'umber', .003)
    for near, far, offset, count in [(.11, 2.82, 9.96, 5), (6.51, 8.29, 9.948, 4)]:
        middle, length = .5 * (near + far), far - near
        panel = door.child('shoji_panel', (offset, middle, .106))
        panel.grid(1, 1, lambda across, up: (.042, (.5 - across) * length, .713 + up * 3.69), 'shoji')
        for end in [-1, 1]:
            panel.box((0, end * (length / 2 - .05), 2.24), (.164, .108, 4.47), 'cedar', .009)
            panel.box((-.074, end * (length / 2 - .106), 2.24), (.023, .018, 4.47), 'cedar', .003)
        for level in [.068, .737, 2.537, 4.406]:
            panel.box((0, 0, level), (.163, length - .094, .095), 'cedar', .009)
        for row in range(1, 14):
            panel.box((-.006, 0, .75 + 3.65 * row / 14), (.069, length - .17, .027), 'cedar', .005)
        for col in range(1, count):
            panel.box((-.017, (.5 - col / count) * (length - .184), 2.577), (.075, .032, 3.66), 'oak', .004)
        for col in range(8):
            panel.box((0, (.5 - (col + .5) / 8) * (length - .196), .394),
                      (.076, (length - .2) / 8, .59), pick(['oak', 'cedar', 'walnut']), .004, grain=2)
        sign = 1 if near < 1 else -1
        panel.box((-.087, sign * (length / 2 - .053), 1.453), (.018, .053, .228), 'bronze', .008)
        panel.box((-.097, sign * (length / 2 - .053), 1.453), (.006, .035, .18), 'black', .002)
    for part in groups[first:]:
        for batch in part.batches.values():
            for index, coord in enumerate(batch.verts):
                point = Vector(coord)
                at = point + part.root.location
                point.z += max(0, at.z - .76) * (.225 - .0401 * at.y)
                batch.verts[index] = point


def garden():
    exterior = section('castle_exterior')
    exterior.grid(1, 1, lambda across, up: (18, 28 - 11 * across, -5.1 + up * 6.7), 'garden')
    wall = exterior.child('stone_rampart', (-.368, .37, 0))
    wall.box((11.52, 10.57, 1.39), (.339, 4.26, 4.4), 'mortar', .027, rot=(0,-.048,0))
    for row in range(11):
        bottom = -.87 + row * .465
        front = 7.219 + bottom * .202 + rand(-.074,.071)
        west = 11.249 - bottom * .05
        depth = front
        while depth < 12.45:
            length = rand(.53, .95)
            width = rand(.61, .78)
            level = bottom + .224 + rand(-.012, .012)
            front_width = width if row%2 else width*.546
            wall.box((west + front_width * .5, depth + length * .5, level), (front_width, length - .018, rand(.43, .466)),
                     'granite' + str(random_stone()), rand(.034, .065), rot=(rand(-.06,.06), rand(.02,.128), rand(-.081,.081)))
            if row%2 == 0 and depth == front:
                wall.box((west + front_width+.161, depth + .33, level),(.312, .621,.439),
                         'granite' + str(random_stone()),.041,rot=(.037,.073,.015))
            if rand(0, 1) > .55:
                for index in range(10):
                    wall.ball((west + rand(-.011,.052), depth + rand(.019, .35), bottom + .437),
                              (rand(.018,.058), rand(.028, .089), rand(.014,.052)), 'moss', 8, 4)
            depth += length
    for batch in wall.batches.values():
        for point in batch.verts:
            point.x += .027 * sin(3.1 * point.y + 15 * point.z)
            point.y += .023 * cos(13 * point.x - 3.3 * point.z)
            point.z += .022 * sin(5.12 * point.x - 7.23 * point.y)
    ledge = exterior.child('stone_sill')
    for col in range(3):
        depth = -.91
        while depth < 8.2:
            length = rand(.46, .91)
            ledge.box((10.45 + col * .575, depth + .5 * length, -.25), (.561, length - .014, rand(.265,.349)),
                      'granite' + str(random_stone()), .043, rot=(rand(-.042,.042), rand(-.04,.04), rand(-.04,.04)))
            for index in range(int(rand(0, 7))):
                ledge.ball((10.65 + col * .575 + rand(-.12,.09), depth + rand(.02,.45), -.111),
                           (rand(.051,.115), rand(.05,.14), rand(.025,.071)), 'moss', 10, 5)
            depth += length
    roofs = exterior.child('castle_town_roofs')
    for offset, depth, level in [(0, 0, 0), (2.64, -4.84, -.556)]:
        house = roofs.child('tiled_house', (12.876 + offset, 4.26 + depth, level + .423),(0,0,.233))
        house.root.scale = (.687,1,.753)
        house.box((1.83, 2.09, -.89), (3.33, 8.85, 2.28), 'paper', .025)
        house.box((1.7, 2.09, .18), (3.89, 9.31, .24), 'umber', .026)
        for index in range(13):
            house.box((.157, -2 + index * .74, -.42), (.03, .081, .189), 'ebony')
        for sign in [-1, 1]:
            house.box((1.78 + sign * 1.09, 2.15, .845), (2.44, 9.45, .109), 'tile', .01, (0,sign * .457,0))
            if sign < 0:
                for index in range(61):
                    along = -2.54 + index * .156
                    house.rod((-.448, along, .367), (1.813, along, 1.501), .061, 'tile_ridge', 10)
                    house.cyl((-.444, along, .37), .065, .045, 'tile', 10, (0,pi/2,0), rim=.006)
                for index in range(10):
                    house.rod((-.4 + index * .21, -2.55, .389 + index * .104),
                              (-.4 + index * .21, 6.88, .389 + index * .104), .023, 'tile_ridge', 7)
        house.rod((1.78, -2.619, 1.533), (1.78, 6.91, 1.533), .109, 'tile_ridge', 16)


def random_stone():
    return int(rand(0, 5.999))


def scroll(frame):
    hanging = frame.child('scroll_take', (6.264, 8.871, 1.139))
    hanging.box((0, .021, 1.47), (1.866, .042, 2.942), 'scroll_silk', .009)
    for sign in [-1, 1]:
        hanging.box((sign * .906, -.005, 1.47), (.02, .014, 2.91), 'cord', .003)
        hanging.box((0, -.005, 1.382 + sign * 1.028), (1.605, .013, .104), 'flax', .003)
    hanging.box((0, -.007, 1.377), (1.607, .014, 1.995), 'paper', .003)
    hanging.grid(1, 1, lambda across, up: ((across - .5) * 1.603, -.015, .383 + 1.989 * up), 'take')
    for level, cloth in [(.102, 'flax'), (2.724, 'scroll_silk')]:
        hanging.box((0,-.004,level), (1.854,.014,.205 if level < 1 else .323), cloth, .003)
    for level in [0, 2.939]:
        hanging.rod((-1.065, 0, level), (1.065, 0, level), .051, 'black', 24, rim=.007)
        hanging.rod((-.937, 0, level), (.937, 0, level), .056, 'flax' if level < 1 else 'umber', 24, rim=.005)
        for side in [-1, 1]:
            hanging.ring((side * .944, 0, level), .05, .006, 'gold', (0,pi/2,0))
    hanging.tube([(-.697, .012, 2.94), (0,.074,3.239), (.697,.012,2.94)], .013, 'umber_cloth')
    hanging.rod((0,.073,3.24), (0,.158,3.24), .026, 'bronze')


def build_room():
    frame, shelf = architecture()
    shoji(frame)
    garden()
    scroll(frame)
    return frame, shelf


"""// /MAGI"""
