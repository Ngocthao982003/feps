import bpy
from bpy.types import Action, FCurve, ID, ActionFCurves
from bpy_extras import anim_utils


def find_slot_by_handle(action: Action, handle: int):
    for slot in action.slots:
        if slot.handle == handle:
            return slot
    return None


def get_active_animation_fcurves_from_id(id: ID = None) -> list[FCurve]:
    if id is None:
        return []
    adt = id.animation_data
    if not adt:
        return []
    action = adt.action
    if not action:
        return []
    if bpy.app.version >= (4, 4, 0):
        slot = adt.action_slot
        if slot is None:
            pass
        else:
            channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
            if channelbag:
                fcurves = channelbag.fcurves
    else:
        fcurves = action.fcurves
    return fcurves


def get_slots_of_id_type(action: Action, target_id_type: str) -> list:
    slots = []
    for slot in action.slots:
        if slot.target_id_type == target_id_type:
            slots.append(slot)
    return slots


def get_valid_slots_for_id(action: Action, target_id: ID) -> list:
    slots = []
    for slot in action.slots:
        if slot.target_id_type == target_id.id_type:
            slots.append(slot)
    return slots


def get_fcurves_from_slot(action: Action, slot=None, ensure=True) -> ActionFCurves:
    if bpy.app.version >= (4, 4, 0):
        channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
        if channelbag:
            fcurves = channelbag.fcurves
        elif ensure:
            channelbag = anim_utils._ensure_channelbag_exists(action, slot)
            fcurves = channelbag.fcurves
    else:
        fcurves = action.fcurves
    return fcurves
