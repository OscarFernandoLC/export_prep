bl_info = {
    "name": "Export Prep Tool",
    "author": "Oscar + ChatGPT",
    "version": (1, 9),
    "blender": (3, 0, 0),
    "location": "View3D > Panel N > Export Prep",
    "description": "Prepara objetos para exportación: N-Gons, transformaciones, normales, UVs, Shade Auto Smooth, Vertex Colors y materiales",
    "category": "Object",
}

import bpy
import bmesh
import math

# Paso 1: N-Gons
class OT_CheckNGons(bpy.types.Operator):
    bl_idname = "object.check_ngons"
    bl_label = "Buscar N-Gons"
    bl_description = "Detecta y selecciona N-Gons en los objetos seleccionados"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        total_ngons = 0
        for obj in context.selected_objects:
            if obj.type != 'MESH':
                continue
            mesh = obj.data
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bm = bmesh.from_edit_mesh(mesh)
            for f in bm.faces:
                f.select = False
            ngons = [f for f in bm.faces if len(f.verts) > 4]
            for f in ngons:
                f.select = True
            bmesh.update_edit_mesh(mesh, loop_triangles=True)
            bpy.ops.object.mode_set(mode='OBJECT')
            obj["ngons_count"] = len(ngons)
            total_ngons += len(ngons)
        if total_ngons == 0:
            self.report({'INFO'}, "No se encontraron N-Gons.")
        else:
            self.report({'WARNING'}, f"Se encontraron {total_ngons} N-Gons.")
        return {'FINISHED'}

# Paso 2: Transformaciones
class OT_ApplyLocation(bpy.types.Operator):
    bl_idname = "object.apply_location_custom"
    bl_label = "Aplicar Ubicación"
    def execute(self, context):
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
        self.report({'INFO'}, "Ubicación aplicada.")
        return {'FINISHED'}

class OT_ApplyRotation(bpy.types.Operator):
    bl_idname = "object.apply_rotation_custom"
    bl_label = "Aplicar Rotación"
    def execute(self, context):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        self.report({'INFO'}, "Rotación aplicada.")
        return {'FINISHED'}

class OT_ApplyScale(bpy.types.Operator):
    bl_idname = "object.apply_scale_custom"
    bl_label = "Aplicar Escala"
    def execute(self, context):
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        self.report({'INFO'}, "Escala aplicada.")
        return {'FINISHED'}

class OT_ApplyAllTransforms(bpy.types.Operator):
    bl_idname = "object.apply_all_transforms"
    bl_label = "Aplicar Todo"
    def execute(self, context):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        self.report({'INFO'}, "Transformaciones aplicadas.")
        return {'FINISHED'}

# Paso 3: Normales
class OT_ToggleFaceOrientation(bpy.types.Operator):
    bl_idname = "view3d.toggle_face_orientation"
    bl_label = "Face Orientation"
    def execute(self, context):
        overlay = context.space_data.overlay
        overlay.show_face_orientation = not overlay.show_face_orientation
        estado = "activado" if overlay.show_face_orientation else "desactivado"
        self.report({'INFO'}, f"Face Orientation {estado}.")
        return {'FINISHED'}

class OT_RecalculateNormals(bpy.types.Operator):
    bl_idname = "object.recalculate_normals_outside"
    bl_label = "Recalcular Normales"
    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type != 'MESH':
                continue
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.normals_make_consistent(inside=False)
            bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, "Normales recalculadas hacia afuera.")
        return {'FINISHED'}

# Paso 4: UVs

class OT_SeamsFromIslandsOnly(bpy.types.Operator):
    bl_idname = "object.seams_from_islands_only"
    bl_label = "Marcar Seams desde Islas UV"
    bl_description = "Marca bordes UV como seams sin hacer unwrap"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.uv.seams_from_islands()
                bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, "Seams marcados desde islas UV.")
        return {'FINISHED'}

