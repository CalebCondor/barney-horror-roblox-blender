import bpy
import os

# =============================================================================
# 04_render_and_export.py
# 1. Renders 4 iconic showcase poses to visually inspect deformations & silhouettes.
# 2. Saves PurpleDinoMascot.blend (packed & clean).
# 3. Exports PurpleDinoMascot_RobloxR15.fbx (with all 9 NLA animations baked,
#    add_leaf_bones=False, Y-forward/-Z-up Roblox-friendly orientation & scale).
# =============================================================================

BASE_DIR = "/Users/calebcondor/Documents/web/piratas/pirataas-animacion/roblox-dino-horror"
RENDER_DIR = os.path.join(BASE_DIR, "renders")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(EXPORT_DIR, exist_ok=True)


def set_active_action(arm, action_name, frame):
    act = bpy.data.actions[action_name]
    arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots) > 0:
        arm.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def run_render_and_export():
    arm = bpy.data.objects["PurpleDino_Rig"]
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    scene = bpy.context.scene
    scene.render.resolution_x = 768
    scene.render.resolution_y = 960
    scene.eevee.taa_render_samples = 24

    # 1. Render 4 key horror showcase poses
    shots = [
        ("pose_01_idle_twitch.png",     "01_Idle_Uncanny",           49),
        ("pose_06_tentacle_grab.png",   "06_Ability_TentacleGrab",   26),
        ("pose_08_friendly_statue.png", "08_Fakeout_FriendlyStatue", 20),
        ("pose_04_stalk_crawl.png",     "04_Stalk_Crawl",            13),
    ]
    rendered = []
    for fname, act_name, frame in shots:
        set_active_action(arm, act_name, frame)
        out_path = os.path.join(RENDER_DIR, fname)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered.append(out_path)

    # Restore Idle frame 1 as default active action
    set_active_action(arm, "01_Idle_Uncanny", 1)

    # 2. Save .blend file
    blend_path = os.path.join(EXPORT_DIR, "PurpleDinoMascot.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # 3. Export Roblox R15-ready FBX (armature + Head & Body skinned meshes ONLY!)
    for o in bpy.data.objects:
        o.select_set(False)
    arm.select_set(True)
    for m in meshes:
        m.select_set(True)

    fbx_path = os.path.join(EXPORT_DIR, "PurpleDinoMascot_RobloxR15.fbx")
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == 'WINDOW'), area.regions[0])

    sel_list = [arm] + meshes
    with bpy.context.temp_override(
        window=win, area=area, region=region,
        active_object=arm, object=arm,
        selected_objects=sel_list,
        selected_editable_objects=sel_list,
    ):
        bpy.ops.export_scene.fbx(
            filepath=fbx_path,
            use_selection=True,
            object_types={'ARMATURE', 'MESH'},
            global_scale=1.0,
            apply_unit_scale=True,
            apply_scale_options='FBX_SCALE_ALL',
            axis_forward='-Z',
            axis_up='Y',
            use_mesh_modifiers=True,
            mesh_smooth_type='FACE',
            add_leaf_bones=False,
            primary_bone_axis='Y',
            secondary_bone_axis='X',
            armature_nodetype='NULL',
            bake_anim=True,
            bake_anim_use_all_bones=True,
            bake_anim_use_nla_strips=False,
            bake_anim_use_all_actions=True,
            bake_anim_force_startend_keying=True,
            bake_anim_step=1.0,
            bake_anim_simplify_factor=0.5,
            path_mode='COPY',
            embed_textures=True,
        )

    return {
        "rendered": rendered,
        "blend_path": blend_path,
        "blend_size_kb": round(os.path.getsize(blend_path) / 1024, 1),
        "fbx_path": fbx_path,
        "fbx_size_kb": round(os.path.getsize(fbx_path) / 1024, 1),
    }


result = run_render_and_export()
