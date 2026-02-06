
import bpy

from ..core.shape_key_utils import has_shape_keys
from ..__init__ import VERSION
from ..core.feps_utils import get_feps_armature
from . import draw_utils
from .ui import FEPS_PT_Base


class FEPS_PT_BaseExpressions(FEPS_PT_Base):
    UI_TABS = ('EXPRESSIONS',)

    @classmethod
    def poll(cls, context):
        if not super().poll(context):
            return False
        return bool(get_feps_armature())


class FEPS_PT_Expressions(FEPS_PT_BaseExpressions, bpy.types.Panel):
    '''The expressions Panel'''
    bl_label = 'Expressions'
    bl_options = set()
    bl_idname = 'FEPS_PT_Expressions'
    weblink = ''

    @classmethod
    def poll(cls, context):
        if not super().poll(context):
            return False
        rig = get_feps_armature()
        return rig.name in context.scene.objects

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        rig = get_feps_armature()
        shapes_baked = rig.hide_viewport is True or scene.feps_shapes_generated
        col = layout.column(align=True)


        if not shapes_baked and VERSION == 2:
            box = col.box()
            row = box.row()
            if scene.feps_expression_init_expand_ui:
                icon = 'TRIA_DOWN'
            else:
                icon = 'TRIA_RIGHT'

            row.prop(scene, 'feps_expression_init_expand_ui', text='Create',
                     icon=icon, icon_only=True, emboss=False)
            draw_utils.draw_web_link(row, link='')
            if scene.feps_expression_init_expand_ui:
                col_above_list = box.column(align=True)
                if shapes_baked:
                    col_above_list.enabled = False
                if scene.feps_armature_type == 'ANY':
                    row = col_above_list.row(align=True)
                    row.operator("feps.register_control_bones",
                                 text="Register Control Bones (Pose Mode)", icon='ADD')
                    row.operator("feps.select_control_bones", text="", icon='RESTRICT_SELECT_OFF')
                    row.operator("feps.clear_control_bones", text="", icon='X')
                    row = col_above_list.row(align=True)
                    row.operator("feps.update_control_bones")
                    col_above_list.separator()
                    row = col_above_list.row(align=True)
                    # row.operator('feps.load_empty_expressions', text='Load Empty Expressions', icon='ACTION')
                    row.operator('feps.append_action_to_feps_rig', text='Load Empty Expressions', icon='ACTION')
                else:
                    row = col_above_list.row(align=True)
                    row.operator('feps.append_action_to_feps_rig', text='Load Facial Expressions', icon='ACTION')
                row = col_above_list.row(align=True)
                op = row.operator('feps.append_action_to_feps_rig',
                                  text='Load Custom Expressions', icon='IMPORT')
                op.load_custom_path = True
                row.operator('feps.export_expressions', text='Export Custom Expressions', icon='EXPORT')
                row = col_above_list.row(align=True)
                op = row.operator('feps.add_expression_item', text='Add Custom Expression', icon='ADD')
                op.custom_shape = True

        if not shapes_baked and VERSION == 1:
            row = col.row(align=True)
            # TODO: check for the rig type. Version 1 should probably only work with Rigify rigs...
            op = row.operator('feps.append_action_to_feps_rig',
                              text='Load ARKit Expressions', icon='ACTION')
            op.is_version_one = True
            op.load_method = 'OVERWRITE'
            op.expressions_type = 'ARKIT'

        if shapes_baked:
            row = col.row()
            row.label(text="Return")
            row = col.row()
            row.operator('feps.back_to_rigging', icon='BACK')
            col.separator(factor=2)
            row = col.row()
            row.template_list('FEPS_UL_ExpressionsBaked', '', bpy.context.scene,
                              'feps_expression_list', scene, 'feps_expression_list_index')
            row = col.row(align=True)
            row.label(text='Testing')
            row = col.row(align=True)
            row.operator('feps.test_action', icon='ACTION')
        elif 'overwrite_shape_action' in bpy.data.actions and scene.feps_expression_list:
            col.separator()
            row = col.row()
            row.template_list('FEPS_UL_Expressions', '', bpy.context.scene,
                              'feps_expression_list', scene, 'feps_expression_list_index')
            col_ul = row.column(align=True)


            if VERSION == 2:

                row = col_ul.row(align=True)
                op = row.operator('feps.add_expression_item', text='', icon='ADD')
                op.custom_shape = True

                row = col_ul.row(align=True)
                op = row.operator('feps.remove_expression_item', text='', icon='REMOVE')


            col_ul.separator()
            col_ul.row().menu('FEPS_MT_ExpressionList', text='', icon='DOWNARROW_HLT')
            col_ul.separator()
            # Move the indices
            row = col_ul.row(align=True)
            op = row.operator('feps.move_expression_item', text='', icon='TRIA_UP')
            op.direction = 'UP'
            row = col_ul.row(align=True)
            op = row.operator('feps.move_expression_item', text='', icon='TRIA_DOWN')
            op.direction = 'DOWN'
            row = col.row()
            row.operator('feps.force_zero_frames', icon='FILE_REFRESH')

        elif 'overwrite_shape_action' not in bpy.data.actions and scene.feps_expression_list:
            col.separator()
            row = col.row()
            draw_utils.draw_text_block(context, row, text='The Expression Action has been deleted.')