class OT_UnwrapSelected(bpy.types.Operator):
    bl_idname = "object.uv_unwrap_selected"
    bl_label = "Unwrap"
    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
                bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, "UVs desempaquetados.")
        return {'FINISHED'}

class OT_SmartUVProject(bpy.types.Operator):
    bl_idname = "object.smart_uv_project"
    bl_label = "Smart UV Project"
    bl_description = "Hace Smart UV Project con los valores por defecto"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        angle_rad = 1.151917  # 66 grados en radianes
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.mesh.mark_seam(clear=True)
                bpy.ops.uv.smart_project(
                    angle_limit=angle_rad,
                    margin_method='SCALED',
                    island_margin=0.00,
                    area_weight=0.0,
                    correct_aspect=True,
                    scale_to_bounds=False
                )
                bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, "Smart UV Project completado.")
        return {'FINISHED'}

class OT_ApplyCheckerUV(bpy.types.Operator):
    bl_idname = "object.apply_checker_uv"
    bl_label = "Aplicar Checker UV"
    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                mat = bpy.data.materials.new(name="UV_Checker")
                mat.use_nodes = True
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                tex = mat.node_tree.nodes.new('ShaderNodeTexChecker')
                coord = mat.node_tree.nodes.new('ShaderNodeTexCoord')
                mapping = mat.node_tree.nodes.new('ShaderNodeMapping')
                mat.node_tree.links.new(coord.outputs['UV'], mapping.inputs['Vector'])
                mat.node_tree.links.new(mapping.outputs['Vector'], tex.inputs['Vector'])
                mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.material_slot_add()
                obj.data.materials[-1] = mat
                idx = obj.active_material_index
                while idx > 0:
                    bpy.ops.object.material_slot_move(direction='UP')
                    idx -= 1
        self.report({'INFO'}, "Checker UV aplicado.")
        return {'FINISHED'}

class OT_RemoveCheckerUV(bpy.types.Operator):
    bl_idname = "object.remove_checker_uv"
    bl_label = "Eliminar Checker UV"
    def execute(self, context):
        for obj in bpy.data.objects:
            if obj.type == 'MESH':
                slots = obj.data.materials
                for i in range(len(slots)-1, -1, -1):
                    if slots[i] and slots[i].name == "UV_Checker":
                        slots.pop(index=i)
        mat = bpy.data.materials.get("UV_Checker")
        if mat:
            bpy.data.materials.remove(mat, do_unlink=True)
        self.report({'INFO'}, "Material 'UV_Checker' eliminado completamente.")
        return {'FINISHED'}

class OT_UVPackmasterPack(bpy.types.Operator):
    bl_idname = "object.uvpackmaster_pack"
    bl_label = "Pack con UVPackmaster"
    def execute(self, context):
        if hasattr(bpy.ops, "uvpackmaster3") and hasattr(bpy.ops.uvpackmaster3, "pack"):
            bpy.ops.uvpackmaster3.pack(mode_id="pack.single_tile")
            self.report({'INFO'}, "Empaquetado con UVPackmaster3.")
        else:
            self.report({'WARNING'}, "UVPackmaster3 no está instalado o activo.")
        return {'FINISHED'}

class OT_CheckUVOverlap(bpy.types.Operator):
    bl_idname = "object.check_uv_overlap"
    bl_label = "Detectar UVs Encimados"
    def execute(self, context):
        encontrado = False
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                bpy.ops.uv.select_overlap()
                bpy.ops.object.mode_set(mode='OBJECT')
                if any(f.select for f in obj.data.polygons):
                    self.report({'WARNING'}, f"{obj.name} tiene UVs encimados.")
                    encontrado = True
        if not encontrado:
            self.report({'INFO'}, "No se encontraron UVs encimados.")
        return {'FINISHED'}

