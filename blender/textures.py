"""// MAGI"""

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


target = Path(sys.argv[1])
target.mkdir(parents=True, exist_ok=True)
random.seed(931)
rng = np.random.default_rng(234)
rand = random.uniform
tau = math.tau


def save(array, name):
    Image.fromarray(np.clip(array, 0, 255).astype('uint8')).save(target / f'{name}.png')


def noise(width, height, cols, rows):
    grid = rng.normal(size=(rows, cols)).astype('float32')
    tiled = Image.fromarray(np.pad(grid, 2, mode='wrap'))
    return np.array(tiled.resize((width, height), Image.Resampling.BICUBIC,
                                 box=(2, 2, 2 + cols, 2 + rows)))


def field(width, height):
    return np.arange(width)[None, :] / width, np.arange(height)[:, None] / height


def surface(name, tone, tint=(1, 1, 1), offset=(0, 0, 0)):
    save(tone[:, :, None] * np.array(tint) + np.array(offset), name)


def timber():
    width, height = 2048, 1024
    along, cross = field(width, height)
    bend = noise(width, height, 6, 5) * .013 + noise(width, height, 17, 17) * .0023
    tone = noise(width, height, 3, 19) * 13 + noise(width, height, 11, 40) * 5
    for center, level, size in [(.22, .25, .045), (.71, .72, .055), (.88, .35, .023), (.6, .06, .026)]:
        length = (along - center) / size
        lateral = (cross - level) / size
        radius = np.sqrt(length ** 2 + lateral ** 2)
        bend += np.exp(-(length * .44) ** 2 - (lateral * .68) ** 2) * lateral * size * .74
        tone += (np.sin(radius * 35) * 34 - 83) * np.exp(-radius ** 2 * 2.8)
    wave = cross + bend + noise(width, height, 22, 24) * .001
    phase = tau * (wave * 55 + noise(width, height, 4, 36) * .19)
    tone += (np.sin(phase) + 1) ** 3 * -3 + 5 * np.sin(phase * 2.0)
    tone += noise(width, height, 9, 185) * 10 + noise(width, height, 50, 430) * 13
    tone += noise(width, height, 170, 680) * 14 + rng.normal(0, 9, (height, width))
    tone += np.maximum(0, noise(width, height, 67, 123) - 1.91) * -47
    tone += np.maximum(0, noise(width, height, 24, 330) - 1.43) * 37
    tone += np.maximum(0, noise(width, height, 32, 570) - 1.7) * -39
    tone += noise(width, height, 32, 47) * 9 + noise(width, height, 128, 221) * 9
    tone += np.maximum(0, noise(width, height, 55, 147) - 1.52) * -65
    tone += np.maximum(0, noise(width, height, 19, 189) - 1.27) * 46
    surface('cedar', tone, (1.12, .98, .85), (139, 97, 70))
    surface('figured', tone, (1, .94, .91), (106, 76, 58))


def weave():
    size = 1024
    along, cross = field(size, size)
    stripe = along * 27 + .037 * noise(size, size, 17, 5)
    width = np.abs(np.sin(tau * stripe / 2))
    offset = np.floor(stripe) % 2 * .49
    stalk = cross * 98 + .07 * noise(size, size, 19, 29) + offset
    ridge = np.maximum(0, np.sin(stalk * tau) + .46)
    value = noise(size, size, 12, 158) * 8 + rng.normal(0, 5, (size, size))
    value += (width ** .43 - 1) * 61 + (ridge ** .74 - .74) * 38
    value -= np.exp(-width * 16) * 17
    value += noise(size, size, 89, 16) * 10 + noise(size, size, 21, 8) * 5
    surface('rush', value, (.96, 1, 1.03), (208, 184, 124))
    cloud = sum(noise(size, size, 2 ** power, 2 ** power) * (10 - .65 * power) for power in range(2, 10))
    grit = rng.normal(0, 11, (size, size))
    surface('lime', cloud * .57 + grit * .78 - np.maximum(0, -cloud - 33) * 1.7,
            (1, .96, .87), (169, 139, 102))
    surface('stone', cloud * 2.17 + grit * 2.5, (1, 1, 1.02), (151, 147, 132))
    surface('washi', cloud * .29 + grit * .45, (1, 1.04, .99), (239, 222, 190))
    surface('moss', cloud * 1.12 + grit, (.97, .96, .49), (112, 119, 49))
    surface('ceramic', cloud * 1.6 + grit * .52, (1.17, 1, .82), (107, 124, 107))


