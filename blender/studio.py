"""// MAGI"""

import math
import random
import sys
from collections import defaultdict
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector


args = sys.argv[sys.argv.index('--') + 1:]
maps = Path(args[0]) / 'maps'
random.seed(3452)
rand = random.uniform
pick = random.choice
origin = (0, 0, 0)
vertical = Vector((0, 0, 1))
pitch = radians(16.8)
yaw = math.atan(.4)
view = (pi / 2 - pitch, 0, -yaw)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
materials = {}
scales = {}
groups = []


def linear(color):
    return tuple(((int(color[index:index + 2], 16) / 255 + .055) / 1.055) ** 2.4
                 for index in (0, 2, 4)) + (1,)


def material(name, color, rough=.53, metal=0, texture=None, scale=(1, 1), relief=0,
             emission=0, translucency=0, coat=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = linear(color)
    materials[name] = mat
    scales[name] = scale
    nodes = mat.node_tree.nodes
    connect = mat.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = linear(color)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Coat Weight'].default_value = coat
    shader.inputs['Emission Strength'].default_value = emission
    shader.inputs['Emission Color'].default_value = linear(color)
    if texture:
        image = nodes.new('ShaderNodeTexImage')
        image.image = bpy.data.images.load(str(maps / (texture + '.png')), check_existing=True)
        image.location = (-750, 150)
        output = image.outputs['Color']
        if color != 'ffffff':
            mix = nodes.new('ShaderNodeMixRGB')
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1
            mix.inputs[2].default_value = linear(color)
            mix.location = (-470, 230)
            connect(output, mix.inputs[1])
            output = mix.outputs[0]
        connect(output, shader.inputs['Base Color'])
        if emission:
            connect(output, shader.inputs['Emission Color'])
        if relief:
            bump = nodes.new('ShaderNodeBump')
            bump.location = (-390, -220)
            bump.inputs['Strength'].default_value = .52
            bump.inputs['Distance'].default_value = relief
            connect(image.outputs['Color'], bump.inputs['Height'])
            connect(bump.outputs['Normal'], shader.inputs['Normal'])
    if translucency:
        scattering = nodes.new('ShaderNodeBsdfTranslucent')
        scattering.location = (210, -310)
        connect(output, scattering.inputs['Color'])
        mixer = nodes.new('ShaderNodeMixShader')
        mixer.location = (480, 90)
        mixer.inputs[0].default_value = translucency
        connect(shader.outputs[0], mixer.inputs[1])
        connect(scattering.outputs[0], mixer.inputs[2])
        nodes['Material Output'].location = (750, 120)
        connect(mixer.outputs[0], nodes['Material Output'].inputs['Surface'])
    return mat


def palette():
    for name, tint, rough, texture, size in [
        ('cedar', 'c7c0ba', .49, 'cedar', (3.9, 1.24)), ('oak', 'ddd9d9', .49, 'cedar', (3.05, 1.47)),
        ('walnut', 'e1dee2', .47, 'figured', (3.7, 1.51)), ('umber', 'b5acab', .41, 'figured', (3, 1.12)),
        ('ebony', '655d59', .36, 'figured', (3, 1.4)), ('table', 'f9f1ed', .39, 'figured', (3.49, 1.16)),
        ('root', 'd1c8bb', .76, 'figured', (.72, .47)), ('honey', 'fffae7', .41, 'cedar', (1.2, .75)),
        ('cherry', 'fcada7', .33, 'figured', (1.75, .52)), ('pinewood', 'ffc995', .46, 'washi', (2, 1))]:
        material(name, tint, rough, texture=texture, scale=size, relief=.021 if name != 'root' else .08)
    for name, tex, size, relief in [('plaster', 'lime', (3.9, 3.9), .036), ('tatami', 'rush', (1.55, 1.5), .012),
                                     ('hem', 'border', (.55, .55), .008), ('paper', 'washi', (1, 1), .007),
                                     ('scroll_silk', 'silk', (.97, .97), .012), ('moss', 'moss', (.66, .66), .06),
                                     ('silk_blue', 'indigo', (.51, .51), .01), ('flax', 'flax', (.8, .8), .01),
                                     ('damask', 'plum', (.76, .76), .007), ('take', 'take', (1, 1), .003),
                                     ('atlas', 'atlas', (1, 1), .004), ('helix', 'helix', (1, 1), 0),
                                     ('botany', 'botany', (1, 1), 0), ('astronomy', 'astronomy', (1, 1), 0)]:
        material(name, 'ffffff', .72, texture=tex, scale=size, relief=relief)
    material('tea_glaze', 'ffffff', .25, texture='ceramic', relief=.004, coat=.35)
    material('shoji', 'fffbf5', .86, texture='washi', scale=(2, 2), relief=.01, emission=.19, translucency=.72)
    material('garden', 'ffffff', 1, texture='garden', emission=2.18)
    for index, tint in enumerate(['c4c3bb', 'dfddda', 'f1eeed', 'adada7', 'c3c1cb', 'ada896']):
        material('granite' + str(index), tint, .86, texture='stone', relief=.14, scale=(.9, .88))
    for name, color, reflect, rough in [
        ('gold', 'd8a856', .82, .34), ('antique_gold', 'ac7d47', .8, .4), ('gilt', 'f5cf86', .73, .31),
        ('brass', 'b98548', .83, .29), ('bronze', '87512e', .72, .34), ('brushed', 'caa56c', .66, .3),
        ('copper', 'ac634d', .83, .32), ('wire', 'd28565', .74, .32), ('iron', '474143', .65, .37),
        ('steel', '858388', .71, .3), ('pewter', 'b1b5b4', .76, .23), ('mirror', 'd3e0eb', .7, .19),
        ('lacquer', '240f11', .24, .22), ('oxblood', '632620', .16, .27), ('black', '121115', .34, .28),
        ('armour', '212331', .53, .31), ('plate', '323443', .6, .31), ('deep', '131622', .31, .37),
        ('glaze', '54352c', .15, .32), ('celadon', '7da8a0', .13, .24), ('tea', '566221', 0, .19),
        ('porcelain', 'f1e4cb', .04, .2), ('amber', '64311e', .14, .19), ('vial', '4cc3c6', .16, .24),
        ('denim', '27405b', .42, .31), ('sapphire', '2b5479', .45, .26), ('enamel', 'f3dbad', .37, .29),
        ('tile', '505761', .24, .43), ('tile_ridge', '69717b', .23, .42)]:
        material(name, color, rough, reflect, coat=.24 if rough < .31 else 0)
    for name, color in {
        'linen': 'e1cb9f', 'straw': 'ca9555', 'sand': 'b79772', 'leather': '693e2a', 'string': 'e7d9bf',
        'red': '9c3e2c', 'saffron': 'c47938', 'silk_navy': '172236', 'blue': '32435c', 'sumi': '191619',
        'umber_cloth': '56443e', 'soil': '34261d', 'leaf_shadow': '273622', 'leaf': '425031',
        'needle': '646f3f', 'tips': '8a8e52', 'moss_light': 'a4a058', 'cord': 'ac946f', 'cover': '3c332c',
        'charcoal': '343038', 'cut': '161516', 'backdrop': '151215', 'mortar': '55534a',
        'sky': 'f1f0e9', 'cream': 'eed6af', 'dust': '84705f', 'wing_edge': '0e1223', 'chalk': 'fcf0d8',
        'spine': '3f594d', 'clay': '9b7159', 'teal': '365959', 'bone': 'fff1d4', 'smoke': 'c7b39a'
    }.items():
        material(name, color, .77)
    for name, color in [('wing_shadow', '17377e'), ('wing', '137dee'), ('azure', '10adff'), ('cyan', '53e3ff')]:
        material(name, color, .33, .22, emission=.31, coat=.24)


def rotation(value):
    if isinstance(value, Matrix):
        return value
    return Euler(value).to_matrix()


def direction(delta):
    return vertical.rotation_difference(Vector(delta).normalized()).to_matrix()


def smooth_path(points, density):
    coords = [Vector(item) for item in points]
    if density == 1:
        return coords
    padded = [coords[0], *coords, coords[-1]]
    result = []
    for previous, start, finish, after in zip(padded, padded[1:], padded[2:], padded[3:]):
        for step in range(density):
            weight = step / density
            result.append(start + ((finish - previous) +
                          ((2 * previous - 5 * start + 4 * finish - after) +
                           (3 * start - previous - 3 * finish + after) * weight) * weight) * (.5 * weight))
    return result + [coords[-1]]


class Buffer:
    def __init__(self):
        self.verts, self.faces, self.uvs, self.indexes, self.smooth = [], [], [], [], []
        self.slots = {}

    def put(self, coords, polygons, mat, smooth, uvs):
        if not polygons:
            return
        offset = len(self.verts)
        self.verts.extend(coords)
        slot = self.slots.setdefault(mat, len(self.slots))
        self.indexes.extend([slot] * len(polygons))
        self.smooth.extend([smooth] * len(polygons))
        for index, face in enumerate(polygons):
            self.faces.append(tuple(offset + vertex for vertex in face))
            if uvs:
                self.uvs.extend(uvs[index])
            else:
                self.uvs.extend([(0, 0)] * len(face))

    def build(self, group, radius):
        name = group.name + ('.carving' if radius else '.form')
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for key in self.slots:
            mesh.materials.append(materials[key])
        mesh.polygons.foreach_set('material_index', self.indexes)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.uv_layers.new(name='grain').data.foreach_set('uv', [coord for pair in self.uvs for coord in pair])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        group.collection.objects.link(obj)
        obj.parent = group.root
        if group.name == 'cutaway_ceiling':
            obj.visible_camera = False
            obj.hide_set(True)
            obj['render_only'] = True
        if radius:
            chamfer = obj.modifiers.new('Soft edges', 'BEVEL')
            chamfer.width = radius
            chamfer.segments = 3 if radius > .009 else 2
            chamfer.limit_method = 'ANGLE'
            chamfer.harden_normals = True
            chamfer.use_clamp_overlap = False
        return len(self.verts)


class Group:
    def __init__(self, name, location=origin, rot=origin, parent=None, collection=None):
        self.name = name
        self.collection = collection or (parent.collection if parent else scene.collection)
        self.root = bpy.data.objects.new(name, None)
        self.root.empty_display_type = 'PLAIN_AXES'
        self.root.empty_display_size = .08
        self.collection.objects.link(self.root)
        self.root.parent = parent.root if parent else None
        self.root.location = location
        self.root.rotation_euler = rotation(rot).to_euler()
        self.batches = defaultdict(Buffer)
        groups.append(self)

    def child(self, name, location=origin, rot=origin):
        return Group(name, location, rot, self)

    def put(self, coords, faces, mat, smooth=False, uvs=None, bevel=0):
        self.batches[bevel].put(coords, faces, mat, smooth, uvs)

    def box(self, center, dims, mat, bevel=0, rot=origin, grain=None):
        corners = [(-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1), (-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1)]
        local = [tuple(value * dim / 2 for value, dim in zip(corner, dims)) for corner in corners]
        coords = [rotation(rot) @ Vector(point) + Vector(center) for point in local]
        faces = [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]
        shift = (rand(0, 1), rand(0, 1))
        size = scales[mat]
        uvs = []
        for face, axes in zip(faces, [(0,1), (0,1), (0,2), (1,2), (0,2), (1,2)]):
            along, across = sorted(axes, key=lambda axis: (axis == grain, dims[axis]), reverse=True)
            uvs.append([(shift[0] + local[vertex][along] / size[0], shift[1] + local[vertex][across] / size[1]) for vertex in face])
        self.put(coords, faces, mat, uvs=uvs, bevel=min(bevel, min(dims) * .42))

    def grid(self, cols, rows, calc, mat, uscale=1, vscale=1, smooth=True):
        coords, faces, uvs = [], [], []
        for row in range(rows + 1):
            for col in range(cols + 1):
                coords.append(calc(col / cols, row / rows))
                if col < cols and row < rows:
                    index = len(coords) - 1
                    faces.append((index, index + 1, index + cols + 2, index + cols + 1))
                    uvs.append([((col + dx) * uscale / cols, (row + dy) * vscale / rows)
                                for dx, dy in [(0,0), (1,0), (1,1), (0,1)]])
        self.put(coords, faces, mat, smooth, uvs)

    def lathe(self, center, profile, mat, sides=28, rot=origin, smooth=True, stretch=(1, 1), uv=(1, 1)):
        matrix = rotation(rot)
        pivot = Vector(center)
        def sample(around, along):
            radius, level = profile[round(along * (len(profile) - 1))]
            return matrix @ Vector((stretch[0] * radius * cos(tau * around),
                                    stretch[1] * radius * sin(tau * around), level)) + pivot
        self.grid(sides, len(profile) - 1, sample, mat, *uv, smooth=smooth)

    def ball(self, center, radius, mat, sides=16, rows=9, rot=origin):
        width, depth, height = (radius,) * 3 if isinstance(radius, (float, int)) else radius
        self.lathe(center, [(cos(pi * (step / rows - .5)), height * sin(pi * (step / rows - .5)))
                            for step in range(rows + 1)], mat, sides, rot, stretch=(width, depth))

    def cyl(self, center, radius, height, mat, sides=24, rot=origin, rim=0, top=None):
        upper = radius if top is None else top
        half = height / 2
        lip = min(height * .32, rim, radius * .48, upper * .48)
        profile = [(0, -half), (radius - lip, -half)]
        if lip:
            profile.extend([(radius, -half + lip), (upper, half - lip)])
        profile.extend([(upper - lip, half), (0, half)])
        self.lathe(center, profile, mat, sides, rot, smooth=bool(lip))

    def rod(self, start, end, radius, mat, sides=12, top=None, rim=0):
        delta = Vector(end) - Vector(start)
        self.cyl(Vector(start) + delta / 2, radius, delta.length, mat, sides, direction(delta), rim, top)

    def ring(self, center, radius, thickness, mat, rot=origin, sides=30, detail=7, stretch=(1,1)):
        self.lathe(center, [(radius + thickness * cos(tau * step / detail), thickness * sin(tau * step / detail))
                            for step in range(detail + 1)], mat, sides, rot, stretch=stretch)

    def tube(self, points, radius, mat, sides=9, steps=1, stretch=1):
        coords = smooth_path(points, steps)
        if isinstance(radius, (tuple, list)):
            widths = [max(.0001, row[0]) for row in smooth_path([(value, 0) for value in radius], steps)]
        else:
            widths = [radius] * len(coords)
        previous = None
        frames = []
        for index, point in enumerate(coords):
            tangent = (coords[min(index + 1, len(coords)-1)] - coords[max(index - 1, 0)]).normalized()
            if previous is None:
                previous = tangent.orthogonal().normalized()
            lateral = tangent.cross(previous).normalized()
            previous = lateral.cross(tangent).normalized()
            frames.append((point, previous * widths[index], lateral * widths[index] * stretch))
        def sample(around, along):
            center, first, second = frames[round(along * (len(frames) - 1))]
            return center + first * cos(tau * around) + second * sin(tau * around)
        self.grid(sides, len(coords) - 1, sample, mat)

    def panel(self, perimeter, mat, thick=.01, bevel=0):
        count = len(perimeter)
        coords = [(lateral, depth + sign * thick / 2, level) for sign in (-1, 1)
                  for lateral, depth, level in perimeter]
        faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
        faces.extend((index, index + count, (index + 1) % count + count, (index + 1) % count) for index in range(count))
        self.put(coords, faces, mat, bevel=bevel)


def section(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return Group(name, collection=collection)


def light(name, location, target, power, color, size, height=0, kind='AREA'):
    data = bpy.data.lights.new(name, kind)
    data.energy = power
    data.color = linear(color)[:3]
    if kind == 'AREA':
        data.shape = 'RECTANGLE' if height else 'DISK'
        data.size = size
        if height:
            data.size_y = height
    else:
        data.angle = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - Vector(location)).to_track_quat('-Z', 'Y').to_euler()


def lens_shading():
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    render = tree.nodes.new('CompositorNodeRLayers')
    shading = tree.nodes.new('CompositorNodeImage')
    shading.image = bpy.data.images.load(str(maps / 'lens_shading.png'))
    shading.image.colorspace_settings.name = 'Non-Color'
    scale = tree.nodes.new('CompositorNodeScale')
    scale.space = 'RENDER_SIZE'
    mix = tree.nodes.new('CompositorNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    result = tree.nodes.new('CompositorNodeComposite')
    render.location = (-510, 250)
    shading.location = (-510, -140)
    scale.location = (-240, -140)
    mix.location = (10, 150)
    result.location = (280, 150)
    tree.links.new(shading.outputs['Image'], scale.inputs['Image'])
    tree.links.new(render.outputs['Image'], mix.inputs[1])
    tree.links.new(scale.outputs['Image'], mix.inputs[2])
    tree.links.new(mix.outputs['Image'], result.inputs['Image'])


def setup():
    scene.world = bpy.data.worlds.new('Winter sky')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value = (.56, .65, .82, 1)
    background.inputs['Strength'].default_value = .22
    camera = bpy.data.cameras.new('Orthographic lens')
    camera.type = 'ORTHO'
    camera.ortho_scale = 12
    eye = bpy.data.objects.new('atelier_camera', camera)
    scene.collection.objects.link(eye)
    eye.rotation_euler = view
    basis = rotation(view)
    focus = Vector((5.64, 4.63, 1.32))
    shift = basis.inverted() @ focus
    eye.location = basis @ Vector(((960-326) / 160, (1291-640) / 160, shift.z + 24))
    scene.camera = eye
    camera.dof.use_dof = True
    camera.dof.focus_distance = 24.22
    camera.dof.aperture_fstop = 15
    light('light_through_shoji', (10.89, 4.36, 3.97), (4.3, 5.1, .55), 896, 'f1f6ff', 3.1, 3.8)
    light('courtyard_sun', (12, 1, 5.27), (4, 4.8, 0), 3.512, 'fff6e8', .135, kind='SUN')
    light('sky_fill', (3.97, -.7, 5.8), (5.4, 4.4, .2), 327, 'e5edff', 5.5)
    light('paper_bounce', (.2, 3.6, 2.9), (6, 8.6, 1.8), 93, 'ffefdf', 3.8)
    light('alcove_glow', (4.59, 6.43, 1.79), (5.8, 8.9, 1.25), 42, 'fff0ce', 1.52)
    light('garden_sky', (11.69, 5.18, 3.69), (11.48, 8.3, .33), 325, 'edf4ff', 2.37)
    light('reading_light', (6.36, 3.25, 5.11), (4.72, 4.7, 0), 115, 'fff6e9', 3.56)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = int(args[2])
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .026
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.seed = 934
    scene.render.resolution_x = int(args[1])
    scene.render.resolution_y = int(args[1]) * 2 // 3
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.filepath = '//edo.png' if 'save' in args else str(Path(args[0]) / f'edo-{args[1]}.png')
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -.622
    lens_shading()
    preferences = bpy.context.preferences.addons['cycles'].preferences
    if 'save' not in args and sys.platform == 'darwin' and any(
            device.type == 'METAL' for device in preferences.get_devices_for_type('METAL')):
        preferences.compute_device_type = 'METAL'
        for device in preferences.devices:
            device.use = device.type == 'METAL'
        scene.cycles.device = 'GPU'


def finish():
    vertex_count = sum(batch.build(group, bevel) for group in groups for bevel, batch in group.batches.items())
    print(f'Model: {len(groups)} groups, {vertex_count} vertices', flush=True)
    setup()
    if 'save' in args:
        for image in bpy.data.images:
            if image.source == 'FILE':
                image.pack()
                image.filepath = '//maps/' + Path(image.filepath).name
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
                    area.spaces.active.overlay.show_overlays = False
                    area.spaces.active.shading.color_type = 'TEXTURE'
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent / 'edo.blend'), compress=True)
    bpy.ops.render.render(write_still=True)


"""// /MAGI"""