# Paso 5: Shade y Vertex Colors
class OT_ShadeAutoSmooth(bpy.types.Operator):
    bl_idname = "object.shade_auto_smooth"
    bl_label = "Verificar Auto Smooth"

    def execute(self, context):
        mensajes = []
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                estado = obj.data.use_auto_smooth
                angulo = math.degrees(obj.data.auto_smooth_angle)
                mensajes.append(f"{obj.name} → Auto Smooth: {'ON' if estado else 'OFF'}, Ángulo: {angulo:.2f}°")
        for msg in mensajes:
            print(msg)
        self.report({'INFO'}, f"{len(mensajes)} objetos analizados. Mira la consola.")
        return {'FINISHED'}

class OT_ShowVertexColors(bpy.types.Operator):
    bl_idname = "view3d.show_vertex_colors"
    bl_label = "View Vertex"
    def execute(self, context):
        space = context.space_data
        if space.type == 'VIEW_3D':
            space.shading.light = 'FLAT'
            space.shading.color_type = 'VERTEX'
            self.report({'INFO'}, "Viewport muestra Vertex Colors.")
        else:
            self.report({'WARNING'}, "Activa un editor 3D View para usar este operador.")
        return {'FINISHED'}

class OT_ShowNormalShading(bpy.types.Operator):
    bl_idname = "view3d.show_normal_shading"
    bl_label = "View Normal"
    def execute(self, context):
        space = context.space_data
        if space.type == 'VIEW_3D':
            space.shading.color_type = 'MATERIAL'
            space.shading.light = 'STUDIO'
            self.report({'INFO'}, "Viewport vuelve a shading Studio con luz Studio.")
        else:
            self.report({'WARNING'}, "Activa un editor 3D View para usar este operador.")
        return {'FINISHED'}

class OT_VerifyWhiteVertexColors(bpy.types.Operator):
    bl_idname = "object.verify_white_vertex_colors"
    bl_label = "Verificar Vertex Blanco"
    bl_description = "Verifica si hay al menos un Vertex Color completamente blanco"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        total_con_blanco = 0
        total_sin_blanco = 0
        sin_vertex = 0

        for obj in context.selected_objects:
            if obj.type != 'MESH':
                continue

            tiene_blanco = False  # por defecto: no hay vértices blancos

            if obj.data.color_attributes:
                color_layer = obj.data.color_attributes.active_color
                if color_layer:
                    for color in color_layer.data:
                        r, g, b, *_ = color.color
                        # Si el color es blanco (con margen pequeño)
                        if abs(r - 1.0) < 0.001 and abs(g - 1.0) < 0.001 and abs(b - 1.0) < 0.001:
                            tiene_blanco = True
                            break  # basta con encontrar uno blanco
                    if tiene_blanco:
                        total_con_blanco += 1
                    else:
                        total_sin_blanco += 1
                else:
                    sin_vertex += 1
            else:
                sin_vertex += 1

            obj["vertex_white"] = tiene_blanco
            print(f"[Verificación] {obj.name}: vertex_white = {tiene_blanco}")

        self.report({'INFO'}, f"Objetos con blanco: {total_con_blanco}, sin blanco: {total_sin_blanco}, sin vertex: {sin_vertex}")

        # Forzar refresco del UI
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()

        return {'FINISHED'}