def brocade(name, base, bright, pattern):
    size = 768
    tile = Image.new('RGB', (size, size), base)
    draw = ImageDraw.Draw(tile)
    for row in range(-2, 11):
        for col in range(-1, 10):
            center = col * 96 + (row % 2) * 48
            level = row * 96 if pattern != 'waves' else row * 48
            if pattern == 'waves':
                for radius in [12, 22, 32, 42, 48]:
                    draw.arc((center - radius, level - radius, center + radius, level + radius), 180, 360,
                             fill=bright, width=3)
            elif pattern == 'flower':
                for index in range(8):
                    angle = tau * index / 8
                    petal = [(center + math.cos(angle + diff) * radial, level + math.sin(angle + diff) * radial)
                             for diff, radial in [(0, 7), (.36, 21), (.21, 34), (0, 39), (-.21, 34), (-.36, 21)]]
                    draw.polygon(petal, fill=bright)
                draw.ellipse((center - 6, level - 6, center + 6, level + 6), fill=bright)
            else:
                for radius in [27, 34, 47]:
                    draw.line([(center, level + radius), (center + radius, level), (center, level - radius),
                               (center - radius, level), (center, level + radius)], fill=bright, width=3)
    along, cross = field(size, size)
    tone = 5 * np.cos(tau * along * 153) + 6 * np.cos(tau * cross * 181)
    tone += noise(size, size, 15, 15) * 11 + rng.normal(0, 13, (size, size))
    tone += noise(size, size, 77, 69) * 12 + noise(size, size, 128, 240) * 13
    save(np.asarray(tile) + tone[:, :, None], name)


def calligraphy():
    source = Image.open(Path(__file__).resolve().parents[1] / 'blender' / 'diorama.jpeg').convert('L')
    corners = [(598, 272), (606, 554), (838, 537), (833, 261)]
    quad = [val for pixel in corners for val in (pixel[0] * source.width / 1920, pixel[1] * source.height / 1280)]
    width, height = 768, 928
    sheet = source.transform((width, height), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC)
    ink = np.clip((105 - np.array(sheet).astype(float)) / 58, 0, 1)
    ink[int(height * .864):, :int(width * .31)] = 0
    ink[:, :20] = 0
    ink[:, -42:] = 0
    ink[:, :60] = 0
    paper = np.array(Image.open(target / 'washi.png').resize((width, height)))
    texture = noise(width, height, 54, 67) * 4 + rng.normal(0, 3, (height, width))
    shade = np.array((224, 194, 155)) + (paper.astype(float) - (239, 222, 190)) * 3.3
    save(shade * (1 - ink[:, :, None]) + ink[:, :, None] *
         (texture[:, :, None] + np.array((20, 16, 16))), 'take')


