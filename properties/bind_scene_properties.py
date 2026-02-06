from bpy.props import (BoolProperty)
from bpy.types import Scene


def register():

    Scene.feps_weights_restorable = BoolProperty(
        default=False,
    )
    Scene.feps_expressions_restorable = BoolProperty(
        default=False,
    )
    Scene.feps_corrective_sk_restorable = BoolProperty(
        default=False,
    )


def unregister():
    del Scene.feps_weights_restorable
    del Scene.feps_expressions_restorable
    del Scene.feps_corrective_sk_restorable