class FEPS_PT_ExpressionOptions(FEPS_PT_BaseExpressions, bpy.types.Panel):
    bl_label = 'Options'
    bl_idname = 'FEPS_PT_ExpressionOptions'
    bl_options = set()
    feps_predecessor = 'FEPS_PT_Expressions'
    weblink = ""

    @classmethod
    def poll(cls, context):
        if not super().poll(context):
            return False
        scene = context.scene
        rig = scene.feps_armature
        if rig:
            if rig.hide_viewport is True or scene.feps_shapes_generated:
                return False
        else:
            return False
        return 'overwrite_shape_action' in bpy.data.actions and scene.feps_expression_list

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        col = layout.column(align=True)
        row = col.row(align=True)
        row.prop(scene, 'feps_use_auto_mirror_x',
                 text='Auto Mirror X', icon='MOD_MIRROR')
        row = col.row(align=True)
        row.prop(scene.tool_settings, 'use_keyframe_insert_auto', icon='RADIOBUT_ON')
        col.separator()
        row = col.row(align=True)
        row.label(text='Corrective Sculpting')
        row = col.row(align=True)
        row.prop(scene, 'feps_use_corrective_shapes', icon='SCULPTMODE_HLT')
        if scene.feps_use_corrective_shapes:
            row = col.row(align=True)
            row.prop(scene, 'feps_try_mirror_corrective_shapes', expand=True, icon='MOD_MIRROR')
            # row = col.row(align=True)
            row.prop(scene, 'feps_corrective_sk_mirror_affect_only_selected_objects',
                     text='', icon='RESTRICT_SELECT_OFF')
            if scene.feps_try_mirror_corrective_shapes:
                row = col.row(align=True)
                row.prop(scene, 'feps_corrective_sk_mirror_method', expand=True, icon='MOD_MIRROR')
            row = col.row(align=True)
            row.label(text='Edit Mode')
            row = col.row(align=True)
            row.prop(scene, 'feps_corrective_shape_keys_edit_mode', icon='EDITMODE_HLT', expand=True)


class FEPS_UL_Expressions(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname):

        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            scene = context.scene
            row = layout.row(align=True)
            row.prop(item, 'name', text='', emboss=False, icon='KEYFRAME')
            if item.mirror_name:
                op = row.operator('feps.mirror_overwrite', text='', icon='MOD_MIRROR')
                op.expression_to_mirror = item.name
            elif scene.feps_use_auto_mirror_x:
                row.label(text='', icon='MOD_MIRROR')
            op = row.operator('feps.pose_amplify', text='', icon='ARROW_LEFTRIGHT')
            op.expression_index = scene.feps_expression_list.find(item.name)
            op = row.operator('feps.reset_expression', text='', icon='LOOP_BACK')
            op.expression_to_reset = item.name
            if scene.feps_use_corrective_shapes:
                op = row.operator('feps.add_corrective_shape_key_to_expression', text='', icon='SCULPTMODE_HLT')
                op.expression = item.name
                sub = row.row(align=True)
                if item.corr_shape_key:
                    op = sub.operator('feps.remove_corrective_shape_key', text='', icon='X')
                    op.expression = item.name
                else:
                    op = sub.operator('feps.remove_corrective_shape_key', text='',
                                      emboss=False, icon='RADIOBUT_OFF')
                    op.expression = item.name
                    sub.enabled = False


class FEPS_UL_ExpressionsBaked(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname):

        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            row = layout.row(align=True)
            row.prop(item, 'name', text='', emboss=False, icon='KEYFRAME')


class FEPS_MT_ExpressionList(bpy.types.Menu):
    bl_label = 'Expression List Menu'

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        row = layout.row()
        row.operator('feps.load_arkit_refernce', icon='USER')
        if VERSION == 2:
            row = layout.row()
            row.operator('feps.clear_feps_expressions', icon='TRASH')
        row = layout.row(align=True)
        op = row.operator('feps.force_zero_frames', icon='FILE_REFRESH')
        row = layout.row(align=True)
        op = row.operator('feps.cleanup_unused_fcurves', icon='FCURVE')
        row = layout.row(align=True)
        op = row.operator('feps.reevaluate_corrective_shape_keys', icon='SHAPEKEY_DATA')