def globe():
    width, height = 1536, 768
    continents = [
        [(-168, 67), (-158, 72), (-132, 70), (-119, 73), (-95, 72), (-86, 67), (-75, 70), (-59, 55), (-72, 47), (-80, 33), (-80, 26), (-85, 29), (-98, 26), (-95, 18), (-83, 21), (-77, 8), (-87, 13), (-105, 20), (-115, 33), (-124, 40), (-128, 52), (-146, 60), (-165, 57)],
        [(-80, 9), (-68, 12), (-51, 4), (-35, -7), (-42, -23), (-53, -32), (-62, -41), (-67, -55), (-74, -48), (-72, -18), (-81, -4)],
        [(-73, 80), (-33, 83), (-17, 73), (-46, 59), (-54, 71)],
        [(-17, 16), (-5, 36), (10, 37), (23, 32), (33, 31), (44, 11), (51, 13), (43, -1), (39, -13), (29, -34), (19, -34), (11, -8), (9, 3), (1, 5), (-10, 5)],
        [(-10, 37), (-8, 44), (-2, 44), (-5, 49), (8, 53), (12, 57), (4, 61), (18, 70), (28, 71), (41, 65), (65, 68), (73, 73), (96, 77), (110, 73), (135, 71), (153, 71), (177, 65), (165, 58), (163, 51), (157, 51), (158, 61), (140, 53), (141, 48), (130, 41), (128, 34), (124, 37), (120, 34), (121, 27), (107, 21), (109, 12), (104, 9), (99, 16), (102, 3), (97, 6), (94, 18), (88, 23), (78, 8), (73, 13), (68, 23), (59, 26), (49, 29), (56, 22), (45, 13), (39, 14), (34, 32), (27, 37), (17, 41), (15, 38), (11, 44), (3, 43)],
        [(112, -22), (122, -17), (128, -15), (132, -11), (139, -16), (143, -11), (154, -25), (151, -35), (142, -39), (131, -32), (115, -35)],
        [(129, 31), (135, 34), (140, 36), (141, 41), (143, 39), (141, 35), (135, 33)],
        [(141, 42), (142, 46), (146, 44), (144, 42)], [(121, 25), (122, 21), (120, 22)],
        [(96, 5), (105, -5), (113, -7), (115, -9), (104, -7)], [(109, 2), (118, 7), (119, -3), (111, -4)],
        [(132, -3), (144, -2), (150, -9), (140, -8)], [(49, -12), (46, -25), (44, -21)],
        [(174, -35), (178, -39), (169, -47), (166, -45)], [(-5, 50), (-6, 59), (1, 53)],
        [(119, 18), (123, 16), (125, 7), (121, 12)], [(125, 5), (128, 2), (125, -4)],
    ]
    mask = Image.new('L', (width, height))
    draw = ImageDraw.Draw(mask)
    for coast in continents:
        draw.polygon([((lon + 180) * width / 360, (90 - lat) * height / 180) for lon, lat in coast], fill=255)
    along, cross = field(width, height)
    earth = np.array(mask.filter(ImageFilter.GaussianBlur(4))).astype(float)
    earth += noise(width, height, 75, 38) * 40 + noise(width, height, 310, 155) * 22
    land = earth > 127
    edges = np.asarray(Image.fromarray(land.astype('uint8') * 255).filter(ImageFilter.MaxFilter(7))) > 0
    detail = noise(width, height, 26, 13) * 13 + noise(width, height, 112, 56) * 10
    detail += rng.normal(0, 11, (height, width))
    grid = (np.abs(np.sin(along * 24 * math.pi)) < .042) | (np.abs(np.sin(cross * 12 * math.pi)) < .042)
    ocean = (225, 196, 139) + (detail * .68)[:, :, None]
    forest = (136, 135, 86) + (detail * 1.2)[:, :, None] * np.array((1.4, 1, .8))
    colors = np.where(land[:, :, None], forest, ocean)
    colors[edges & ~land] *= .55
    colors[grid] *= .68
    save(colors, 'atlas')


