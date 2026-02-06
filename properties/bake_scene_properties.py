

from bpy.props import BoolProperty
from bpy.types import Scene


def register():

    Scene.feps_shapes_generated = BoolProperty(
        name='Generated Shape Keys',
        default=False,
    )


def unregister():
    del Scene.feps_shapes_generated
