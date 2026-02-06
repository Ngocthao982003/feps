import bpy
from bpy.props import BoolProperty, EnumProperty, PointerProperty, StringProperty, IntProperty, FloatProperty, CollectionProperty
from bpy.types import PropertyGroup, Scene, Object, Action

from ..mocap.mocap_utils import SmoothBaseProperties

from ..core.retarget_list_base import FaceRegionsBase


class Mocap_Engine_Properties(SmoothBaseProperties, PropertyGroup):
    '''Mocap Engine Properties'''
    filename: StringProperty(
        name='Filename',
        default='',
    )
    audio_filename: StringProperty(
        name='Audio File',
        default='',
    )
    address: StringProperty(
        name='Address',
        default='0.0.0.0',
        description='Enter the IP address of where the app is currently running.'
    )
    port: IntProperty(
        name='Port',
        default=9001,
        description='Default Port = 9001',
    )
    rotation_units: EnumProperty(
        name='Rotation Units',
        items=(
            ('DEG', 'Degrees', 'Degrees'),
            ('RAD', 'Radians', 'Radians'),
        ),
        default='DEG',
    )
    show_record_options: BoolProperty(
        name='Options',
        default=False,
    )
    rotation_units_variable: BoolProperty(
        name='Variable Rotation Units',
        default=False,
    )
    mirror_x: BoolProperty(
        name='Mirror X',
        default=False,
    )
    use_regions_filter: BoolProperty(
        name='Use Face Regions Filter'
    )
    region_filter: PointerProperty(
        name='Face Regions',
        type=FaceRegionsBase,
    )
    animate_shapes: BoolProperty(
        name='Animate Shapes',
        description='Whether to animate ARKit target shape keys.',
        default=True,
    )
    animate_head_rotation: BoolProperty(
        name="Head Rotation",
        description="Whether to animate the head rotation or not.",
        default=True,
    )
    animate_head_location: BoolProperty(
        name="Head Location",
        description="Whether to animate the head location or not.",
        default=False,
    )
    head_location_multiplier: FloatProperty(
        name="Location Multiplier",
        default=1.0,
        description="strengthen or weaken the head location effect."
    )
    use_head_location_offset: BoolProperty(
        name="Use Head Offset",
        description="Use the current position as location offset. (Only for mesh objects)",
        default=True
    )
    animate_eye_rotation_shapes: BoolProperty(
        name="Shapes",
        description="(Default) Use shape keys to animate eye rotation. Note: Shape Keys store linear translation of vertices and can\'t represent real rotation. Animating rotation with shape keys results in shearing artefacts.",
        default=True
    )
    animate_eye_rotation_bones: BoolProperty(
        name="Bones",
        description="When this option is enabled the rotation of the eyes (eye bones) is animated/recorded. A mix with shapes might be required if your eyelids are not driven by the bone rotation.",
        default=True
    )
    can_animate_head_location: BoolProperty(
        default=True
    )
    can_animate_head_rotation: BoolProperty(
        default=True
    )
    can_animate_eye_rotation: BoolProperty(
        default=True
    )


def shapes_action_poll(self, action):
    '''Check if the action is suitable for shape key animation.'''
    if bpy.app.version >= (4, 4, 0):
        if action.name in ("feps_shape_action", "overwrite_shape_action"):
            return False
        return True
    return any(['key_block' in fc.data_path for fc in action.fcurves]) or len(action.fcurves) == 0


def rig_action_poll(self, action):
    '''Check if the action is suitable for bone animation'''
    if action.name in ("feps_shape_action", "overwrite_shape_action"):
        return False
    if bpy.app.version >= (4, 4, 0):
        return True
    return any(['pose.bones' in fc.data_path for fc in action.fcurves]) or len(action.fcurves) == 0


def update_head_target_object(self, context):
    '''Create animation data. Check if the sub target is valid for assigned armature.'''
    head_obj = self.feps_head_target_object
    if not head_obj:
        return
    if not head_obj.animation_data:
        head_obj.animation_data_create()
    head_bone_name = self.feps_head_sub_target
    if head_bone_name:
        if head_obj.type == 'ARMATURE':
            self.feps_head_sub_target = head_bone_name if head_obj.pose.bones.get(head_bone_name) else ""