# Panel principal
class VIEW3D_PT_ExportPrepPanel(bpy.types.Panel):
    bl_label = "Export Prep"
    bl_idname = "VIEW3D_PT_export_prep"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Export Prep"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Paso 1: Revisar N-Gons")
        layout.operator("object.check_ngons", icon='FACESEL')

        layout.separator()
        layout.label(text="Paso 2: Aplicar Transformaciones")
        row = layout.row(align=True)
        row.operator("object.apply_location_custom", icon='EMPTY_ARROWS', text="Loc")
        row.operator("object.apply_rotation_custom", icon='DRIVER_ROTATIONAL_DIFFERENCE', text="Rot")
        row.operator("object.apply_scale_custom", icon='FULLSCREEN_ENTER', text="Esc")
        layout.operator("object.apply_all_transforms", icon='MODIFIER', text="Aplicar Todo")

        layout.separator()
        layout.label(text="Paso 3: Normales")
        layout.operator("view3d.toggle_face_orientation", icon='SHADING_SOLID')
        layout.operator("object.recalculate_normals_outside", icon='FILE_REFRESH')

        layout.separator()
        layout.label(text="Paso 4: UVs")
        row = layout.row(align=True)
        row.operator("object.smart_uv_project", icon='MOD_UVPROJECT', text="Smart UV")
        row.operator("object.seams_from_islands_only", icon='EDGESEL', text="Islas")
        layout.operator("object.uv_unwrap_selected", icon='GROUP_UVS')
        layout.operator("object.uvpackmaster_pack", icon='UV')
        layout.operator("object.apply_checker_uv", icon='TEXTURE')
        layout.operator("object.remove_checker_uv", icon='X')
        layout.operator("object.check_uv_overlap", icon='ZOOM_SELECTED')

        layout.separator()
        layout.label(text="Paso 5: Shade y Vertex Colors")
        layout.operator("object.shade_auto_smooth", icon='SHADING_RENDERED', text="Verificar Auto Smooth")
        row = layout.row(align=True)
        row.operator("view3d.show_vertex_colors", icon='GROUP_VERTEX')
        row.operator("view3d.show_normal_shading", icon='SHADING_SOLID')
        layout.operator("object.verify_white_vertex_colors", icon='BRUSH_DATA')

        
# Panel de objetos y materiales, con Loc, Rot y Scale en una línea

