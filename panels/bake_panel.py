import bpy
from bpy.props import BoolProperty
from bpy.types import Panel, UI_UL_list
from mathutils import Vector

from .ui import FEPS_PT_Base
from .. import __package__ as base_package
from ..core.retarget_list_utils import get_index_of_parent_collection_item
from ..core.feps_utils import get_feps_armature
from ..panels.draw_utils import draw_text_block


class FEPS_PT_BaseBake(FEPS_PT_Base):
    UI_TABS = ('BAKE',)


def draw_bake_modifier_list(layout, context):
    '''Draw the bake object and modifier lists'''
    scene = context.scene
    col = layout.column(align=True)
    row = col.row()
    if scene.feps_face_objects:
        row = col.row()
        active_item = scene.feps_face_objects[scene.feps_face_index]
        obj = active_item.get_object()
        found_mods = obj.modifiers
        # split = layout.split(factor=0.5)
        row.label(text="Objects")
        row.label(text="Bake Modifiers")
        row = col.row(align=True)
        split = row.split()
        split.template_list('FACE_OBJECTS_MODIFIERS_UL_list', '', scene,
                            'feps_face_objects', scene, 'feps_face_index')

        split.template_list('BAKE_MODIFIERS_UL_list', '', active_item,
                            'modifiers', active_item, 'active_mod_index')
        if found_mods:
            col_ul = row.column(align=True)
            col_ul.operator('feps.move_bake_modifier', text='', icon='TRIA_UP').direction = 'UP'
            col_ul.operator('feps.move_bake_modifier', text='', icon='TRIA_DOWN').direction = 'DOWN'


class FEPS_PT_BakeExpressions(FEPS_PT_BaseBake, Panel):
    bl_label = 'Bake Shape Keys'
    bl_options = set()
    bl_idname = 'FEPS_PT_BakeExpressions'
    weblink = ''

    @classmethod
    def poll(cls, context):
        return super().poll(context)

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.use_property_split = True
        col.use_property_decorate = False
        if context.scene.feps_shapes_generated:
            row = col.row()
            row.label(text="Return")
            row = col.row(align=True)
            row.operator('feps.back_to_rigging', icon='BACK')
        else:
            draw_bake_modifier_list(col, context)
            col.separator(factor=1.0)
            row = col.row(align=True)
            row.operator('feps.generate_shapekeys', icon='USER')
        col.separator(factor=2)


class FEPS_PT_ShapeKeyUtils(FEPS_PT_BaseBake, Panel):
    bl_label = 'Shape Key Utils'
    bl_idname = 'FEPS_PT_ShapeKeyUtils'
    feps_predecessor = 'FEPS_PT_RigUtils'
    weblink = ''

    @classmethod
    def poll(cls, context):
        return super().poll(context)

    def draw(self, context):

        layout = self.layout
        scene = context.scene
        col = layout.column()
        row = col.row(align=True)
        row.prop(context.preferences.addons[base_package].preferences, 'dynamic_shape_key_ranges', icon='SHAPEKEY_DATA')

        if not context.preferences.addons[base_package].preferences.dynamic_shape_key_ranges:
            row = col.row(align=True)
            row.label(text='Set Shape Key Slider Range')

            row = col.row()
            sub = row.column(align=True)
            # sk_options = scene.feps_shape_key_options
            sub.prop(scene, 'feps_shape_key_slider_min', text='Range Min')
            sub.prop(scene, 'feps_shape_key_slider_max', text='Max')

            row = col.row(align=True)
            row.operator('feps.set_shape_key_range')


