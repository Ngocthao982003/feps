import webbrowser

import bpy

from ..core.modifier_utils import get_modifiers_of_type

from ..core import feps_utils as futils
from ..core import vgroup_utils as vg_utils


class FEPS_OT_AddFacialPart(bpy.types.Operator):
    bl_idname = 'feps.add_facial_part'
    bl_label = 'Register Selected Object'
    bl_options = {'UNDO', 'INTERNAL'}

    facial_part: bpy.props.StringProperty(
        name='Part',
        options={'HIDDEN', 'SKIP_SAVE'},
    )

    @classmethod
    def poll(cls, context):
        if any([obj.type == 'MESH' for obj in context.selected_objects]):
            if len(context.selected_objects) > 1:
                return True
            obj = context.object
            if obj is not None:
                return (obj.name not in context.scene.feps_face_objects)

    def execute(self, context):
        scene = context.scene
        feps_objects = scene.feps_face_objects

        # hidden object is not in selected objects, append context
        objects_add = list(filter(lambda x: x.type == 'MESH', context.selected_objects))

        if not objects_add:
            objects_add.append(context.object)

        for obj in objects_add:
            # check if that item exists
            obj_exists = any([obj.name == item.name for item in feps_objects])
            if not obj_exists:
                item = feps_objects.add()
                item.name = obj.name
                item.obj_pointer = obj
                # check for warnings
            scene.feps_face_index = feps_objects.find(obj.name)

        body_rig_counter = {}
        if scene.feps_body_armature is None:
            for obj in futils.get_feps_objects_list():
                mods = get_modifiers_of_type(obj, 'ARMATURE')
                for mod in mods:
                    if mod.object is None:
                        continue
                    if mod.object not in body_rig_counter:
                        body_rig_counter[mod.object] = 1
                    else:
                        body_rig_counter[mod.object] += 1
                # set active index to new item
            if body_rig_counter:
                scene.feps_body_armature = max(body_rig_counter, key=body_rig_counter.get)
        # Register vertex groups

        # Find target shapes
        bpy.ops.feps.init_retargeting('EXEC_DEFAULT', quick_search=True)
        return {'FINISHED'}


class FEPS_OT_SelectFacialPart(bpy.types.Operator):
    '''Select the corresponding object from the active list item. Select multiple if Shift is pressed'''
    bl_idname = 'feps.select_facial_part'
    bl_label = 'Register Selected Object'
    bl_options = {'UNDO', 'INTERNAL'}

    object_name: bpy.props.StringProperty(
        name='Object Name',
        options={'HIDDEN', 'SKIP_SAVE'},
    )
    clear_current_selection: bpy.props.BoolProperty(
        name='Clear current selection',
        default=True,
        options={'SKIP_SAVE'},
    )

    @classmethod
    def poll(cls, context):
        return True

    def invoke(self, context, event):
        if event.shift or event.ctrl:
            self.clear_current_selection = False
        return self.execute(context)

    def execute(self, context):
        if self.clear_current_selection:
            futils.clear_object_selection()
        if self.object_name in context.scene.objects:
            # obj = futils.get_object(self.object_name)
            futils.set_active_object(self.object_name)

        return {'FINISHED'}


class FEPS_OT_RemoveFacialPart(bpy.types.Operator):
    '''Remove the selected Character Geometry from Registration.'''
    bl_idname = 'feps.remove_facial_part'
    bl_label = 'Remove Facial Parts'
    bl_options = {'UNDO', 'INTERNAL'}

    prompt: bpy.props.BoolProperty()
    clear_vertex_groups: bpy.props.BoolProperty(
        name='Clear Registered Parts',
        description='Clear the assigned vertex groups or keep them on the object',
        default=False,
        options={'SKIP_SAVE'},
    )
    remove_item: bpy.props.StringProperty(
        default='',
        options={'HIDDEN', 'SKIP_SAVE'}
    )

    @classmethod
    def poll(cls, context):
        obj = context.object
        if obj is not None:
            return True

    def invoke(self, context, event):
        scene = context.scene
        if self.prompt:
            wm = context.window_manager
            return wm.invoke_props_dialog(self)
        else:
            return self.execute(context)

    def execute(self, context):

        scene = context.scene
        feps_objects = scene.feps_face_objects
        face_index = scene.feps_face_index

        def _remove_feps_item(item):

            if self.clear_vertex_groups:
                obj = futils.get_object(item.name)
                try:
                    remove_groups = vg_utils.remove_feps_vertex_grps(obj)
                    self.report({'INFO'}, 'Cleared Facial Vertex Groups {} on {}.'.format(remove_groups, obj.name))
                except AttributeError:
                    self.report({'INFO'}, 'No Vertex Groups found on Object.')

            item_index = feps_objects.find(item.name)
            feps_objects.remove(item_index)

        # remove from face objects
        if len(feps_objects) > 0:
            if self.remove_item:
                item = feps_objects[self.remove_item]
            else:
                item = feps_objects[scene.feps_face_index]

            _remove_feps_item(item)

        obj_count = len(feps_objects)

        if face_index >= obj_count:
            scene.feps_face_index = obj_count - 1

        scene.feps_workspace.active_tab = 'SETUP'

        return {'FINISHED'}


