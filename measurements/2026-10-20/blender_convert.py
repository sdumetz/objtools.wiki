import bpy
import sys

source, destination = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=source, forward_axis="NEGATIVE_Z", up_axis="Y")
bpy.ops.export_scene.gltf(filepath=destination, export_format="GLTF_SEPARATE",
                          export_image_format="AUTO", export_yup=True)