class FEPS_PT_RigUtils(FEPS_PT_BaseBake, Panel):
    bl_label = 'Rig Utils'
    bl_idname = 'FEPS_PT_RigUtils'
    feps_predecessor = 'FEPS_PT_BakeExpressions'
    weblink = ''

    @classmethod
    def poll(cls, context):
        if super().poll(context):  # and context.scene.feps_armature
            return not context.scene.feps_use_existing_armature

    def draw(self, context):
        layout = self.layout
        col = layout.column()
        scene = context.scene
        row = col.row()
        row.prop(scene, 'feps_armature')
        rig = get_feps_armature(force_original=True)
        if rig:
            row = col.row(align=True)
            row.operator('feps.unhide_rig', icon='HIDE_ON')
            row = col.row(align=True)
            row.operator('feps.reconnect_rig', icon='LINKED')
            body_rig = scene.feps_body_armature
            if rig is not body_rig:
                col = col.box()
                row = col.row(align=False)
                row.label(text='Join to Body Armature')
                row = col.row(align=True)
                row.prop(scene, 'feps_body_armature', text="Body Rig")
                if body_rig:
                    if body_rig.scale != Vector((1,) * 3):
                        draw_text_block(
                            context,
                            layout=col,
                            text=f"Apply the scale on {body_rig.name} before joining!",
                            heading='WARNING'
                        )
                    row = col.row(align=True)
                    row.prop_search(scene, 'feps_body_armature_head_bone',
                                    body_rig.data, 'bones', text='Bone')
                row = col.row(align=True)
                row.operator('feps.join_with_body_armature')


class FEPS_PT_Other(FEPS_PT_BaseBake, Panel):
    bl_label = 'Other Utils'
    bl_idname = 'FEPS_PT_Other'
    feps_predecessor = 'FEPS_PT_ShapeKeyUtils'
    weblink = ''

    @classmethod
    def poll(cls, context):
        return super().poll(context)

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        if context.object:
            row = col.row(align=True)
            row.label(text='Apply Modifiers')

            row = col.row(align=True)
            row.operator('feps.apply_modifier_object_with_shape_keys', icon='SHAPEKEY_DATA')
            row = col.row(align=True)
            row.label(text='Apply Shape Keys')
            row = col.row(align=True)
            row.operator('feps.apply_shape_keys_to_mesh', icon='SHAPEKEY_DATA').obj_name = context.object.name


class FACE_OBJECTS_MODIFIERS_UL_list(bpy.types.UIList):

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname):
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            row = layout.row(align=True)
            row.label(text=item.name, icon='OUTLINER_OB_MESH')
            # row.operator("feps.draw_bake_modifiers", text="modifiers",
            #              emboss=True, icon='DOWNARROW_HLT').obj_name = item.name
        else:
            layout.alignment = 'CENTER'
            layout.label(text='',)


class BAKE_MODIFIERS_UL_list(bpy.types.UIList):
    filter_bake_only: BoolProperty(
        name='Bake Only',
        default=False,
        description='Show only modifiers that can be baked to shape keys.'
    )

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname):

        if self.layout_type in {'DEFAULT', 'COMPACT'}:

            layout.use_property_split = True
            layout.use_property_decorate = False

            row = layout.row(align=True)
            row.prop(item, 'name', text='', emboss=False, icon=item.mod_icon)
            if item.can_bake is False:
                row.enabled = False

            row = layout.row(align=True)
            # if item.type in BAKE_MOD_TYPES:
            obj_item = context.scene.feps_face_objects[get_index_of_parent_collection_item(item)]
            obj = obj_item.get_object()
            if obj:
                mod = obj.modifiers.get(item.name)
                if mod:
                    row.prop(mod, 'show_viewport', text='', icon='RESTRICT_VIEW_ON')

            if item.can_bake:
                row.prop(item, 'bake', text='', icon='CHECKBOX_HLT' if item.bake else 'CHECKBOX_DEHLT')
            else:
                row.label(text='', icon='BLANK1')

    def draw_filter(self, context, layout):
        col = layout.column(align=True)
        col.use_property_split = True
        col.use_property_decorate = True
        row = col.row(align=True)
        row.prop(self, 'filter_bake_only', text='Hide Invalid', icon='FILTER')

    def filter_mod_items(self, bitflag, items, flags=None):
        ''' Filter mods and return true for bake only'''
        if not self.filter_bake_only or not items:
            return flags or []
        if not flags:
            flags = [0] * len(items)
        for i, item in enumerate(items):
            if item.can_bake:
                flags[i] |= bitflag
        return flags

    def filter_items(self, context, data, propname):
        ''' Filter and order items in a list '''
        items = getattr(data, "modifiers")
        filtered = []
        ordered = []
        filtered = self.filter_mod_items(self.bitflag_filter_item, items)
        return filtered, ordered
