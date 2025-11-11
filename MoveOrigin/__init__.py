"""
Move Origin Addon for Blender
Provides a convenient hotkey to move only the origin of selected objects
without affecting their mesh data.
"""

import bpy
from bpy.types import AddonPreferences, Operator

VALID_OBJECT_TYPES = {
    "MESH",
    "CURVE",
    "SURFACE",
    "META",
    "FONT",
    "CURVES",
    "POINTCLOUD",
    "VOLUME",
    "GPENCIL",
    "ARMATURE",
    "LATTICE",
}


def get_kmi():
    """
    Get the keymap item for this addon.

    Returns:
        bpy.types.KeyMapItem or None: The keymap item if found, None otherwise.
    """
    wm = bpy.context.window_manager

    for kc in (wm.keyconfigs.addon, wm.keyconfigs.user):
        if kc:
            km = kc.keymaps.get("Object Mode")
            if km:
                for kmi in km.keymap_items:
                    if kmi.idname == "object.move_origin_toggle":
                        return kmi
    return None


class OBJECT_OT_move_origin_toggle(Operator):
    """Move only the origin point of selected objects without affecting their geometry"""

    bl_idname = "object.move_origin_toggle"
    bl_label = "Move Origin Only"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        if context.mode != "OBJECT":
            return False
        if not context.selected_objects:
            return False
        return any(obj.type in VALID_OBJECT_TYPES for obj in context.selected_objects)

    def execute(self, context):
        tool_settings = context.scene.tool_settings
        previous_state = tool_settings.use_transform_data_origin

        try:
            tool_settings.use_transform_data_origin = True
            bpy.ops.transform.translate("INVOKE_DEFAULT")
            return {"FINISHED"}
        finally:
            tool_settings.use_transform_data_origin = previous_state


class OBJECT_OT_toggle_modifier(Operator):
    """
    Toggle modifier key for the Move Origin shortcut.

    Toggles between enabled (1) and disabled (0) states for Ctrl, Shift, or Alt modifiers.
    This operator is used internally by the addon preferences panel.
    """

    bl_idname = "object.move_origin_toggle_modifier"
    bl_label = "Toggle Modifier"

    modifier: bpy.props.StringProperty()

    def execute(self, context):
        if self.modifier not in {"ctrl", "shift", "alt"}:
            self.report({"ERROR"}, f"Invalid modifier: {self.modifier}")
            return {"CANCELLED"}

        kmi = get_kmi()
        if kmi:
            current = getattr(kmi, self.modifier)
            setattr(kmi, self.modifier, 1 if current != 1 else 0)
        else:
            self.report({"WARNING"}, "Keymap item not found")
            return {"CANCELLED"}

        return {"FINISHED"}


class MoveOriginPreferences(AddonPreferences):
    bl_idname = __name__

    def draw(self, context):
        layout = self.layout

        box = layout.box()
        kmi = get_kmi()

        if kmi:
            col = box.column()

            row = col.row(align=True)
            row.label(text="Key:")
            row.prop(kmi, "type", text="", full_event=True)

            col.separator()

            split = col.split(factor=0.2)
            split.label(text="Modifiers:")
            row = split.row(align=True)

            for attr, label in [("ctrl", "Ctrl"), ("shift", "Shift"), ("alt", "Alt")]:
                is_enabled = getattr(kmi, attr) == 1
                op = row.operator(
                    "object.move_origin_toggle_modifier", text=label, depress=is_enabled
                )
                op.modifier = attr

            col.separator()
            col.label(
                text="Usage: Select objects and press the shortcut to move their origins",
                icon="INFO",
            )
        else:
            box.label(text="Keymap not found. Try reloading the addon.", icon="ERROR")


addon_keymaps = []


def register_keymaps():
    """Register addon keymap items."""
    wm = bpy.context.window_manager
    if not wm:
        return

    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="Object Mode", space_type="EMPTY")
        kmi = km.keymap_items.new(
            OBJECT_OT_move_origin_toggle.bl_idname, "G", "PRESS", ctrl=True
        )
        addon_keymaps.append((km, kmi))


def unregister_keymaps():
    """Unregister addon keymap items."""
    for km, kmi in addon_keymaps:
        try:
            km.keymap_items.remove(kmi)
        except (ReferenceError, RuntimeError):
            pass
    addon_keymaps.clear()


def register():
    bpy.utils.register_class(OBJECT_OT_move_origin_toggle)
    bpy.utils.register_class(OBJECT_OT_toggle_modifier)
    bpy.utils.register_class(MoveOriginPreferences)
    register_keymaps()


def unregister():
    unregister_keymaps()
    bpy.utils.unregister_class(MoveOriginPreferences)
    bpy.utils.unregister_class(OBJECT_OT_toggle_modifier)
    bpy.utils.unregister_class(OBJECT_OT_move_origin_toggle)


if __name__ == "__main__":
    register()
