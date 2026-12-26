import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler

# =============================================================================
# 01_build_sculpted_mascot.py (v2 - Reference-Faithful Sculpted Mascot)
# =============================================================================


def clear_scene():
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 960
    scene.render.resolution_y = 1200
    scene.render.fps = 30
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = 0.22


def get_view_override(obj=None, selected=None):
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == 'WINDOW'), area.regions[0])
    ctx = {"window": win, "area": area, "region": region}
    if obj is not None:
        ctx["active_object"] = obj
        ctx["object"] = obj
    if selected is not None:
        ctx["selected_objects"] = selected
        ctx["selected_editable_objects"] = selected
    return bpy.context.temp_override(**ctx)


def set_smooth(obj):
    if obj.type != 'MESH':
        return
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def setup_lighting_and_world():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("HorrorWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.016, 0.024, 0.026, 1.0)
        bg.inputs["Strength"].default_value = 0.20

    # Grungy wet studio floor
    fmesh = bpy.data.meshes.new("Studio_Floor")
    fbm = bmesh.new()
    bmesh.ops.create_grid(fbm, x_segments=1, y_segments=1, size=10.0)
    fbm.to_mesh(fmesh)
    fbm.free()
    floor = bpy.data.objects.new("Studio_Floor", fmesh)
    scene.collection.objects.link(floor)

    fmat = bpy.data.materials.new("Mat_StudioFloor")
    fmat.use_nodes = True
    nt = fmat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 9.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.018, 0.022, 0.022, 1.0)
    ramp.color_ramp.elements[1].color = (0.095, 0.105, 0.098, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    r_ramp = nt.nodes.new("ShaderNodeMapRange")
    r_ramp.inputs["To Min"].default_value = 0.22
    r_ramp.inputs["To Max"].default_value = 0.62
    nt.links.new(ns.outputs["Fac"], r_ramp.inputs["Value"])
    nt.links.new(r_ramp.outputs["Result"], bsdf.inputs["Roughness"])
    floor.data.materials.append(fmat)

    # Focused overhead mascot spotlight
    key = bpy.data.lights.new("Key_Spot", type='SPOT')
    key.energy = 950.0
    key.color = (0.98, 0.95, 0.90)
    key.spot_size = math.radians(44)
    key.spot_blend = 0.58
    key.shadow_soft_size = 0.35
    key_obj = bpy.data.objects.new("Key_Spot", key)
    scene.collection.objects.link(key_obj)
    key_obj.location = (-0.25, -2.25, 4.9)
    key_obj.rotation_euler = (Vector((0.0, 0.0, 1.38)) - key_obj.location).to_track_quat('-Z', 'Y').to_euler()

    # Cool smoky teal rim left
    rim_l = bpy.data.lights.new("Rim_Left", type='AREA')
    rim_l.energy = 150.0
    rim_l.color = (0.48, 0.72, 0.72)
    rim_l.size = 2.2
    rim_l_obj = bpy.data.objects.new("Rim_Left", rim_l)
    scene.collection.objects.link(rim_l_obj)
    rim_l_obj.location = (-2.6, 1.2, 2.2)
    rim_l_obj.rotation_euler = (Vector((0, 0, 1.3)) - rim_l_obj.location).to_track_quat('-Z', 'Y').to_euler()

    # Warm amber rim right
    rim_r = bpy.data.lights.new("Rim_Right", type='AREA')
    rim_r.energy = 140.0
    rim_r.color = (0.98, 0.50, 0.22)
    rim_r.size = 2.0
    rim_r_obj = bpy.data.objects.new("Rim_Right", rim_r)
    scene.collection.objects.link(rim_r_obj)
    rim_r_obj.location = (2.6, 1.0, 1.65)
    rim_r_obj.rotation_euler = (Vector((0, 0, 1.25)) - rim_r_obj.location).to_track_quat('-Z', 'Y').to_euler()

    # Soft front fill
    fill = bpy.data.lights.new("Front_Fill", type='AREA')
    fill.energy = 48.0
    fill.color = (0.92, 0.90, 0.96)
    fill.size = 1.8
    fill_obj = bpy.data.objects.new("Front_Fill", fill)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (0.55, -3.4, 1.55)
    fill_obj.rotation_euler = (Vector((0, 0, 1.38)) - fill_obj.location).to_track_quat('-Z', 'Y').to_euler()

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 55.0
    cam_obj = bpy.data.objects.new("Main_Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (-0.52, -4.45, 1.36)
    cam_obj.rotation_euler = (Vector((0.02, 0.0, 1.30)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam_obj


# =============================================================================
# REFERENCE-MATCHED PBR MATERIALS
# =============================================================================
def create_plush_shader(name, is_torso=False, is_tail=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Saturated rich Barney magenta-purple plush (warmer, richer magenta!)
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 3.5
    n_var.inputs["Detail"].default_value = 8.0
    n_var.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])

    mix_purple = nt.nodes.new("ShaderNodeMix")
    mix_purple.data_type = 'RGBA'
    mix_purple.inputs[6].default_value = (0.34, 0.035, 0.25, 1.0)   # Deep rich Barney magenta-purple
    mix_purple.inputs[7].default_value = (0.14, 0.015, 0.115, 1.0)  # Aged plum shadow
    nt.links.new(n_var.outputs["Fac"], mix_purple.inputs[0])
    cur_col = mix_purple.outputs[2]

    # 2. Integrated mossy yellow-green belly (richer green + dark mottling!)
    if is_torso:
        vc_belly = nt.nodes.new("ShaderNodeAttribute")
        vc_belly.attribute_name = "BellyMask"

        mix_belly_tone = nt.nodes.new("ShaderNodeMix")
        mix_belly_tone.data_type = 'RGBA'
        mix_belly_tone.inputs[6].default_value = (0.28, 0.37, 0.045, 1.0)  # Vibrant worn olive-moss green
        mix_belly_tone.inputs[7].default_value = (0.12, 0.18, 0.020, 1.0)  # Damp dark moss
        nt.links.new(n_var.outputs["Fac"], mix_belly_tone.inputs[0])

        mix_torso = nt.nodes.new("ShaderNodeMix")
        mix_torso.data_type = 'RGBA'
        nt.links.new(vc_belly.outputs["Fac"], mix_torso.inputs[0])
        nt.links.new(cur_col, mix_torso.inputs[6])
        nt.links.new(mix_belly_tone.outputs[2], mix_torso.inputs[7])
        cur_col = mix_torso.outputs[2]

    if is_tail:
        vc_tail = nt.nodes.new("ShaderNodeAttribute")
        vc_tail.attribute_name = "BellyMask"
        mix_tail = nt.nodes.new("ShaderNodeMix")
        mix_tail.data_type = 'RGBA'
        nt.links.new(vc_tail.outputs["Fac"], mix_tail.inputs[0])
        nt.links.new(cur_col, mix_tail.inputs[6])
        mix_tail.inputs[7].default_value = (0.30, 0.38, 0.065, 1.0)
        cur_col = mix_tail.outputs[2]

    # 3. Large olive mascot spots
    vc_spot = nt.nodes.new("ShaderNodeAttribute")
    vc_spot.attribute_name = "SpotMask"
    mix_spot = nt.nodes.new("ShaderNodeMix")
    mix_spot.data_type = 'RGBA'
    nt.links.new(vc_spot.outputs["Fac"], mix_spot.inputs[0])
    nt.links.new(cur_col, mix_spot.inputs[6])
    mix_spot.inputs[7].default_value = (0.34, 0.40, 0.065, 1.0)
    cur_col = mix_spot.outputs[2]

    # 4. Exposed beige stuffing foam rips with dark frayed outline!
    vc_rip = nt.nodes.new("ShaderNodeAttribute")
    vc_rip.attribute_name = "RipMask"
    mix_rip = nt.nodes.new("ShaderNodeMix")
    mix_rip.data_type = 'RGBA'
    nt.links.new(vc_rip.outputs["Fac"], mix_rip.inputs[0])
    nt.links.new(cur_col, mix_rip.inputs[6])
    mix_rip.inputs[7].default_value = (0.38, 0.30, 0.13, 1.0)
    cur_col = mix_rip.outputs[2]

    # 5. Heavy high-contrast mildew / mud / soot horror grime splotches!
    n_grime1 = nt.nodes.new("ShaderNodeTexNoise")
    n_grime1.inputs["Scale"].default_value = 7.5
    n_grime1.inputs["Detail"].default_value = 12.0
    n_grime1.inputs["Roughness"].default_value = 0.84
    nt.links.new(tc.outputs["Object"], n_grime1.inputs["Vector"])

    ramp_g1 = nt.nodes.new("ShaderNodeValToRGB")
    ramp_g1.color_ramp.elements[0].position = 0.45
    ramp_g1.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp_g1.color_ramp.elements[1].position = 0.64
    ramp_g1.color_ramp.elements[1].color = (0.94, 0.94, 0.94, 1)
    nt.links.new(n_grime1.outputs["Fac"], ramp_g1.inputs["Fac"])

    mix_grime = nt.nodes.new("ShaderNodeMix")
    mix_grime.data_type = 'RGBA'
    mix_grime.inputs[7].default_value = (0.016, 0.014, 0.008, 1.0)
    nt.links.new(ramp_g1.outputs["Color"], mix_grime.inputs[0])
    nt.links.new(cur_col, mix_grime.inputs[6])
    cur_col = mix_grime.outputs[2]

    # 6. Ambient Occlusion darkening deep creases, eyelids, mouth folds & joints!
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.22
    nt.links.new(cur_col, ao.inputs["Color"])

    ao_ramp = nt.nodes.new("ShaderNodeValToRGB")
    ao_ramp.color_ramp.elements[0].position = 0.12
    ao_ramp.color_ramp.elements[0].color = (0.10, 0.05, 0.08, 1.0)
    ao_ramp.color_ramp.elements[1].position = 0.85
    ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs[0].default_value = 0.95
    nt.links.new(cur_col, mix_ao.inputs[6])
    nt.links.new(ao_ramp.outputs["Color"], mix_ao.inputs[7])
    nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

    # 7. Shaggy matted fleece plush bump (fine fur fibers + macro suit wrinkles!)
    n_fuzz1 = nt.nodes.new("ShaderNodeTexNoise")
    n_fuzz1.inputs["Scale"].default_value = 140.0
    n_fuzz1.inputs["Detail"].default_value = 14.0
    n_fuzz1.inputs["Roughness"].default_value = 0.88
    nt.links.new(tc.outputs["Object"], n_fuzz1.inputs["Vector"])

    n_fuzz2 = nt.nodes.new("ShaderNodeTexNoise")
    n_fuzz2.inputs["Scale"].default_value = 18.0
    n_fuzz2.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n_fuzz2.inputs["Vector"])

    bump1 = nt.nodes.new("ShaderNodeBump")
    bump1.inputs["Strength"].default_value = 0.55
    bump1.inputs["Distance"].default_value = 0.016
    nt.links.new(n_fuzz1.outputs["Fac"], bump1.inputs["Height"])

    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.28
    bump2.inputs["Distance"].default_value = 0.028
    nt.links.new(n_fuzz2.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump1.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Sheen Weight"].default_value = 0.88
    bsdf.inputs["Sheen Roughness"].default_value = 0.68
    bsdf.inputs["Sheen Tint"].default_value = (0.82, 0.45, 0.78, 1.0)
    return mat


def create_eye_material():
    """
    FIXED! Uses Generated coords [0..1] centered at (0.5, 0.5, 0.5) so eye size
    never breaks the iris/pupil scale! Produces the EXACT huge yellowed sclera,
    olive-grey striated iris, dark limbal ring, and tiny pinprick horror pupil!
    """
    mat = bpy.data.materials.new("Mat_MascotEye")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Map Generated [0..1] -> [-1..+1]
    vec_sub = nt.nodes.new("ShaderNodeVectorMath")
    vec_sub.operation = 'SUBTRACT'
    vec_sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(tc.outputs["Generated"], vec_sub.inputs[0])

    vec_scale = nt.nodes.new("ShaderNodeVectorMath")
    vec_scale.operation = 'SCALE'
    vec_scale.inputs["Scale"].default_value = 2.0
    nt.links.new(vec_sub.outputs["Vector"], vec_scale.inputs[0])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec_scale.outputs["Vector"], sep.inputs["Vector"])

    # Front of eye is -Y; compute radial distance in XZ plane: r = sqrt(x^2 + z^2) in [0..1]
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MULTIPLY'
    mz = nt.nodes.new("ShaderNodeMath"); mz.operation = 'MULTIPLY'
    nt.links.new(sep.outputs["X"], mx.inputs[0]); nt.links.new(sep.outputs["X"], mx.inputs[1])
    nt.links.new(sep.outputs["Z"], mz.inputs[0]); nt.links.new(sep.outputs["Z"], mz.inputs[1])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = 'ADD'
    nt.links.new(mx.outputs["Value"], add.inputs[0]); nt.links.new(mz.outputs["Value"], add.inputs[1])
    rad = nt.nodes.new("ShaderNodeMath"); rad.operation = 'SQRT'
    nt.links.new(add.outputs["Value"], rad.inputs[0])

    # Color ramp matching the exact uncanny eyes in the reference image:
    # 0.00-0.15: tiny black pupil
    # 0.16-0.38: pale olive-grey uncanny iris
    # 0.39-0.44: dark limbal outline ring
    # 0.45-0.82: yellowed off-white bulging sclera
    # 0.85-1.00: grimy dark recessed edge inside eyelid
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = 'LINEAR'
    cr.elements[0].position = 0.13; cr.elements[0].color = (0.005, 0.005, 0.005, 1.0)
    e1 = cr.elements.new(0.16); e1.color = (0.34, 0.33, 0.22, 1.0)
    e2 = cr.elements.new(0.36); e2.color = (0.22, 0.24, 0.15, 1.0)
    e3 = cr.elements.new(0.41); e3.color = (0.04, 0.04, 0.03, 1.0)
    e4 = cr.elements.new(0.45); e4.color = (0.82, 0.77, 0.56, 1.0)
    e5 = cr.elements.new(0.76); e5.color = (0.68, 0.62, 0.42, 1.0)
    cr.elements[-1].position = 0.96; cr.elements[-1].color = (0.24, 0.18, 0.11, 1.0)
    nt.links.new(rad.outputs["Value"], ramp.inputs["Fac"])

    # Subtle grime/bloodshot veins on sclera
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Generated"], ns.inputs["Vector"])
    mix_vein = nt.nodes.new("ShaderNodeMix")
    mix_vein.data_type = 'RGBA'
    mix_vein.blend_type = 'MULTIPLY'
    mix_vein.inputs[0].default_value = 0.18
    nt.links.new(ramp.outputs["Color"], mix_vein.inputs[6])
    nt.links.new(ns.outputs["Color"], mix_vein.inputs[7])
    nt.links.new(mix_vein.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.10
    bsdf.inputs["Coat Weight"].default_value = 0.95
    bsdf.inputs["Coat Roughness"].default_value = 0.04
    return mat


def make_pbr(name, color, roughness=0.4, metallic=0.0, coat=0.0, coat_rough=0.08, bump_scale=0.0, bump_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 8.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.012
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def create_materials():
    return {
        "plush":      create_plush_shader("Mat_PurplePlush", is_torso=False),
        "torso":      create_plush_shader("Mat_TorsoPlush",  is_torso=True),
        "tail":       create_plush_shader("Mat_TailPlush",   is_tail=True),
        "eye_sclera": make_pbr("Mat_EyeSclera", (0.78, 0.72, 0.50, 1.0),    roughness=0.12, coat=1.0, coat_rough=0.04, bump_scale=22.0, bump_strength=0.04),
        "eye_limbal": make_pbr("Mat_EyeLimbal", (0.045, 0.045, 0.032, 1.0), roughness=0.10, coat=1.0, coat_rough=0.03),
        "eye_iris":   make_pbr("Mat_EyeIris",   (0.25, 0.27, 0.16, 1.0),    roughness=0.10, coat=1.0, coat_rough=0.03),
        "eye_pupil":  make_pbr("Mat_EyePupil",  (0.006, 0.006, 0.006, 1.0), roughness=0.04, coat=1.0, coat_rough=0.02),
        "joint":      make_pbr("Mat_DarkJoint", (0.048, 0.020, 0.052, 1.0), roughness=0.46, metallic=0.30, bump_scale=24.0, bump_strength=0.22),
        "stitch":     make_pbr("Mat_Stitch",    (0.055, 0.038, 0.045, 1.0), roughness=0.88),
        "tooth":      make_pbr("Mat_TeethClaws",(0.54, 0.46, 0.28, 1.0),    roughness=0.34, coat=0.25, coat_rough=0.22, bump_scale=28.0, bump_strength=0.06),
        # Deep pitch-black matte-wet inner mouth abyss (no distracting white glare!)
        "mouth":      make_pbr("Mat_MouthInner",(0.014, 0.003, 0.006, 1.0), roughness=0.72, coat=0.12, coat_rough=0.35),
        "tentacle":   make_pbr("Mat_Tentacle",  (0.050, 0.008, 0.075, 1.0), roughness=0.10, coat=1.0,  coat_rough=0.03, bump_scale=24.0, bump_strength=0.25),
    }


def make_detailed_eyeball(name, loc, radius, mats, col):
    """
    UV-sphere rotated 90° around X so concentric polar rings face -Y (forward!).
    Material slots assigned directly to faces -> works 100% after mesh join AND in Roblox FBX!
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=20, radius=radius)
    # Rotate pole (+Z) to point forward (-Y): +90 deg around X maps (0,0,1) -> (0,-1,0)!
    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.radians(90), 3, 'X'), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    obj.scale = Vector((1.0, 0.96, 1.02))
    obj.data.materials.append(mats["eye_sclera"])  # 0
    obj.data.materials.append(mats["eye_limbal"])  # 1
    obj.data.materials.append(mats["eye_iris"])    # 2
    obj.data.materials.append(mats["eye_pupil"])   # 3

    for poly in obj.data.polygons:
        c = poly.center
        # Angle from forward -Y axis
        fwd_dot = max(-1.0, min(1.0, -c.y / max(c.length, 1e-6)))
        ang_deg = math.degrees(math.acos(fwd_dot))
        if ang_deg < 11.5:
            poly.material_index = 3  # Tiny pinprick black pupil
        elif ang_deg < 24.5:
            poly.material_index = 2  # Pale olive-grey horror iris
        elif ang_deg < 28.5:
            poly.material_index = 1  # Dark limbal outline ring
        else:
            poly.material_index = 0  # Yellowed bulging sclera

    link_to_col(obj, col)
    set_smooth(obj)
    return obj


def build_remeshed_organic_part(name, blobs, col, mat, voxel_size=0.014, smooth_iters=8, decimate_ratio=0.35, subtract_blobs=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for spec in blobs:
        kind = spec[0]
        if kind == "sphere":
            _, loc, scale, rot = spec
            ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
            m = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1.0))
            bmesh.ops.transform(bm, matrix=m, verts=ret["verts"])
        elif kind == "capsule":
            _, p0, p1, r0, r1 = spec
            a, b = Vector(p0), Vector(p1)
            steps = 7
            for k in range(steps + 1):
                f = k / steps
                c = a.lerp(b, f)
                r = r0 * (1.0 - f) + r1 * f
                ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
                bmesh.ops.transform(bm, matrix=Matrix.Translation(c), verts=ret["verts"])

    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_to_col(obj, col)

    rem = obj.modifiers.new("VoxelFuse", 'REMESH')
    rem.mode = 'VOXEL'
    rem.voxel_size = voxel_size
    rem.use_smooth_shade = True
    with get_view_override(obj=obj, selected=[obj]):
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=rem.name)

    if subtract_blobs:
        for idx_c, (_, loc, scale, rot) in enumerate(subtract_blobs):
            cmesh = bpy.data.meshes.new(f"{name}_Carve_{idx_c}")
            cbm = bmesh.new()
            ret = bmesh.ops.create_icosphere(cbm, subdivisions=3, radius=1.0)
            m = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1.0))
            bmesh.ops.transform(cbm, matrix=m, verts=ret["verts"])
            cbm.to_mesh(cmesh); cbm.free()
            cobj = bpy.data.objects.new(f"{name}_Carve_{idx_c}", cmesh)
            link_to_col(cobj, col)

            bool_mod = obj.modifiers.new(f"Carve_{idx_c}", 'BOOLEAN')
            bool_mod.operation = 'DIFFERENCE'
            bool_mod.solver = 'EXACT'
            bool_mod.object = cobj
            with get_view_override(obj=obj, selected=[obj]):
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.modifier_apply(modifier=bool_mod.name)
            bpy.data.objects.remove(cobj, do_unlink=True)

        rem2 = obj.modifiers.new("VoxelClean", 'REMESH')
        rem2.mode = 'VOXEL'
        rem2.voxel_size = voxel_size * 1.05
        rem2.use_smooth_shade = True
        with get_view_override(obj=obj, selected=[obj]):
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=rem2.name)

    sm = obj.modifiers.new("Smooth", 'SMOOTH')
    sm.factor = 0.5
    sm.iterations = smooth_iters
    with get_view_override(obj=obj, selected=[obj]):
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=sm.name)

    if decimate_ratio < 0.99:
        dec = obj.modifiers.new("Decimate", 'DECIMATE')
        dec.ratio = decimate_ratio
        with get_view_override(obj=obj, selected=[obj]):
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=dec.name)

    for attr_name in ("BellyMask", "SpotMask", "RipMask"):
        if attr_name not in obj.data.color_attributes:
            ca = obj.data.color_attributes.new(name=attr_name, type='BYTE_COLOR', domain='CORNER')
            for d in ca.data:
                d.color = (0.0, 0.0, 0.0, 1.0)

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = 0
    set_smooth(obj)
    return obj


def paint_mask_zones(obj, attr_name, fn):
    mesh = obj.data
    ca = mesh.color_attributes.get(attr_name)
    if not ca:
        ca = mesh.color_attributes.new(name=attr_name, type='BYTE_COLOR', domain='CORNER')
    mw = obj.matrix_world
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mw @ mesh.vertices[mesh.loops[li].vertex_index].co
            v = max(0.0, min(1.0, fn(co)))
            ca.data[li].color = (v, v, v, 1.0)


def make_cone_tooth(name, base_loc, tip_loc, radius, mat, col, segs=6):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    base, tip = Vector(base_loc), Vector(tip_loc)
    axis = tip - base
    length = axis.length
    z_dir = axis.normalized()
    up_ref = Vector((0, 0, 1)) if abs(z_dir.z) < 0.9 else Vector((1, 0, 0))
    x_dir = z_dir.cross(up_ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    r0, r1 = [], []
    for s in range(segs):
        ang = 2.0 * math.pi * s / segs
        d = x_dir * math.cos(ang) + y_dir * math.sin(ang)
        r0.append(bm.verts.new(base + d * radius))
        r1.append(bm.verts.new(base + z_dir * (length * 0.55) + d * (radius * 0.65)))
    v_tip = bm.verts.new(tip)
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
        bm.faces.new((r1[s], r1[sn], v_tip))
    bm.faces.new(list(reversed(r0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    set_smooth(obj)
    return obj


def make_stitch_seam(name, points, mat, col, width=0.025, thick=0.004):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for i in range(len(points) - 1):
        p0, p1 = Vector(points[i]), Vector(points[i + 1])
        seg = p1 - p0
        steps = max(1, int(seg.length / 0.034))
        t_dir = seg.normalized()
        n_guess = Vector((p0.x, p0.y - 0.1, p0.z - 1.35)).normalized()
        perp = t_dir.cross(n_guess)
        perp = Vector((1, 0, 0)) if perp.length < 1e-4 else perp.normalized()
        for k in range(steps):
            c = p0.lerp(p1, (k + 0.5) / steps)
            a, b = c - perp * (width * 0.5), c + perp * (width * 0.5)
            no = perp.cross(t_dir).normalized()
            v = [
                bm.verts.new(a + no * thick + t_dir * thick),
                bm.verts.new(a + no * thick - t_dir * thick),
                bm.verts.new(a - no * thick - t_dir * thick),
                bm.verts.new(a - no * thick + t_dir * thick),
                bm.verts.new(b + no * thick + t_dir * thick),
                bm.verts.new(b + no * thick - t_dir * thick),
                bm.verts.new(b - no * thick - t_dir * thick),
                bm.verts.new(b - no * thick + t_dir * thick),
            ]
            bm.faces.new((v[0], v[1], v[5], v[4]))
            bm.faces.new((v[1], v[2], v[6], v[5]))
            bm.faces.new((v[2], v[3], v[7], v[6]))
            bm.faces.new((v[3], v[0], v[4], v[7]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def make_tapered_tube(name, points, radii, segs, mat, col, bump_bulge=0.0):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    n = len(points)
    for i, (pt, rad) in enumerate(zip(points, radii)):
        p = Vector(pt)
        t = (Vector(points[1]) - p).normalized() if i == 0 else ((p - Vector(points[i - 1])).normalized() if i == n - 1 else (Vector(points[i + 1]) - Vector(points[i - 1])).normalized())
        up = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
        sx = t.cross(up).normalized()
        sy = sx.cross(t).normalized()
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            rm = rad * (1.0 + bump_bulge * math.sin(ang * 3.0 + i * 1.4)) if (bump_bulge > 0 and 0 < i < n - 1) else rad
            ring.append(bm.verts.new(p + (sx * math.cos(ang) + sy * math.sin(ang)) * rm))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    for attr_name in ("BellyMask", "SpotMask", "RipMask"):
        ca = obj.data.color_attributes.new(name=attr_name, type='BYTE_COLOR', domain='CORNER')
        for d in ca.data:
            d.color = (0.0, 0.0, 0.0, 1.0)
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    set_smooth(obj)
    return obj


def make_uv_sphere(name, radius, loc, scale=(1, 1, 1), rot=(0, 0, 0), segs=18, rings=12, mat=None, col=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    obj.scale = Vector(scale)
    obj.rotation_euler = Euler(rot)
    if mat:
        obj.data.materials.append(mat)
    link_to_col(obj, col)
    set_smooth(obj)
    return obj


# =============================================================================
# BUILD REFERENCE-FAITHFUL SCULPTED PURPLE DINO MASCOT
# =============================================================================
def build_sculpted_mascot():
    clear_scene()
    setup_lighting_and_world()
    mats = create_materials()

    col = bpy.data.collections.new("PurpleDino_Parts")
    bpy.context.scene.collection.children.link(col)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SCULPTED PEAR-SHAPED TORSO
    # -------------------------------------------------------------------------
    torso_blobs = [
        ("sphere", (0.0,  0.02, 1.05), (0.31, 0.29, 0.24), (0, 0, 0)),       # Pelvis
        ("sphere", (0.0, -0.05, 1.25), (0.35, 0.35, 0.28), (0.10, 0, 0)),    # Full heavy potbelly
        ("sphere", (0.0, -0.02, 1.49), (0.32, 0.30, 0.25), (0, 0, 0)),       # Upper chest
        ("sphere", (0.0,  0.01, 1.72), (0.29, 0.24, 0.19), (0, 0, 0)),       # Sloped mascot shoulders
        ("sphere", (0.0,  0.00, 1.88), (0.19, 0.18, 0.13), (0, 0, 0)),       # Neck collar
        ("sphere", (0.0,  0.14, 1.05), (0.22, 0.22, 0.20), (0, 0, 0)),       # Rear hip/tail merge
    ]
    torso = build_remeshed_organic_part(
        "Part_Torso", torso_blobs, col, mats["torso"],
        voxel_size=0.020, smooth_iters=10, decimate_ratio=0.30
    )
    def belly_mask_fn(p):
        if p.y > -0.10:
            return 0.0
        zn = (p.z - 1.36) / 0.38
        half_w = 0.24 - 0.06 * max(0.0, zn) - 0.05 * (zn ** 2)
        dx = abs(p.x) / max(0.05, half_w)
        d = math.sqrt(dx * dx + zn * zn)
        return max(0.0, min(1.0, (1.03 - d) * 16.0))

    paint_mask_zones(torso, "BellyMask", belly_mask_fn)

    torso_spots = [
        (Vector((0.28, -0.15, 1.32)), 0.095),
        (Vector((-0.28, -0.11, 1.45)), 0.080),
        (Vector((0.25,  0.04, 1.56)), 0.075),
    ]
    paint_mask_zones(torso, "SpotMask", lambda p: max(
        (max(0.0, (r - (p - c).length) * 30.0) for c, r in torso_spots), default=0.0
    ))
    torso_rips = [
        (Vector((0.10, -0.35, 1.21)), 0.062),
        (Vector((-0.11, -0.33, 1.47)), 0.042),
    ]
    paint_mask_zones(torso, "RipMask", lambda p: max(
        (max(0.0, (r - (p - c).length) * 32.0) for c, r in torso_rips), default=0.0
    ))

    make_stitch_seam("Part_Stitches_TorsoL", [(-0.17, -0.27, 1.09), (-0.22, -0.29, 1.28), (-0.20, -0.27, 1.48), (-0.14, -0.24, 1.68)], mats["stitch"], col)
    make_stitch_seam("Part_Stitches_TorsoR", [(0.17, -0.27, 1.09), (0.22, -0.29, 1.28), (0.20, -0.27, 1.48), (0.14, -0.24, 1.68)], mats["stitch"], col)

    # -------------------------------------------------------------------------
    # 2. SCULPTED BARNEY-HORROR HEAD (Oversized Iconic Mascot Head + Sweeping U-Grin)
    # -------------------------------------------------------------------------
    head_blobs = [
        # Larger, wider mascot cranium dome (matching reference oversized head!)
        ("sphere", (0.0,   0.04, 2.29), (0.30, 0.31, 0.285), (0.12, 0, 0)),
        ("sphere", (0.0,   0.01, 2.45), (0.24, 0.24, 0.175), (0.15, 0, 0)),
        # Broad rounded Barney dinosaur snout sweeping forward
        ("sphere", (0.0,  -0.21, 2.22), (0.26, 0.31, 0.158), (0.16, 0, 0)),
        ("sphere", (0.0,  -0.39, 2.19), (0.205, 0.19, 0.125), (0.08, 0, 0)),
        # Sweeping UPWARD smile cheek folds framing the big crescent grin!
        ("sphere", (-0.21, -0.09, 2.24), (0.125, 0.19, 0.16), (0.15, 0.18, -0.26)),
        ("sphere", (0.21,  -0.09, 2.24), (0.125, 0.19, 0.16), (0.15, -0.18, 0.26)),
        # Thick sculpted brow/eyelid rings around BOTH eyes!
        ("sphere", (-0.118, -0.185, 2.385), (0.105, 0.095, 0.105), (0.10, 0, 0)),
        ("sphere", (0.118,  -0.185, 2.392), (0.108, 0.095, 0.108), (0.10, 0, 0)),
    ]
    # Exact individual boolean carves -> guaranteed symmetric sockets & sweeping U-mouth!
    head_carve = [
        ("sphere", (0.0,    -0.24, 2.01), (0.225, 0.29, 0.130), (-0.14, 0, 0)),
        ("sphere", (-0.185, -0.15, 2.13), (0.105, 0.145, 0.085), (0.0, 0.58, -0.45)),
        ("sphere", (0.185,  -0.15, 2.13), (0.105, 0.145, 0.085), (0.0, -0.58, 0.45)),
        # Deep symmetric eye socket cups!
        ("sphere", (-0.118, -0.255, 2.385), (0.074, 0.078, 0.074), (0, 0, 0)),
        ("sphere", (0.118,  -0.255, 2.392), (0.076, 0.078, 0.076), (0, 0, 0)),
        # Subtle nostril pits
        ("sphere", (-0.075, -0.555, 2.215), (0.026, 0.024, 0.022), (0, 0, 0)),
        ("sphere", (0.075,  -0.555, 2.215), (0.026, 0.024, 0.022), (0, 0, 0)),
    ]
    head = build_remeshed_organic_part(
        "Part_Head_Sculpt", head_blobs, col, mats["plush"],
        voxel_size=0.014, smooth_iters=8, decimate_ratio=0.22,
        subtract_blobs=head_carve
    )
    head_rips = [
        (Vector((0.02, -0.36, 2.30)), 0.058),
        (Vector((0.20, -0.17, 2.28)), 0.048),
    ]
    paint_mask_zones(head, "RipMask", lambda p: max(
        (max(0.0, (r - (p - c).length) * 30.0) for c, r in head_rips), default=0.0
    ))

    # Pitch-black deep mouth abyss & throat
    make_uv_sphere("Part_Head_MouthBack", 1.0, (0.0, -0.09, 2.04), (0.205, 0.19, 0.125), segs=12, rings=8, mat=mats["mouth"], col=col)
    make_tapered_tube("Part_Head_Throat", [(0.0, -0.16, 2.03), (0.0, -0.01, 2.02), (0.0, 0.10, 1.98)], [0.135, 0.12, 0.10], 10, mats["mouth"], col)

    # 24 curved upper mascot teeth following the dramatic U-smile arch!
    n_upper = 24
    for i in range(n_upper):
        t = (i / (n_upper - 1)) * 2.0 - 1.0
        ang = t * math.radians(88)
        tx = math.sin(ang) * 0.215
        ty = -0.18 - math.cos(ang) * 0.275
        tz = 2.085 + 0.110 * (t ** 2)
        tlen = 0.040 + 0.008 * ((i % 3) == 1)
        make_cone_tooth(
            f"Part_Head_UpperTooth_{i:02d}",
            (tx, ty, tz),
            (tx * 0.96, ty + 0.006, tz - tlen),
            radius=0.0125, mat=mats["tooth"], col=col, segs=6
        )

    # Clearly visible horror Franken-stitches hugging the sculpted cheek & brow seams!
    make_stitch_seam("Part_Head_Stitch_L", [(-0.24, -0.17, 2.20), (-0.20, -0.34, 2.18), (-0.13, -0.46, 2.17)], mats["stitch"], col, width=0.024, thick=0.0045)
    make_stitch_seam("Part_Head_Stitch_R", [(0.24, -0.17, 2.20), (0.20, -0.34, 2.18), (0.13, -0.46, 2.17)], mats["stitch"], col, width=0.024, thick=0.0045)
    make_stitch_seam("Part_Head_Stitch_EyeR", [(0.16, -0.22, 2.45), (0.21, -0.17, 2.39), (0.24, -0.12, 2.31)], mats["stitch"], col, width=0.022, thick=0.004)
    make_stitch_seam("Part_Head_Stitch_EyeL", [(-0.16, -0.22, 2.45), (-0.21, -0.17, 2.39), (-0.24, -0.12, 2.31)], mats["stitch"], col, width=0.022, thick=0.004)

    # BOTH bulging yellowed unblinking eyeballs (geometry-baked concentric pupil/iris -> Roblox-safe!)
    for side, loc, rad in (
        ("L", (-0.118, -0.248, 2.385), 0.070),
        ("R", (0.118,  -0.246, 2.392), 0.073),
    ):
        make_detailed_eyeball(f"Part_Eye_{side}", loc, rad, mats, col)

    # -------------------------------------------------------------------------
    # 3. SLEEK U-SHAPED LOWER JAW (Wraps smoothly up into smile corners!)
    # -------------------------------------------------------------------------
    jaw_blobs = [
        ("sphere", (0.0,   -0.15, 1.945), (0.215, 0.225, 0.088), (-0.16, 0, 0)),
        ("sphere", (0.0,   -0.30, 1.930), (0.175, 0.160, 0.074), (-0.14, 0, 0)),
        ("capsule", (-0.145, -0.21, 1.95), (-0.205, -0.12, 2.14), 0.070, 0.058),
        ("capsule", (0.145,  -0.21, 1.95), (0.205,  -0.12, 2.14), 0.070, 0.058),
    ]
    jaw_carve = [
        ("sphere", (0.0, -0.23, 2.05), (0.185, 0.25, 0.105), (-0.14, 0, 0)),
    ]
    build_remeshed_organic_part(
        "Part_Jaw_Sculpt", jaw_blobs, col, mats["plush"],
        voxel_size=0.014, smooth_iters=7, decimate_ratio=0.25,
        subtract_blobs=jaw_carve
    )
    make_uv_sphere("Part_Jaw_Tongue", 1.0, (0.0, -0.19, 1.96), (0.160, 0.190, 0.034), rot=(-0.14, 0, 0), segs=10, rings=6, mat=mats["mouth"], col=col)

    n_lower = 22
    for i in range(n_lower):
        t = (i / (n_lower - 1)) * 2.0 - 1.0
        ang = t * math.radians(84)
        tx = math.sin(ang) * 0.184
        ty = -0.17 - math.cos(ang) * 0.238
        tz = 1.972 + 0.082 * (t ** 2)
        tlen = 0.036 + 0.008 * ((i % 3) == 0)
        make_cone_tooth(
            f"Part_Jaw_LowerTooth_{i:02d}",
            (tx, ty, tz),
            (tx * 0.96, ty + 0.006, tz + tlen),
            radius=0.0115, mat=mats["tooth"], col=col, segs=6
        )

    # -------------------------------------------------------------------------
    # 4. ARTICULATED MASCOT ARMS (Visible Dark Joint Gaps!) & BIG CLAWED HANDS
    # -------------------------------------------------------------------------
    for sx, side in ((-1, "Left"), (1, "Right")):
        sh_joint = Vector((sx * 0.30,  0.00, 1.71))
        sh_start = Vector((sx * 0.37,  0.00, 1.69))
        el_end   = Vector((sx * 0.49, -0.02, 1.38))
        el_joint = Vector((sx * 0.51, -0.03, 1.33))
        el_start = Vector((sx * 0.52, -0.04, 1.28))
        wr_end   = Vector((sx * 0.59, -0.10, 1.01))
        wr_joint = Vector((sx * 0.60, -0.11, 0.96))

        # Recessed dark mascot shoulder cylinder/ball joint (CLEARLY visible gap!)
        make_uv_sphere(f"Part_{side}UpperArm_Joint", 0.088, sh_joint, (0.95, 0.88, 0.95), segs=12, rings=8, mat=mats["joint"], col=col)
        ua = build_remeshed_organic_part(
            f"Part_{side}UpperArm_Mesh",
            [("capsule", sh_start, el_end, 0.115, 0.095)],
            col, mats["plush"], voxel_size=0.016, smooth_iters=6, decimate_ratio=0.32
        )
        paint_mask_zones(ua, "RipMask", lambda p, sx=sx: max(0.0, (0.055 - (p - Vector((sx * 0.45, -0.08, 1.56))).length) * 32.0))
        paint_mask_zones(ua, "SpotMask", lambda p, sx=sx: max(0.0, (0.060 - (p - Vector((sx * 0.48, 0.02, 1.60))).length) * 30.0))

        # Recessed dark elbow hinge
        make_uv_sphere(f"Part_{side}LowerArm_Elbow", 0.076, el_joint, (0.92, 0.92, 0.92), segs=12, rings=8, mat=mats["joint"], col=col)
        la = build_remeshed_organic_part(
            f"Part_{side}LowerArm_Mesh",
            [("capsule", el_start, wr_end, 0.098, 0.082)],
            col, mats["plush"], voxel_size=0.015, smooth_iters=6, decimate_ratio=0.32
        )
        paint_mask_zones(la, "RipMask", lambda p, sx=sx: max(0.0, (0.050 - (p - Vector((sx * 0.57, -0.14, 1.15))).length) * 32.0))

        # Wrist hinge + OVERSIZED MEATY MASCOT HAND (25% bigger like reference!)
        make_uv_sphere(f"Part_{side}Hand_Wrist", 0.068, wr_joint, (0.92, 0.90, 0.85), segs=10, rings=8, mat=mats["joint"], col=col)
        palm_c = wr_joint + Vector((sx * 0.04, -0.04, -0.11))
        build_remeshed_organic_part(
            f"Part_{side}Hand_Palm",
            [
                ("sphere", palm_c, (0.118, 0.092, 0.125), (0.18, sx * -0.12, 0)),
                ("sphere", palm_c + Vector((sx * 0.025, -0.025, -0.07)), (0.112, 0.075, 0.075), (0.15, 0, 0)),
            ],
            col, mats["plush"], voxel_size=0.014, smooth_iters=5, decimate_ratio=0.38
        )

        # Big meaty curved plush fingers + sharp claws!
        finger_specs = [
            ("Thumb",  Vector((sx * -0.068, -0.065, -0.035)), Vector((sx * -0.130, -0.115, -0.15)), Vector((sx * -0.095, -0.135, -0.245)), 0.038),
            ("Index",  Vector((sx * 0.018,  -0.072, -0.095)), Vector((sx * 0.012,  -0.110, -0.22)), Vector((sx * -0.042, -0.105, -0.325)), 0.034),
            ("Middle", Vector((sx * 0.068,  -0.012, -0.105)), Vector((sx * 0.072,  -0.035, -0.25)), Vector((sx * 0.008,  -0.048, -0.365)), 0.034),
            ("Ring",   Vector((sx * 0.062,   0.052, -0.095)), Vector((sx * 0.060,   0.038, -0.22)), Vector((sx * 0.002,   0.025, -0.325)), 0.031),
        ]
        for fname, o0, o1, o2, frad in finger_specs:
            p0, p1, p2 = palm_c + o0, palm_c + o1, palm_c + o2
            make_tapered_tube(f"Part_{side}Finger_{fname}_A", [p0, p0.lerp(p1, 0.5), p1], [frad, frad * 0.96, frad * 0.88], 10, mats["plush"], col)
            make_tapered_tube(f"Part_{side}Finger_{fname}_B", [p1, p1.lerp(p2, 0.5), p2], [frad * 0.88, frad * 0.78, frad * 0.60], 10, mats["plush"], col)
            cdir = (p2 - p1).normalized() + Vector((-sx * 0.45, -0.2, -0.25))
            make_cone_tooth(f"Part_{side}Claw_{fname}", p2 - cdir.normalized() * 0.01, p2 + cdir.normalized() * 0.068, frad * 0.58, mats["tooth"], col, segs=7)

    # -------------------------------------------------------------------------
    # 5. CHUNKY ARTICULATED LEGS (Visible Dark Knee Gaps!) & 3-TOED DINO FEET
    # -------------------------------------------------------------------------
    for sx, side in ((-1, "Left"), (1, "Right")):
        hip        = Vector((sx * 0.21,  0.00, 0.95))
        thigh_end  = Vector((sx * 0.24, -0.05, 0.61))
        knee_joint = Vector((sx * 0.24, -0.05, 0.55))
        shin_start = Vector((sx * 0.24, -0.04, 0.49))
        ankle      = Vector((sx * 0.24,  0.01, 0.19))

        make_uv_sphere(f"Part_{side}UpperLeg_Hip", 0.125, hip, (0.95, 0.92, 0.88), segs=12, rings=8, mat=mats["joint"], col=col)
        ul = build_remeshed_organic_part(
            f"Part_{side}UpperLeg_Mesh",
            [("capsule", hip, thigh_end, 0.165, 0.138)],
            col, mats["plush"], voxel_size=0.018, smooth_iters=7, decimate_ratio=0.32
        )
        paint_mask_zones(ul, "RipMask", lambda p, sx=sx: max(0.0, (0.065 - (p - Vector((sx * 0.27, -0.15, 0.77))).length) * 32.0))

        # Clearly visible dark recessed knee hinge!
        make_uv_sphere(f"Part_{side}LowerLeg_Knee", 0.112, knee_joint, (0.95, 0.95, 0.92), segs=12, rings=8, mat=mats["joint"], col=col)
        build_remeshed_organic_part(
            f"Part_{side}LowerLeg_Mesh",
            [("capsule", shin_start, ankle, 0.138, 0.120)],
            col, mats["plush"], voxel_size=0.017, smooth_iters=7, decimate_ratio=0.32
        )

        # Seamless 3-toed mascot dino foot
        foot_blobs = [
            ("sphere", (sx * 0.24, -0.07, 0.095), (0.150, 0.215, 0.095), (0, 0, 0)),
            ("sphere", (sx * 0.24,  0.00, 0.150), (0.118, 0.118, 0.082), (0, 0, 0)),
            ("sphere", (sx * 0.24 - 0.092, -0.260, 0.070), (0.055, 0.098, 0.060), (0, 0, 0.12)),
            ("sphere", (sx * 0.24,         -0.292, 0.072), (0.058, 0.108, 0.062), (0, 0, 0)),
            ("sphere", (sx * 0.24 + 0.092, -0.260, 0.070), (0.055, 0.098, 0.060), (0, 0, -0.12)),
        ]
        foot = build_remeshed_organic_part(
            f"Part_{side}Foot_Main", foot_blobs, col, mats["plush"],
            voxel_size=0.014, smooth_iters=6, decimate_ratio=0.30
        )
        for v in foot.data.vertices:
            if v.co.z < 0.002:
                v.co.z = 0.002
        foot.data.update()

        for t_idx, (tx_off, ty_off) in enumerate(((-0.092, -0.320), (0.0, -0.355), (0.092, -0.320))):
            cbase = Vector((sx * 0.24 + tx_off, ty_off, 0.060))
            make_cone_tooth(
                f"Part_{side}Foot_Claw_{t_idx}",
                cbase, cbase + Vector((0, -0.070, -0.028)),
                radius=0.034, mat=mats["tooth"], col=col, segs=8
            )

    # -------------------------------------------------------------------------
    # 6. SCULPTED SPOTTED TAIL (Sweeps behind to +X)
    # -------------------------------------------------------------------------
    tail_pts = [
        (0.00, 0.18, 0.96),
        (0.14, 0.44, 0.72),
        (0.36, 0.70, 0.46),
        (0.62, 0.92, 0.26),
        (0.92, 1.04, 0.14),
        (1.22, 1.02, 0.10),
    ]
    tail_rads = [0.23, 0.185, 0.15, 0.112, 0.072, 0.030]
    tail_blobs = [("capsule", tail_pts[i], tail_pts[i + 1], tail_rads[i], tail_rads[i + 1]) for i in range(len(tail_pts) - 1)]
    tail = build_remeshed_organic_part(
        "Part_Tail_Main", tail_blobs, col, mats["tail"],
        voxel_size=0.018, smooth_iters=8, decimate_ratio=0.28
    )
    tail_spots = [
        (Vector((0.26, 0.65, 0.56)), 0.085),
        (Vector((0.46, 0.95, 0.34)), 0.080),
        (Vector((0.68, 1.18, 0.20)), 0.070),
        (Vector((0.02, 0.55, 0.64)), 0.080),
    ]
    def tail_green_fn(p):
        sp = max((max(0.0, (r - (p - c).length) * 28.0) for c, r in tail_spots), default=0.0)
        under = 1.0 if (p.z < 0.18 or (p.y < 0.75 and p.z < 0.60 - (p.y - 0.2) * 0.72)) else 0.0
        return max(sp, under * 0.85)
    paint_mask_zones(tail, "BellyMask", tail_green_fn)

    # -------------------------------------------------------------------------
    # 7. 5 RETRACTABLE FLESHY THROAT TENTACLES
    # -------------------------------------------------------------------------
    tentacle_roots = [
        (0.0,   -0.06, 2.02,  0.00,  0.00),
        (-0.055,-0.06, 2.04, -0.15,  0.06),
        (0.055, -0.06, 2.04,  0.15,  0.06),
        (-0.048,-0.06, 1.98, -0.12, -0.08),
        (0.048, -0.06, 1.98,  0.12, -0.08),
    ]
    for t_idx, (rx, ry, rz, sx_s, sz_s) in enumerate(tentacle_roots, start=1):
        pts, rads = [], []
        for k in range(11):
            f = k / 10.0
            pts.append((
                rx + sx_s * f * 1.3 + 0.025 * math.sin(f * math.pi * 2.0 + t_idx),
                ry - f * 1.25,
                rz + sz_s * f * 1.0 - 0.07 * (f ** 2),
            ))
            rads.append(0.028 * (1.0 - 0.82 * f) + 0.004)
        make_tapered_tube(f"Part_Tentacle_{t_idx}", pts, rads, 8, mats["tentacle"], col, bump_bulge=0.14)

    total_verts = sum(len(o.data.vertices) for o in col.objects if o.type == 'MESH')
    total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if o.type == 'MESH')
    return {"parts": len(col.objects), "verts": total_verts, "tris": total_tris}


result = build_sculpted_mascot()