class FEPS_OT_ClearFepsObjects(bpy.types.Operator):
    '''Remove the selected Character Geometry from Registration.'''
    bl_idname = 'feps.clear_feps_objects'
    bl_label = 'Clear Facial Parts'
    bl_options = {'UNDO', 'INTERNAL'}

    clear_vertex_groups: bpy.props.BoolProperty(
        name='Clear Vertex Groups',
        description='Clear the assigned vertex groups or keep them on the object',
        default=False,
        options={'SKIP_SAVE'},
    )

    @classmethod
    def poll(cls, context):
        return context.scene.feps_face_objects

    def execute(self, context):

        scene = context.scene
        face_objects_list = scene.feps_face_objects

        if self.clear_vertex_groups:
            for obj in futils.get_feps_objects_list():
                try:
                    remove_groups = vg_utils.remove_feps_vertex_grps(obj)
                    self.report({'INFO'}, 'Cleared Facial Vertex Groups {} on {}.'.format(remove_groups, obj.name))
                except AttributeError:

                    self.report({'INFO'}, 'No Vertex Groups found on Object.')
                    pass

        scene.feps_face_index = 0
        face_objects_list.clear()
        scene.feps_workspace.active_tab = 'SETUP'
        scene.feps_body_armature = None

        return {'FINISHED'}


class FEPS_OT_MoveFaceObject(bpy.types.Operator):
    '''Move the Face Object to new index'''
    bl_idname = 'feps.move_face_object'
    bl_label = 'Move'
    bl_options = {'UNDO', 'INTERNAL'}

    # the name of the facial part
    direction: bpy.props.EnumProperty(
        items=(
            ('UP', 'Up', ''),
            ('DOWN', 'Down', ''),
        ),
        options={'SKIP_SAVE'},
    )

    @classmethod
    def poll(cls, context):
        return context.scene.feps_face_objects

    def move_index(self, context, flist, index):
        list_length = len(flist) - 1
        new_index = index + (-1 if self.direction == 'UP' else 1)
        context.scene.feps_face_index = max(0, min(new_index, list_length))

    def execute(self, context):
        scene = context.scene
        index = scene.feps_face_index
        feps_objects = scene.feps_face_objects

        new_index = index + (-1 if self.direction == 'UP' else 1)
        feps_objects.move(new_index, index)
        self.move_index(context, feps_objects, index)

        return {'FINISHED'}


class FEPS_OT_GoToTab(bpy.types.Operator):
    '''You have to generate the rig first...'''
    bl_idname = 'feps.go_to_tab'
    bl_label = 'Generate Rig first!'
    bl_options = {'INTERNAL'}

    tab: bpy.props.StringProperty(
        name='Tab',
        default='CREATE'
    )

    def execute(self, context):
        context.scene.feps_workspace.active_tab = self.tab
        return {'FINISHED'}


class FEPS_OT_OpenWeb(bpy.types.Operator):
    '''Opens a Weblink in the Browser. Can be disabled in the Add-on Preferences'''
    bl_idname = 'feps.open_web'
    bl_label = 'Web Link'

    link: bpy.props.StringProperty(
        name='Link to webpage',
        default='https://feps-doc.readthedocs.io/en/latest'
    )

    def execute(self, context):

        webbrowser.open(self.link)
        return {'FINISHED'}
