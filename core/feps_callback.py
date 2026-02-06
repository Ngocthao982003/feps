import bpy
import bmesh

from .. import __package__ as base_package
from ..landmarks.landmarks_utils import unlock_3d_view


class FEPS_OT_SubscribeSettings(bpy.types.Operator):
    bl_idname = "feps.subscribe_settings"
    bl_label = "Subscribe"

    def execute(self, context):
        context.scene.feps_subscribed = False
        msgbus(self, context)
        return {'FINISHED'}


def msgbus(self, context):
    if context.scene.feps_subscribed is True:
        return

    subscribe_to_active_object = bpy.types.LayerObjects, "active"
    bpy.msgbus.subscribe_rna(
        key=subscribe_to_active_object,
        owner=self,
        args=(context,),
        notify=feps_active_object_callback,
    )
    subscribe_to_mode = bpy.types.Object, "mode"
    bpy.msgbus.subscribe_rna(
        key=subscribe_to_mode,
        owner=self,
        args=(context,),
        notify=feps_switch_modes_callback,
    )
    context.scene.feps_subscribed = True


def feps_switch_modes_callback(context):
    obj = context.object
    if obj is None:
        return
    if obj.name == "facial_landmarks":
        if obj.mode == 'EDIT':
            if obj["state"] == 3 and context.preferences.addons[base_package].preferences.auto_lock_3d_view:
                bpy.ops.feps.lock_3d_view_front('INVOKE_DEFAULT', set_edit_mode=False,
                                                  find_area_by_mouse_position=True)
        else:
            unlock_3d_view()


def feps_active_object_callback(context):
    scene = context.scene
    active_object = bpy.context.active_object
    if active_object is None:
        return
    if active_object.name == "facial_landmarks":
        if bpy.context.preferences.addons[base_package].preferences.use_vertex_size_scaling:
            bpy.context.preferences.themes[0].view_3d.vertex_size = bpy.context.preferences.addons[base_package].preferences.landmarks_vertex_size
    else:
        if bpy.context.preferences.addons[base_package].preferences.use_vertex_size_scaling:
            bpy.context.preferences.themes[0].view_3d.vertex_size = bpy.context.preferences.addons[base_package].preferences.default_vertex_size
    # set the active control rig
    if active_object.get("ctrl_rig_version"):
        scene.feps_control_armature = active_object
    # Set the active feps_objects index
    if scene.feps_workspace.active_tab in ('SETUP', 'BAKE'):
        if active_object.name in scene.feps_face_objects:
            index = scene.feps_face_objects.find(active_object.name)
            if index not in (-1, scene.feps_face_index):
                scene.feps_face_index = index
