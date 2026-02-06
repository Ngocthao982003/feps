

import bpy
from bpy.props import (BoolProperty, CollectionProperty, IntProperty,
                       StringProperty, EnumProperty, FloatProperty)
from bpy.types import PropertyGroup, Scene

from ..shape_keys.corrective_shape_keys_utils import mute_corrective_shape_keys, reevaluate_corrective_shape_keys

from ..core import feps_utils as futils
from ..core import shape_key_utils


PROCEDURAL_EXPRESSION_ITEMS = (
    ('NONE', 'None', 'Not a procedural expression'),
    ('EYEBLINKS', 'EyeBlinks', 'Eye blink expressions (can affect L R or N)'),
    ('MOUTHCLOSE', 'MouthClose', 'Jaw open, mouth closed')
)


class FepsExpressions(PropertyGroup):
    '''Properties stored in each expression item'''
    name: StringProperty(
        options=set(),
    )
    side: StringProperty(
        options=set(),
    )
    frame: IntProperty(
        options=set(),
    )
    index: IntProperty(
        options=set(),
    )
    mirror_name: StringProperty(
        options=set(),
    )
    corr_shape_key: BoolProperty(
        name='Shape Key',
        description='Corrective Shape Key active on this expression',
        default=False
    )
    procedural: EnumProperty(
        name='Procedural Expression',
        items=PROCEDURAL_EXPRESSION_ITEMS,
    )



def update_expression_list_index(self, context):
    scene = self
    if scene.feps_expression_list:
        new_expression = scene.feps_expression_list[scene.feps_expression_list_index]
        rig = futils.get_feps_armature()
        if rig:
            actions_disabled = rig.hide_viewport is True or scene.feps_shapes_generated
        else:
            actions_disabled = scene.feps_shapes_generated
        if actions_disabled:
            if new_expression:
                bpy.ops.feps.set_active_shape_key_index(
                    'EXEC_DEFAULT',
                    shape_name=new_expression.name,
                    get_active_target_shapes=False,
                )
        else:
            bpy.ops.feps.reset_expression_values()
            use_mirror = new_expression.mirror_name == ''
            scene.frame_current = new_expression.frame
            if rig and scene.feps_use_auto_mirror_x:
                rig.pose.use_mirror_x = use_mirror
            if context.scene.feps_try_mirror_corrective_shapes:
                for obj in futils.get_feps_objects_list():
                    obj.data.use_mirror_x = use_mirror
            # Get corrective shape on new index
            if scene.feps_use_corrective_shapes and new_expression.corr_shape_key:
                corr_sk_name = 'feps_cc_' + new_expression.name
                for obj in futils.get_feps_objects_list():
                    if shape_key_utils.has_shape_keys(obj):
                        shape_keys = obj.data.shape_keys.key_blocks
                        if corr_sk_name in shape_keys:
                            obj.active_shape_key_index = shape_keys.find(corr_sk_name)
            if rig.data.pose_position == 'REST':
                rig.data.pose_position = 'POSE'


def update_corrective_shape_key_values(self, context):
    '''Update function for '''
    if self.feps_use_corrective_shapes:
        reevaluate_corrective_shape_keys()
    else:
        mute_corrective_shape_keys()


def update_auto_mirror_x(self, context):
    rig = futils.get_feps_armature()
    expression = self.feps_expression_list[self.feps_expression_list_index]
    use_mirror = expression.mirror_name == ''
    if rig is not None:
        rig.pose.use_mirror_x = use_mirror
    if expression.corr_shape_key and context.scene.feps_try_mirror_corrective_shapes:
        for obj in futils.get_feps_objects_list():
            obj.data.use_mirror_x = use_mirror



def register():

    Scene.feps_expression_list_index = IntProperty(
        default=0,
        update=update_expression_list_index,
        options=set(),
    )

    Scene.feps_expression_list = CollectionProperty(
        name='animation property collection',
        description='holds all expressions',
        type=FepsExpressions,
        options=set(),
    )

    Scene.feps_use_corrective_shapes = BoolProperty(
        name='Use Corrective Shape Keys',
        description='Add Corrective Shape Keys to all generated Expressions. Shows options to add corrective shape for active object. (Prefix: "feps_cc_")',
        default=True, update=update_corrective_shape_key_values,)

    Scene.feps_try_mirror_corrective_shapes = BoolProperty(
        name='Mirror Corrective Shapes',
        description='Try to mirror the Corrective Shape Key for mirrored Expressions. all registered objects. (Prefix: "feps_cc_")',
        default=True, update=update_corrective_shape_key_values,)

    Scene.feps_corrective_sk_mirror_method = EnumProperty(
        name='Mirror Method',
        items=(
            ('NORMAL', 'Normal', 'Default Blender Shape Key Mirror'),
            ('TOPOLOGY', 'Topology', 'Topology Blender Shape Key Mirror'),
            ('FORCE', 'Force', 'Force Mirror with a kdtree Find Method'),
        ),
        default='NORMAL',
    )

    Scene.feps_corrective_sk_mirror_affect_only_selected_objects = BoolProperty(
        name='Mirror Selected Objects Only',
        default=False,
        description='Mirrors only corrective shape keys on selected objects.',
    )
    Scene.feps_corrective_shape_keys_edit_mode = EnumProperty(
        name='Default Editing Mode',
        items=(
            ('SCULPT', 'Sculpt', 'Edit corrective Shape Keys in Sculpt mode. Feel free to switch manually'),
            ('EDIT', 'Edit', 'Edit corrective Shape Keys in Edit mode. Feel free to switch manually'),
        ),
        default='SCULPT',
    )

    Scene.feps_use_auto_mirror_x = BoolProperty(
        name='Auto Mirror X',
        default=True,
        description='Automatically enable mirrorX pose option on expression change',
        update=update_auto_mirror_x,
    )


def unregister():
    del Scene.feps_expression_list_index
    del Scene.feps_expression_list
    del Scene.feps_use_corrective_shapes
    del Scene.feps_try_mirror_corrective_shapes
    del Scene.feps_use_auto_mirror_x
