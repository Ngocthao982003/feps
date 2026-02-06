import bpy

from .. import __package__ as base_package
from ..core import feps_utils as futils
from . import draw_utils


class FEPS_PT_Base():
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'FACIAL'
    bl_label = 'Base'
    bl_options = {'DEFAULT_CLOSED'}

    feps_predecessor = 'FEPS_PT_MainPanel'
    UI_TABS = ('SETUP',)
    UI_WORKSPACES = ('ALL', 'RIG', 'MOCAP')
    weblink = ''

    @classmethod
    def poll(cls, context):
        workspace = context.scene.feps_workspace
        if workspace.workspace in cls.UI_WORKSPACES:
            pin_panel = bpy.context.scene.feps_pin_panels
            return workspace.active_tab in cls.UI_TABS or pin_panel.get_pin(
                cls.bl_idname)

    def draw_header_preset(self, context):
        row = self.layout.row()
        pin_panel = bpy.context.scene.feps_pin_panels

        if pin_panel.get_pin(self.bl_idname):
            if context.scene.feps_workspace.active_tab not in self.UI_TABS:
                row.label(text=self.UI_TABS[0])
            icon = 'PINNED'
        else:
            icon = 'UNPINNED'
        row.prop(pin_panel, self.bl_idname, text='', emboss=False, icon=icon)
        if self.use_pin:
            row.label(text="", icon='BLANK1')

    def draw(self, context):
        pass


class FEPS_PT_BaseSub():
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'FACIAL'
    bl_label = 'Base Sub'
    bl_options = {'DEFAULT_CLOSED'}
    bl_parent_id = ''
    feps_predecessor = ''
    weblink = ""

    @classmethod
    def poll(cls, context):
        return True

    def draw(self, context):
        layout = self.layout

    def draw_header_preset(self, context):
        row = self.layout.row()


class FEPS_PT_MainPanel(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'FACIAL'
    bl_label = 'Facial'
    bl_idname = 'FEPS_PT_MainPanel'
    # bl_options = {'HIDE_HEADER'}
    bl_order = 0

    def draw(self, context):
        scene = context.scene
        layout = self.layout
        box = layout.box()
        row = box.row()
        feps_workspace = scene.feps_workspace
        if feps_workspace.expand_ui:
            icon = 'TRIA_DOWN'
        else:
            icon = 'TRIA_RIGHT'
        row.prop(feps_workspace, 'expand_ui', text='Choose Workspace',
                 icon=icon, icon_only=True, emboss=False)
        if feps_workspace.expand_ui:
            box.row().prop(feps_workspace, 'workspace', expand=True, icon='CUBE')
        active_tab = feps_workspace.active_tab
        layout.row().prop(feps_workspace, 'active_tab', expand=True)
        layout.separator()
        rig = context.scene.feps_armature
        if active_tab != 'SETUP':
            if not scene.feps_face_objects and not scene.feps_control_armature:
                col = layout.column()
                row = col.row()
                row.alert = True
                op = row.operator('feps.go_to_tab', text='Complete Setup First...')
                op.tab = 'SETUP'
                return
        if active_tab in ('CONTROL', 'MOCAP'):
            if not scene.feps_arkit_retarget_shapes and not scene.feps_arkit_retarget_shapes and not scene.feps_control_armature:
                col = layout.column()
                row = col.row()
                row.alert = True
                op = row.operator('feps.go_to_tab', text='No Targets Shapes found...')
                op.tab = 'SHAPES'
                return
            if active_tab == 'CONTROL':
                if scene.feps_face_objects:
                    col = layout.column()
                    if scene.feps_pin_panels.FEPS_PT_Landmarks:
                        icon = 'PINNED'
                    else:
                        icon = 'UNPINNED'
                    row = col.row()
                    row.prop(scene, "feps_show_landmarks_ctrl_rig", text="Show Landmark Panel", icon=icon)

        elif active_tab in ('EXPRESSIONS', 'BAKE', 'CREATE'):
            if rig is None:
                if scene.feps_armature_missing:
                    col = layout.column()
                    row = col.row()
                    row.alert = True
                    row.label(text="Warning: The Facial Rig has been deleted.")
                if active_tab != 'CREATE':
                    col = layout.column()
                    row = col.row()
                    row.alert = True
                    op = row.operator('feps.go_to_tab', text='Generate Rig First...')
                    op.tab = 'CREATE'
            elif active_tab == 'BAKE':
                if 'overwrite_shape_action' not in bpy.data.actions or not scene.feps_expression_list:
                    col = layout.column()
                    row = col.row()
                    row.alert = True
                    op = row.operator('feps.go_to_tab', text='Generate Expressions First...')
                    op.tab = 'EXPRESSIONS'

        if futils.get_any_view_locked():
            row = layout.row()
            row.operator("feps.unlock_3d_view", icon='LOCKED', depress=True)