class VIEW3D_PT_MaterialListPanel(bpy.types.Panel):
    bl_label = "Objetos Y Materiales"
    bl_idname = "VIEW3D_PT_material_list"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Export Prep"

    def draw(self, context):
        layout = self.layout

        selected_objs = [obj for obj in context.selected_objects if obj.type == 'MESH']

        if not selected_objs:
            layout.label(text="No hay objetos seleccionados.")
            return

        def is_exact_zero_vec3(v):
            return all(abs(coord) < 1e-6 for coord in v)

        def is_exact_one_vec3(v):
            return all(abs(coord - 1.0) < 1e-6 for coord in v)

        # Verificación global
        todos_loc = all(is_exact_zero_vec3(obj.location) for obj in selected_objs)
        todos_rot = all(is_exact_zero_vec3(obj.rotation_euler) for obj in selected_objs)
        todos_scale = all(is_exact_one_vec3(obj.scale) for obj in selected_objs)

        row = layout.row(align=True)
        row.label(text="All:")
        row.label(text="Loc", icon='CHECKMARK' if todos_loc else 'CANCEL')
        row.label(text="Rot", icon='CHECKMARK' if todos_rot else 'CANCEL')
        row.label(text="Scale", icon='CHECKMARK' if todos_scale else 'CANCEL')

        # Auto Smooth global
        any_auto_smooth_on = False
        any_faces_flat = False

        for obj in selected_objs:
            mesh = obj.data
            if mesh.use_auto_smooth:
                any_auto_smooth_on = True
            if any(not p.use_smooth for p in mesh.polygons):
                any_faces_flat = True

        row = layout.row()
        if any_auto_smooth_on:
            if any_faces_flat:
                row.label(text="Auto Smooth: Caras PLANAS", icon='ERROR')
            else:
                row.label(text="Auto Smooth: ACTIVADO", icon='CHECKMARK')
        else:
            row.label(text="Auto Smooth: DESACTIVADO", icon='CANCEL')

        # Estado todos Auto Smooth
        todos_auto_smooth = all(obj.data.use_auto_smooth for obj in selected_objs)
        texto_estado = "Todos tienen Auto Smooth activado" if todos_auto_smooth else "No todos tienen Auto Smooth"
        icono_estado = 'CHECKMARK' if todos_auto_smooth else 'CANCEL'
        layout.label(text=texto_estado, icon=icono_estado)

        # N-Gons total
        total_ngons = sum(obj.get("ngons_count", 0) for obj in selected_objs)
        icono_ngons = 'CHECKMARK' if total_ngons == 0 else 'ERROR'
        texto_ngons = f"N-Gons: {total_ngons}"
        layout.label(text=texto_ngons, icon=icono_ngons)

        # Resumen global de vértices blancos
        any_white_vertex = any(obj.get("vertex_white", False) for obj in selected_objs)
        all_no_white_vertex = all(not obj.get("vertex_white", False) for obj in selected_objs)

        if any_white_vertex:
            layout.label(text="Hay vértices con color blanco", icon='ERROR')
        elif all_no_white_vertex:
            layout.label(text="Sin vértices blancos", icon='CHECKMARK')
        else:
            layout.label(text="Verificación de vértices no realizada", icon='INFO')

        # Por objeto detalle
        for obj in selected_objs:
            box = layout.box()
            box.label(text=f"Objeto: {obj.name}", icon='OBJECT_DATAMODE')

            loc = obj.location
            rot = obj.rotation_euler
            scale = obj.scale

            row = box.row(align=True)
            loc_icon = 'CHECKMARK' if is_exact_zero_vec3(loc) else 'CANCEL'
            rot_icon = 'CHECKMARK' if is_exact_zero_vec3(rot) else 'CANCEL'
            scale_icon = 'CHECKMARK' if is_exact_one_vec3(scale) else 'CANCEL'

            row.label(text="Loc", icon=loc_icon)
            row.label(text="Rot", icon=rot_icon)
            row.label(text="Scale", icon=scale_icon)

            row = box.row()
            if "ngons_count" in obj:
                ngons = obj["ngons_count"]
                ngon_icon = 'CHECKMARK' if ngons == 0 else 'CANCEL'
                row.label(text=f"N-Gons: {ngons}", icon=ngon_icon)
            else:
                row.label(text="N-Gons: No calculado", icon='CANCEL')

            if obj.data.materials:
                for mat in obj.data.materials:
                    mat_name = mat.name if mat else "Sin material"
                    box.label(text=f"- {mat_name}", icon='MATERIAL')
            else:
                box.label(text="Sin materiales", icon='ERROR')

            # Verificación de color blanco por objeto
            if "vertex_white" in obj:
                if obj["vertex_white"] is True:
                    box.label(text="⚠ Tiene color blanco", icon='ERROR')
                elif obj["vertex_white"] is False:
                    box.label(text="✅ Sin color blanco", icon='CHECKMARK')
                else:
                    box.label(text="Sin Vertex Colors", icon='X')

def register():
    bpy.utils.register_class(VIEW3D_PT_MaterialListPanel)

def unregister():
    bpy.utils.unregister_class(VIEW3D_PT_MaterialListPanel)

if __name__ == "__main__":
    register()


# Registro
classes = (
    OT_CheckNGons,
    OT_ApplyLocation,
    OT_ApplyRotation,
    OT_ApplyScale,
    OT_ApplyAllTransforms,
    OT_ToggleFaceOrientation,
    OT_RecalculateNormals,
    OT_UnwrapSelected,
    OT_SmartUVProject,
    OT_ApplyCheckerUV,
    OT_RemoveCheckerUV,
    OT_UVPackmasterPack,
    OT_CheckUVOverlap,
    OT_ShadeAutoSmooth,
    OT_ShowVertexColors,
    OT_ShowNormalShading,
    OT_VerifyWhiteVertexColors,
    OT_SeamsFromIslandsOnly,
    VIEW3D_PT_ExportPrepPanel,
    VIEW3D_PT_MaterialListPanel,
)
def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.auto_smooth_angle = bpy.props.FloatProperty(
        name="Ángulo Auto Smooth (°)",
        description="Ángulo para Auto Smooth (en grados)",
        default=30.0,
        min=0.0,
        max=180.0
    )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.auto_smooth_angle

if __name__ == "__main__":
    register()