def update_mocap_action(self, context):
    action = self.feps_mocap_action
    if action is None:
        bpy.ops.feps.populate_action(remove_action=True, set_mocap_action=False)
    else:
        bpy.ops.feps.populate_action(action_name=action.name, set_mocap_action=False)


def register():
    ############## Mocap General ##################

    Scene.feps_mocap_action = PointerProperty(
        type=bpy.types.Action,
        name='Shapes Action',
        poll=shapes_action_poll,
        update=update_mocap_action,
    )
    if bpy.app.version >= (4, 4, 0):
        Scene.feps_mocap_slot_handle = IntProperty(
            name='Action Slot',
            default=0,
        )
    Scene.feps_bake_crig_to_sk_action = PointerProperty(
        type=bpy.types.Action,
        name='Ctrl Rig Action',
        poll=rig_action_poll,
    )
    Scene.feps_head_target_object = PointerProperty(
        type=Object,
        name="Head Object",
        description="The Head Target Object. MESH or ARMATURE",
        update=update_head_target_object
    )
    Scene.feps_head_sub_target = StringProperty(
        name="Head Bone",
        description="The Target Bone for OSC animation."
    )
    Scene.feps_use_head_location_offset = BoolProperty(
        name="Use Head Offset",
        description="Use the current position as location offset. (Only for mesh objects)",
        default=True
    )
    Scene.feps_head_action = PointerProperty(
        name="Head Action",
        type=Action,
        description="The active action on the head object. ARMATURE or BONE",
    )
    Scene.feps_eye_action = PointerProperty(
        name="Head Action",
        type=Action,
        description="The active action on the head object. ARMATURE or BONE",
    )
    Scene.feps_eye_target_rig = PointerProperty(
        type=Object,
        name="Eye Rig",
        description="The Eye Rig Object. ARMATURE",
    )
    Scene.feps_eye_L_sub_target = StringProperty(
        name="Eye L Bone",
        description="The Target Bone for animation."
    )
    Scene.feps_eye_R_sub_target = StringProperty(
        name="Eye R Bone",
        description="The Target Bone for animation."
    )
    ############## Live Mocap ##################

    Scene.feps_live_mocap_settings = CollectionProperty(
        type=Mocap_Engine_Properties,
        name='Mocap Properties',
    )
    ############## Face Cap App ##################
    if bpy.app.version >= (4, 4, 0):
        bpy.types.SoundStrip.feps_audio = BoolProperty(
            name='Facial Audio',
            description='Whether this is a Facial audio sequence',
            default=False
        )
    else:
        bpy.types.SoundSequence.feps_audio = BoolProperty(
            name='Facial Audio',
            description='Whether this is a Facial audio sequence',
            default=False
        )

    ############## OSC #####################

    Scene.feps_live_source = EnumProperty(
        name="Live Source",
        items=(
            ('EPIC', 'Live Link Face', 'Epic Live Link Face '),
            ('FACECAP', 'Face Cap', 'Face Cap App '),
            ('IFACIALMOCAP', 'iFacialMocap', 'iFacialMocap '),
        ),
        default='FACECAP'
    )
    Scene.feps_osc_receiver_enabled = BoolProperty(
        name="Receiver Enabled",
        default=False,
        description="OSC Connection open/closed."
    )
    Scene.feps_auto_disconnect_ctrl_rig = BoolProperty(
        name="Auto Disconnect Drivers",
        description="Disconnect the control rig drivers while recording.",
        default=True,
    )


def unregister():
    del Scene.feps_mocap_action
    if bpy.app.version >= (4, 4, 0):
        del bpy.types.SoundStrip.feps_audio
        del Scene.feps_mocap_slot_handle
    else:
        del bpy.types.SoundSequence.feps_audio
    del Scene.feps_osc_receiver_enabled
    del Scene.feps_head_target_object
    del Scene.feps_head_sub_target
    del Scene.feps_auto_disconnect_ctrl_rig