def drawing(name):
    paper = Image.open(target / 'washi.png').resize((512, 720))
    draw = ImageDraw.Draw(paper)
    soot = (48, 41, 33)
    red = (155, 70, 45)
    for inset in (28, 33):
        draw.rectangle((inset, inset, 512 - inset, 720 - inset), outline=(162, 117, 72), width=2)
    if name == 'helix':
        for offset in range(0, 571, 15):
            lateral = 107 * math.sin(offset * tau / 260)
            draw.line((256 - lateral, 75 + offset, 256 + lateral, 75 + offset), fill=red, width=4)
        for delta in [-1, 1]:
            draw.line([(256 + delta * 107 * math.sin(offset * tau / 260), offset + 75) for offset in range(571)],
                      fill=soot, width=10)
    elif name == 'astronomy':
        for radius in [20, 51, 82, 105, 139, 162, 190]:
            draw.ellipse((256 - radius, 350 - radius, 256 + radius, 350 + radius), outline=soot, width=3)
            phase = rand(0, tau)
            center, level = 256 + radius * math.cos(phase), 350 + radius * math.sin(phase)
            draw.ellipse((center - 10, level - 10, center + 10, level + 10), fill=red)
        for index in range(16):
            phase = tau * index / 16
            draw.line((256, 350, 256 + 190 * math.cos(phase), 350 + 190 * math.sin(phase)), fill=red, width=2)
    else:
        def sprig(origin, angle, length, steps):
            center, level = origin
            tip = center + length * math.sin(angle), level - length * math.cos(angle)
            draw.line([origin, tip], fill=soot, width=steps + 3)
            if steps and steps < 4:
                for side in [-1,1]:
                    base = (.61 * tip[0] + .39 * center, .61 * tip[1] + .39 * level)
                    draw.polygon([base, (base[0]+side*14,base[1]-21), (base[0]+side*54,base[1]-26),
                                  (base[0]+side*31,base[1]-6)], fill=(86,96,64))
            if steps:
                for side in [-1, 1]:
                    sprig(tip, angle + side * rand(.24, .79), length * rand(.62, .83), steps - 1)
            else:
                for index in range(5):
                    theta = index * tau / 5
                    origin = tip[0] + 11 * math.cos(theta), tip[1] + 11 * math.sin(theta)
                    draw.ellipse((origin[0] - 7, origin[1] - 7, origin[0] + 7, origin[1] + 7),
                                 outline=red, width=3)
        sprig((248, 640), -.06, 168, 4)
    paper.save(target / f'{name}.png')


def garden():
    size = 1024
    along, cross = field(size, size)
    value = noise(size, size, 11, 14) * 29 + noise(size, size, 29, 30) * 20
    value += noise(size, size, 87, 64) * 17
    amount = np.clip(.93 - cross * 1.24 + value * .007, 0, 1)[:, :, None]
    texture = amount * (242, 244, 245) + (1 - amount) * (89, 111, 66)
    image = Image.fromarray(np.clip(texture, 0, 255).astype('uint8'))
    draw = ImageDraw.Draw(image, 'RGBA')
    for index in range(1900):
        center, level, radius = rand(0, size), rand(0, size), rand(2, 20)
        draw.ellipse((center - radius, level - radius, center + radius, level + radius),
                     fill=(255, 252, 224, random.randint(20, 130)))
    image.filter(ImageFilter.GaussianBlur(5)).save(target / 'garden.png')


def lens_shading():
    width, height = 768, 512
    across, down = field(width, height)
    radial = ((across - .552) / .79) ** 2 + ((down - .601) / .859) ** 2
    shade = 1 - .417 * radial ** 1.7 - .283 * (1 - down) ** 3
    shade += .03 * np.exp(-((across - .39) ** 2 + (down - .651) ** 2) * 21)
    save(255 * np.clip(shade, .32, 1), 'lens_shading')


timber()
weave()
lens_shading()
brocade('indigo', (44, 65, 85), (87, 109, 129), 'waves')
brocade('silk', (79, 64, 51), (112, 91, 67), 'flower')
brocade('plum', (110, 69, 56), (186, 145, 97), 'flower')
brocade('border', (24, 24, 35), (57, 53, 55), 'diamond')
brocade('flax', (158, 131, 102), (222, 188, 132), 'diamond')
calligraphy()
globe()
garden()
for illustration in ('helix', 'botany', 'astronomy'):
    drawing(illustration)

"""// /MAGI"""
