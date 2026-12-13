"""// MAGI"""

from collections import defaultdict
from pathlib import Path
import sys

import bpy
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
PARTS = {
    'castle_study', 'tokonoma', 'tatami_mats', 'bookshelf', 'shoji', 'return_screen',
    'castle_exterior', 'stone_rampart', 'castle_town_roofs', 'scroll_take', 'katana',
    'bonsai', 'blue_butterfly', 'kimono', 'shelf_books', 'shelf_scrolls', 'karakuri',
    'samurai_armor', 'kabuto', 'writing_desk', 'microscope', 'globe', 'tea_ceremony',
    'documents', 'scrolls', 'reading_stand', 'floor_books', 'dna_coil_device',
    'experiment_tray', 'apothecary_cabinet', 'coin_casket', 'inro', 'cushions',
}


def create_material():
    material = bpy.data.materials.new('Afternoon light')
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    image = tree.nodes.new('ShaderNodeTexImage')
    image.image = bpy.data.images.load(str(ROOT / 'blender/edo-1800.png'))
    image.extension = 'EXTEND'
    output = tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(image.outputs['Color'], output.inputs['Surface'])
    return material


def collect_parts(scene):
    parts = defaultdict(list)
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.visible_camera or obj.hide_render:
            continue
        parent = obj.parent
        if parent.name == 'incense_smoke':
            continue
        while parent.name not in PARTS:
            parent = parent.parent
        parts[parent].append(obj)
    missing = PARTS - {parent.name for parent in parts}
    if missing:
        raise ValueError(f'Missing Blender groups: {missing}')
    return parts


def build_part(parent, sources, material, camera, frame):
    vertices, triangles = [], []
    offset = 0
    for source in sources:
        mesh = source.data
        coords = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get('co', coords.ravel())
        transform = np.array(parent.matrix_world.inverted() @ source.matrix_world)
        vertices.append(coords @ transform[:3, :3].T + transform[:3, 3])
        indices = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices', indices.ravel())
        triangles.append(indices + offset)
        offset += len(coords)

    positions = np.concatenate(vertices)
    faces = np.concatenate(triangles)
    projection = np.array(camera.matrix_world.inverted() @ parent.matrix_world)
    uv = (positions @ projection[:2, :3].T + projection[:2, 3]) / frame + .5

    combined = bpy.data.meshes.new(parent.name + '_surface')
    combined.from_pydata(positions.tolist(), [], faces.tolist())
    combined.materials.append(material)
    layer = combined.uv_layers.new(name='camera_projection')
    layer.data.foreach_set('uv', uv[faces].astype(np.float32).ravel())
    combined.update()
    obj = bpy.data.objects.new(combined.name, combined)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.select_set(True)
    parent.select_set(True)


def export(destination):
    scene = bpy.context.scene
    camera = scene.camera
    if camera.data.type != 'ORTHO':
        raise ValueError('The web projection requires an orthographic camera')
    frame = np.ptp(np.array(camera.data.view_frame(scene=scene)), axis=0)[:2]
    bpy.ops.object.select_all(action='DESELECT')
    camera.select_set(True)
    material = create_material()
    for parent, sources in collect_parts(scene).items():
        build_part(parent, sources, material, camera, frame)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=str(destination), export_format='GLB', use_selection=True,
        export_cameras=True, export_animations=False, export_normals=False,
        export_image_format='WEBP', export_image_quality=94,
    )


if __name__ == '__main__':
    export(Path(sys.argv[sys.argv.index('--') + 1]).resolve())

"""// /MAGI"""
