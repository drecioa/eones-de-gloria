# Lleva a la web un objeto ya horneado que no trae animaciones: lo mueve el juego.
from taller import OBRA
import bpy
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend')
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animations=False, export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_vertex_color='NONE')
