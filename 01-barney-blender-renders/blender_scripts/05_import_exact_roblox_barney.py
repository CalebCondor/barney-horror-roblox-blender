"""
05_import_exact_roblox_barney.py
Reconstructs the EXACT 3D Barney from Roblox Studio ("Barney (beta)") in Blender 5.3:
- All 15 exact MeshParts (38,400 verts, 44,425 tris) with exact UVs & relative CFrames
- All 15 ColorMap + 15 RoughnessMap PBR textures packed directly into the .blend file
- Exact R15 + 31-bone Roblox rig + custom Jaw_Lower + 6 organic articulated throat tentacles
- 6 horror animations matching the Roblox world (Rest, Idle Twitch, Chase Roar,
  Devour Tentacle Jumpscare, Friendly Statue, Belly Hug Kill)
"""

import os
import json
import math
import struct
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

RAW_DIR = "/Users/calebcondor/Library/Application Support/orca/agy-sessions/e40d009fe732ee2c53871657e7c33fe6/brain/2b67dab7-549b-4134-8edc-b8c5b17fb901/scratch/roblox_barney_raw"
OUT_BLEND = "/Users/calebcondor/Library/Application Support/orca/chat-scratch/e40d009fe732ee2c53871657e7c33fe6/barney-horror-roblox-blender/01-barney-blender-renders/exports/Barney_RobloxExact.blend"
OUT_FBX = "/Users/calebcondor/Library/Application Support/orca/chat-scratch/e40d009fe732ee2c53871657e7c33fe6/barney-horror-roblox-blender/01-barney-blender-renders/exports/Barney_RobloxExact_Rigged.fbx"
RENDER_DIR = "/Users/calebcondor/Library/Application Support/orca/chat-scratch/e40d009fe732ee2c53871657e7c33fe6/barney-horror-roblox-blender/01-barney-blender-renders/renders"

STUD_TO_M = 0.28  # 14.3 studs -> ~4.00 m tall giant horror mascot


def rbx_to_blender(rx: float, ry: float, rz: float, z_offset: float = 0.0) -> Vector:
    """Right-handed (det=+1) conversion: Roblox Y-up/-Z-fwd -> Blender Z-up/-Y-fwd."""
    return Vector((-rx * STUD_TO_M, rz * STUD_TO_M, ry * STUD_TO_M + z_offset))


def cf_apply(cf, x: float, y: float, z: float):
    px, py, pz, r00, r01, r02, r10, r11, r12, r20, r21, r22 = cf
    rx = r00 * x + r01 * y + r02 * z + px
    ry = r10 * x + r11 * y + r12 * z + py
    rz = r20 * x + r21 * y + r22 * z + pz
    return rx, ry, rz


def clear_scene():
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = 30
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1280
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def build_pbr_material(part_name: str, color_path: str, rough_path: str):
    mat = bpy.data.materials.new(name=f"Mat_RobloxBarney_{part_name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.35
    if "Sheen Roughness" in bsdf.inputs:
        bsdf.inputs["Sheen Roughness"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if color_path and os.path.exists(color_path):
        img_c = bpy.data.images.load(color_path, check_existing=True)
        img_c.pack()
        tex_c = nt.nodes.new("ShaderNodeTexImage")
        tex_c.image = img_c
        tex_c.location = (-360, 220)
        nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])

        # Subtle micro-bump from ColorMap luminance for plush fur texture
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (-40, -240)
        bump.inputs["Strength"].default_value = 0.14
        bump.inputs["Distance"].default_value = 0.008
        nt.links.new(tex_c.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if rough_path and os.path.exists(rough_path):
        img_r = bpy.data.images.load(rough_path, check_existing=True)
        img_r.colorspace_settings.name = "Non-Color"
        img_r.pack()
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.image = img_r
        tex_r.location = (-360, -80)
        nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])

    return mat


def build_tentacle_material():
    mat = bpy.data.materials.new(name="Mat_Barney_ThroatTentacle")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (450, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (150, 0)
    bsdf.inputs["Base Color"].default_value = (0.045, 0.008, 0.065, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.25

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 6.0
    noise.location = (-300, -180)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.012
    bump.location = (-60, -180)
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def main():
    clear_scene()

    with open(os.path.join(RAW_DIR, "manifest.json"), "r") as f:
        manifest = json.load(f)

    col_barney = bpy.data.collections.new("Barney_RobloxExact")
    bpy.context.scene.collection.children.link(col_barney)

    # Pass 1: find lowest Z across all 15 parts so feet sit cleanly on Z = 0
    min_z_raw = 1e9
    part_payloads = {}
    for p in manifest["parts"]:
        with open(p["binPath"], "rb") as bf:
            n_verts, n_uvs, n_tris = struct.unpack("<III", bf.read(12))
            v_floats = struct.unpack(f"<{n_verts * 3}f", bf.read(n_verts * 12))
            uv_floats = struct.unpack(f"<{n_uvs * 2}f", bf.read(n_uvs * 8))
            f_idxs = struct.unpack(f"<{n_tris * 3}I", bf.read(n_tris * 12))
            fuv_idxs = struct.unpack(f"<{n_tris * 3}I", bf.read(n_tris * 12))

        sx = p["Size"][0] / p["MeshSize"][0]
        sy = p["Size"][1] / p["MeshSize"][1]
        sz = p["Size"][2] / p["MeshSize"][2]
        cf = p["relCF"]

        pts = []
        for i in range(n_verts):
            lx = v_floats[i * 3] * sx
            ly = v_floats[i * 3 + 1] * sy
            lz = v_floats[i * 3 + 2] * sz
            rx, ry, rz = cf_apply(cf, lx, ly, lz)
            bv = rbx_to_blender(rx, ry, rz, 0.0)
            pts.append(bv)
            if bv.z < min_z_raw:
                min_z_raw = bv.z

        part_payloads[p["Name"]] = {
            "meta": p,
            "pts": pts,
            "uv_floats": uv_floats,
            "f_idxs": f_idxs,
            "fuv_idxs": fuv_idxs,
            "n_tris": n_tris,
        }

    z_offset = -min_z_raw

    # Pass 2: create all 15 exact MeshPart objects with PBR materials & smooth shading
    mesh_objs = {}
    part_bounds = {}
    for name, pd in part_payloads.items():
        p = pd["meta"]
        pts = [Vector((v.x, v.y, v.z + z_offset)) for v in pd["pts"]]
        uv_floats = pd["uv_floats"]
        f_idxs = pd["f_idxs"]
        fuv_idxs = pd["fuv_idxs"]
        n_tris = pd["n_tris"]

        mesh = bpy.data.meshes.new(name=f"RobloxBarney_{name}")
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")

        bm_verts = [bm.verts.new(v) for v in pts]
        bm.verts.ensure_lookup_table()

        for t in range(n_tris):
            i0 = f_idxs[t * 3]
            i1 = f_idxs[t * 3 + 1]
            i2 = f_idxs[t * 3 + 2]
            if i0 == i1 or i1 == i2 or i0 == i2:
                continue
            try:
                face = bm.faces.new((bm_verts[i0], bm_verts[i1], bm_verts[i2]))
                face.smooth = True
                u0 = fuv_idxs[t * 3]
                u1 = fuv_idxs[t * 3 + 1]
                u2 = fuv_idxs[t * 3 + 2]
                for lp, ui in zip(face.loops, (u0, u1, u2)):
                    # Flip V: Roblox UV (0,0)=top-left, Blender (0,0)=bottom-left
                    lp[uv_layer].uv = (uv_floats[ui * 2], 1.0 - uv_floats[ui * 2 + 1])
            except ValueError:
                pass

        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new(name=name, object_data=mesh)
        col_barney.objects.link(obj)

        mat = build_pbr_material(name, p["colorPath"], p["roughPath"])
        obj.data.materials.append(mat)
        mesh_objs[name] = obj

        xs = [v.x for v in pts]
        ys = [v.y for v in pts]
        zs = [v.z for v in pts]
        part_bounds[name] = {
            "min": Vector((min(xs), min(ys), min(zs))),
            "max": Vector((max(xs), max(ys), max(zs))),
            "center": Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5)),
        }

    # Build lookup maps for Roblox RigAttachments & Bones in Blender space
    att_pos = {}
    for a in manifest["attachments"]:
        cf = a["relCF"]
        att_pos[a["Name"]] = rbx_to_blender(cf[0], cf[1], cf[2], z_offset)

    bone_pos = {}
    bone_parent_map = {}
    for b in manifest["bones"]:
        cf = b["relCF"]
        bone_pos[b["Name"]] = rbx_to_blender(cf[0], cf[1], cf[2], z_offset)
        bone_parent_map[b["Name"]] = (b["Parent"], b["ParentClass"])

    # =========================================================================
    # Pass 3: Build Exact Roblox R15 + 31 Bones + Horror Jaw & 6 Tentacles Rig
    # =========================================================================
    arm_data = bpy.data.armatures.new("BarneyRoblox_Armature")
    arm_obj = bpy.data.objects.new("BarneyRoblox_Armature", arm_data)
    col_barney.objects.link(arm_obj)
    arm_obj.show_in_front = False

    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)
    with bpy.context.temp_override(object=arm_obj, active_object=arm_obj, selected_objects=[arm_obj]):
        bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(bname: str, head: Vector, tail: Vector, parent_name: str = None, use_connect: bool = False):
        b = eb.new(bname)
        b.head = head
        if (tail - head).length < 0.02:
            tail = head + Vector((0.0, 0.0, 0.08))
        b.tail = tail
        if parent_name and parent_name in eb:
            b.parent = eb[parent_name]
            b.use_connect = use_connect
        return b

    root_pos = att_pos.get("RootRigAttachment", Vector((0, 0, z_offset)))
    waist_pos = att_pos.get("WaistRigAttachment", part_bounds["LowerTorso"]["max"] * Vector((0, 0, 1)))
    neck_pos = att_pos.get("NeckRigAttachment", part_bounds["Head"]["min"])
    head_c = part_bounds["Head"]["center"]
    head_top = Vector((head_c.x, head_c.y, part_bounds["Head"]["max"].z))

    # Core R15 Spine & Head
    add_bone("HumanoidRootPart", Vector((0, 0, 0)), root_pos)
    add_bone("LowerTorso", root_pos, waist_pos, "HumanoidRootPart")
    add_bone("UpperTorso", waist_pos, neck_pos, "LowerTorso")
    add_bone("Head", neck_pos, head_top, "UpperTorso")

    # Custom Horror Jaw_Lower bone inside Head's lower chin/mouth
    hb_min = part_bounds["Head"]["min"]
    hb_max = part_bounds["Head"]["max"]
    jaw_pivot = Vector((head_c.x, head_c.y + 0.10, hb_min.z + (hb_max.z - hb_min.z) * 0.25))
    jaw_tip = Vector((head_c.x, hb_min.y - 0.05, hb_min.z + (hb_max.z - hb_min.z) * 0.14))
    add_bone("Jaw_Lower", jaw_pivot, jaw_tip, "Head")

    # Limbs using exact Roblox RigAttachments
    for side in ("Left", "Right"):
        sh = att_pos.get(f"{side}ShoulderRigAttachment", part_bounds[f"{side}UpperArm"]["center"])
        el = att_pos.get(f"{side}ElbowRigAttachment", part_bounds[f"{side}LowerArm"]["center"])
        wr = att_pos.get(f"{side}WristRigAttachment", part_bounds[f"{side}Hand"]["center"])
        hand_tip = part_bounds[f"{side}Hand"]["center"] + (part_bounds[f"{side}Hand"]["center"] - wr).normalized() * 0.42
        add_bone(f"{side}UpperArm", sh, el, "UpperTorso")
        add_bone(f"{side}LowerArm", el, wr, f"{side}UpperArm")
        add_bone(f"{side}Hand", wr, hand_tip, f"{side}LowerArm")

        hip = att_pos.get(f"{side}HipRigAttachment", part_bounds[f"{side}UpperLeg"]["center"])
        knee = att_pos.get(f"{side}KneeRigAttachment", part_bounds[f"{side}LowerLeg"]["center"])
        ankle = att_pos.get(f"{side}AnkleRigAttachment", part_bounds[f"{side}Foot"]["center"])
        toe = bone_pos.get(f"{side}ToeBase", Vector((ankle.x, part_bounds[f"{side}Foot"]["min"].y, 0.05)))
        add_bone(f"{side}UpperLeg", hip, knee, "LowerTorso")
        add_bone(f"{side}LowerLeg", knee, ankle, f"{side}UpperLeg")
        add_bone(f"{side}Foot", ankle, toe, f"{side}LowerLeg")

        # Add exact Roblox finger bones (Thumb, Index, Middle, Ring x 3 segments)
        for finger in ("Thumb", "Index", "Middle", "Ring"):
            b1 = f"{side}Hand{finger}1"
            b2 = f"{side}Hand{finger}2"
            b3 = f"{side}Hand{finger}3"
            if b1 in bone_pos and b2 in bone_pos and b3 in bone_pos:
                p1, p2, p3 = bone_pos[b1], bone_pos[b2], bone_pos[b3]
                tip_dir = (p3 - p2).normalized() * 0.12
                add_bone(b1, p1, p2, f"{side}Hand")
                add_bone(b2, p2, p3, b1)
                add_bone(b3, p3, p3 + tip_dir, b2)

    # Add 6 Organic Articulated Throat Tentacles (matching Roblox DinoHorrorAI's 6 Bézier tentacles)
    throat_center = Vector((head_c.x, head_c.y - 0.18, hb_min.z + (hb_max.z - hb_min.z) * 0.22))
    tentacle_configs = [
        # (name, offset_from_throat, dir_vec, length)
        ("Tentacle_1", Vector((-0.14, -0.02, 0.04)), Vector((-0.28, -1.0, 0.16)), 2.35),
        ("Tentacle_2", Vector((0.14, -0.02, 0.04)), Vector((0.28, -1.0, 0.16)), 2.35),
        ("Tentacle_3", Vector((-0.22, -0.04, -0.04)), Vector((-0.46, -1.0, -0.08)), 2.15),
        ("Tentacle_4", Vector((0.22, -0.04, -0.04)), Vector((0.46, -1.0, -0.08)), 2.15),
        ("Tentacle_5", Vector((-0.10, -0.04, -0.10)), Vector((-0.18, -1.0, -0.26)), 2.00),
        ("Tentacle_6", Vector((0.10, -0.04, -0.10)), Vector((0.18, -1.0, -0.26)), 2.00),
    ]
    tentacle_segs = 6
    tentacle_bone_chains = {}
    for tname, off, dvec, length in tentacle_configs:
        dn = dvec.normalized()
        seg_len = length / tentacle_segs
        prev = "Head"
        chain = []
        base = throat_center + off
        for s in range(tentacle_segs):
            h = base + dn * (s * seg_len)
            t = base + dn * ((s + 1) * seg_len)
            bn = f"{tname}_Seg{s+1}"
            add_bone(bn, h, t, prev, use_connect=(s > 0))
            chain.append(bn)
            prev = bn
        tentacle_bone_chains[tname] = (base, dn, length, chain)

    with bpy.context.temp_override(object=arm_obj, active_object=arm_obj, selected_objects=[arm_obj]):
        bpy.ops.object.mode_set(mode="OBJECT")

    # =========================================================================
    # Pass 4: Bind all 15 Roblox MeshParts to the Armature (exact R15 + Jaw)
    # =========================================================================
    for name, obj in mesh_objs.items():
        obj.parent = arm_obj
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

        vg_main = obj.vertex_groups.new(name=name)
        all_vidxs = [v.index for v in obj.data.vertices]
        vg_main.add(all_vidxs, 1.0, "REPLACE")

        # Soft lower-jaw weight mask on Head (strictly below upper teeth line!)
        if name == "Head":
            vg_jaw = obj.vertex_groups.new(name="Jaw_Lower")
            z_cut = hb_min.z + (hb_max.z - hb_min.z) * 0.24
            y_front = head_c.y + 0.04
            for v in obj.data.vertices:
                co = v.co
                if co.y < y_front and co.z < z_cut:
                    w_z = min(1.0, max(0.0, (z_cut - co.z) / ((hb_max.z - hb_min.z) * 0.12)))
                    w_y = min(1.0, max(0.0, (y_front - co.y) / 0.35))
                    w = w_z * w_y
                    if w > 0.02:
                        vg_jaw.add([v.index], w, "REPLACE")
                        vg_main.add([v.index], max(0.0, 1.0 - w), "REPLACE")

    # =========================================================================
    # Pass 5: Build the 6 Organic Slimy Throat Tentacle Meshes & Skin Them
    # =========================================================================
    mat_tent = build_tentacle_material()
    tent_objs = []
    for tname, (base, dn, length, chain) in tentacle_bone_chains.items():
        mesh_t = bpy.data.meshes.new(name=f"RobloxBarney_{tname}")
        bm = bmesh.new()
        rings = 24
        sides = 12
        # Build orthonormal frame around dn
        up_ref = Vector((0, 0, 1)) if abs(dn.z) < 0.9 else Vector((1, 0, 0))
        tangent_u = dn.cross(up_ref).normalized()
        tangent_v = dn.cross(tangent_u).normalized()

        ring_verts = []
        for r in range(rings + 1):
            frac = r / rings
            # Organic taper + subtle fleshy nodules
            rad = (0.095 * (1.0 - 0.78 * frac) + 0.008 * math.sin(frac * 28.0))
            if r == rings:
                rad = 0.006
            # Slight natural S-curve wave
            sway = (
                tangent_u * (math.sin(frac * math.pi * 2.2) * 0.09 * frac)
                + tangent_v * (math.cos(frac * math.pi * 1.7) * 0.06 * frac)
            )
            center = base + dn * (frac * length) + sway
            rv = []
            for s in range(sides):
                ang = (s / sides) * math.pi * 2.0
                pt = center + (tangent_u * math.cos(ang) + tangent_v * math.sin(ang)) * rad
                rv.append(bm.verts.new(pt))
            ring_verts.append(rv)

        for r in range(rings):
            for s in range(sides):
                sn = (s + 1) % sides
                f = bm.faces.new((ring_verts[r][s], ring_verts[r][sn], ring_verts[r + 1][sn], ring_verts[r + 1][s]))
                f.smooth = True

        # Cap tip
        bm.faces.new(ring_verts[-1]).smooth = True
        bm.normal_update()
        bm.to_mesh(mesh_t)
        bm.free()

        tobj = bpy.data.objects.new(name=tname, object_data=mesh_t)
        col_barney.objects.link(tobj)
        tobj.data.materials.append(mat_tent)
        tobj.parent = arm_obj
        mod = tobj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

        # Smooth segment skinning along bone chain
        vgs = [tobj.vertex_groups.new(name=bn) for bn in chain]
        for v in tobj.data.vertices:
            proj = (v.co - base).dot(dn)
            t_param = max(0.0, min(0.999, proj / length)) * len(chain)
            idx = int(t_param)
            frac = t_param - idx
            if idx < len(chain) - 1:
                vgs[idx].add([v.index], 1.0 - frac, "REPLACE")
                vgs[idx + 1].add([v.index], frac, "REPLACE")
            else:
                vgs[-1].add([v.index], 1.0, "REPLACE")
        tent_objs.append(tobj)

    # =========================================================================
    # Pass 6: Create 6 Horror Actions (Matching the Roblox World!)
    # =========================================================================
    bpy.context.view_layer.objects.active = arm_obj
    with bpy.context.temp_override(object=arm_obj, active_object=arm_obj, selected_objects=[arm_obj]):
        bpy.ops.object.mode_set(mode="POSE")
    pb = arm_obj.pose.bones
    for b in pb:
        b.rotation_mode = "XYZ"

    def reset_pose():
        for b in pb:
            b.location = (0, 0, 0)
            b.rotation_euler = (0, 0, 0)
            b.scale = (1, 1, 1)

    def retract_tentacles():
        for tname, (_, _, _, chain) in tentacle_bone_chains.items():
            # Hide retracted tentacles cleanly inside the throat
            pb[chain[0]].scale = (0.04, 0.04, 0.04)

    def extend_tentacles(curl_deg=26.0, spread=1.0):
        for idx_t, (tname, (_, _, _, chain)) in enumerate(tentacle_bone_chains.items()):
            pb[chain[0]].scale = (1.0, 1.0, 1.0)
            sign = -1.0 if idx_t % 2 == 0 else 1.0
            for s, bn in enumerate(chain):
                b = pb[bn]
                wave = math.sin(s * 1.15 + idx_t * 0.9) * math.radians(curl_deg) * spread
                pitch = math.radians(-10.0 + s * 6.0) * (1.0 if idx_t < 2 else -0.6)
                b.rotation_euler = (pitch, wave * 0.4, wave * sign)

    def key_all(frame: int):
        for b in pb:
            b.keyframe_insert(data_path="location", frame=frame)
            b.keyframe_insert(data_path="rotation_euler", frame=frame)
            b.keyframe_insert(data_path="scale", frame=frame)

    def make_action(aname: str):
        act = bpy.data.actions.new(name=aname)
        if not arm_obj.animation_data:
            arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        return act

    # Action 0: Exact Roblox Neutral Rest (tentacles retracted)
    make_action("00_Roblox_Rest")
    reset_pose()
    retract_tentacles()
    key_all(1)
    key_all(30)

    # Action 1: Horror Idle + Violent Head Twitch
    make_action("01_Horror_Idle_Twitch")
    for f, head_z, head_x, breath in [(1, 0, 4, 0.0), (24, -6, 6, 0.03), (30, 38, 12, 0.04), (36, 42, 14, 0.03), (55, 8, 5, 0.0), (75, 0, 4, 0.0)]:
        reset_pose()
        retract_tentacles()
        pb["UpperTorso"].scale = (1.0 + breath, 1.0 + breath * 1.3, 1.0)
        pb["Head"].rotation_euler = (math.radians(head_x), math.radians(head_z * 0.65), math.radians(head_z * 0.4))
        pb["LeftUpperArm"].rotation_euler = (math.radians(10), 0, math.radians(-8))
        pb["RightUpperArm"].rotation_euler = (math.radians(10), 0, math.radians(8))
        pb["LeftLowerArm"].rotation_euler = (math.radians(-18), 0, 0)
        pb["RightLowerArm"].rotation_euler = (math.radians(-18), 0, 0)
        key_all(f)

    # Action 2: Chase Sprint + Roar
    make_action("02_Chase_Sprint_Roar")
    for f, stride in [(1, 1.0), (12, -1.0), (24, 1.0)]:
        reset_pose()
        retract_tentacles()
        pb["LowerTorso"].rotation_euler = (math.radians(22), 0, math.radians(stride * 7))
        pb["UpperTorso"].rotation_euler = (math.radians(16), 0, math.radians(-stride * 10))
        pb["Head"].rotation_euler = (math.radians(-24), math.radians(stride * 8), 0)
        pb["Jaw_Lower"].rotation_euler = (math.radians(32), 0, 0)
        pb["LeftUpperArm"].rotation_euler = (math.radians(-58 + stride * 20), 0, math.radians(-18))
        pb["RightUpperArm"].rotation_euler = (math.radians(-58 - stride * 20), 0, math.radians(18))
        pb["LeftLowerArm"].rotation_euler = (math.radians(-35), 0, 0)
        pb["RightLowerArm"].rotation_euler = (math.radians(-35), 0, 0)
        pb["LeftUpperLeg"].rotation_euler = (math.radians(stride * 34), 0, 0)
        pb["RightUpperLeg"].rotation_euler = (math.radians(-stride * 34), 0, 0)
        pb["LeftLowerLeg"].rotation_euler = (math.radians(max(0, -stride * 38)), 0, 0)
        pb["RightLowerLeg"].rotation_euler = (math.radians(max(0, stride * 38)), 0, 0)
        key_all(f)

    # Action 3: Devour & Tentacle Jumpscare (6 tentacles erupting forward!)
    act_devour = make_action("03_Devour_Tentacle_Jumpscare")
    reset_pose()
    retract_tentacles()
    key_all(1)
    # Peak jumpscare frame 20
    reset_pose()
    pb["LowerTorso"].rotation_euler = (math.radians(10), 0, 0)
    pb["UpperTorso"].rotation_euler = (math.radians(12), 0, 0)
    pb["Head"].rotation_euler = (math.radians(-10), math.radians(6), math.radians(-4))
    pb["Jaw_Lower"].rotation_euler = (math.radians(38), 0, 0)
    pb["LeftUpperArm"].rotation_euler = (math.radians(-58), math.radians(16), math.radians(-22))
    pb["RightUpperArm"].rotation_euler = (math.radians(-58), math.radians(-16), math.radians(22))
    pb["LeftLowerArm"].rotation_euler = (math.radians(-28), 0, math.radians(14))
    pb["RightLowerArm"].rotation_euler = (math.radians(-28), 0, math.radians(-14))
    extend_tentacles(curl_deg=16.0, spread=1.05)
    key_all(20)
    extend_tentacles(curl_deg=24.0, spread=1.2)
    pb["Head"].rotation_euler = (math.radians(-12), math.radians(-7), math.radians(5))
    pb["Jaw_Lower"].rotation_euler = (math.radians(46), 0, 0)
    key_all(36)

    # Action 4: Friendly Statue Fake-out Wave
    make_action("04_Friendly_Statue")
    reset_pose()
    retract_tentacles()
    pb["Head"].rotation_euler = (math.radians(4), math.radians(16), math.radians(10))
    pb["RightUpperArm"].rotation_euler = (math.radians(-128), 0, math.radians(32))
    pb["RightLowerArm"].rotation_euler = (math.radians(-26), 0, math.radians(-18))
    pb["LeftUpperArm"].rotation_euler = (math.radians(12), 0, math.radians(-18))
    key_all(1)
    pb["RightLowerArm"].rotation_euler = (math.radians(-26), 0, math.radians(16))
    key_all(20)

    # Action 5: Belly Hug Kill (Abrazo Triturador)
    make_action("05_Belly_Hug_Kill")
    reset_pose()
    retract_tentacles()
    pb["UpperTorso"].rotation_euler = (math.radians(12), 0, 0)
    pb["Head"].rotation_euler = (math.radians(16), math.radians(-12), math.radians(8))
    pb["Jaw_Lower"].rotation_euler = (math.radians(24), 0, 0)
    pb["LeftUpperArm"].rotation_euler = (math.radians(-52), math.radians(25), math.radians(-42))
    pb["RightUpperArm"].rotation_euler = (math.radians(-52), math.radians(-25), math.radians(42))
    pb["LeftLowerArm"].rotation_euler = (math.radians(-48), 0, math.radians(26))
    pb["RightLowerArm"].rotation_euler = (math.radians(-48), 0, math.radians(-26))
    key_all(1)
    key_all(24)

    with bpy.context.temp_override(object=arm_obj, active_object=arm_obj, selected_objects=[arm_obj]):
        bpy.ops.object.mode_set(mode="OBJECT")

    # =========================================================================
    # Pass 7: Studio Horror Lighting, Dark Floor & Camera
    # =========================================================================
    # Dark wet studio floor (pure bmesh, zero context dependency)
    floor_mesh = bpy.data.meshes.new("HorrorFloor_Mesh")
    bm_f = bmesh.new()
    bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=12.0)
    bm_f.to_mesh(floor_mesh)
    bm_f.free()
    floor = bpy.data.objects.new("HorrorFloor", floor_mesh)
    bpy.context.scene.collection.objects.link(floor)
    mat_floor = bpy.data.materials.new("Mat_HorrorFloor")
    mat_floor.use_nodes = True
    f_bsdf = mat_floor.node_tree.nodes["Principled BSDF"]
    f_bsdf.inputs["Base Color"].default_value = (0.018, 0.022, 0.024, 1.0)
    f_bsdf.inputs["Roughness"].default_value = 0.28
    floor.data.materials.append(mat_floor)

    # Dark foggy world
    world = bpy.data.worlds.new("HorrorWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.015, 0.020, 0.024, 1.0)
    bg.inputs["Strength"].default_value = 0.35

    # Dramatic 3-point horror lighting (Overhead Key + Cold Rim + Warm Ground Bounce)
    def add_light(lname, ltype, loc, rot_deg, energy, color, size=1.5):
        ld = bpy.data.lights.new(name=lname, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.size = size
        elif ltype == "SPOT":
            ld.spot_size = math.radians(52)
            ld.spot_blend = 0.45
            ld.shadow_soft_size = 0.35
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.scene.collection.objects.link(lo)
        return lo

    add_light("Key_HorrorSpot", "SPOT", (1.2, -4.5, 6.2), (38, 0, 14), 1400.0, (0.95, 0.98, 1.0))
    add_light("Fill_ColdFront", "AREA", (-2.6, -4.2, 2.8), (74, 0, -32), 260.0, (0.72, 0.86, 0.95), size=2.4)
    add_light("Rim_PurpleBack", "AREA", (2.8, 3.6, 4.4), (118, 0, 142), 520.0, (0.85, 0.55, 1.0), size=2.0)
    add_light("Rim_WarmSide", "AREA", (-3.2, 2.0, 2.2), (96, 0, -120), 220.0, (1.0, 0.65, 0.38), size=1.8)

    cam_data = bpy.data.cameras.new("RenderCam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    def aim_camera(loc, target, lens=45.0):
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # Measure total height
    max_z = max(b["max"].z for b in part_bounds.values())
    head_center = part_bounds["Head"]["center"]

    # Render 4 dramatic showcase shots!
    os.makedirs(RENDER_DIR, exist_ok=True)
    renders = []

    # 1. Exact Roblox Neutral Full Body (Full head-to-toe 3/4 Hero Shot)
    arm_obj.animation_data.action = bpy.data.actions["00_Roblox_Rest"]
    bpy.context.scene.frame_set(1)
    aim_camera((-2.2, -9.2, max_z * 0.50), (0.0, 0.0, max_z * 0.49), lens=40.0)
    p1 = os.path.join(RENDER_DIR, "roblox_exact_full.png")
    bpy.context.scene.render.filepath = p1
    bpy.ops.render.render(write_still=True)
    renders.append(p1)

    # 2. Exact Roblox Face Close-up (Full Head)
    aim_camera((0.35, -3.55, head_center.z + 0.08), (0.0, head_center.y - 0.15, head_center.z - 0.04), lens=50.0)
    p2 = os.path.join(RENDER_DIR, "roblox_exact_face_closeup.png")
    bpy.context.scene.render.filepath = p2
    bpy.ops.render.render(write_still=True)
    renders.append(p2)

    # 3. Devour & 6 Throat Tentacles Jumpscare Shot!
    arm_obj.animation_data.action = act_devour
    bpy.context.scene.frame_set(20)
    aim_camera((-1.3, -6.2, max_z * 0.60), (0.0, -0.6, max_z * 0.64), lens=36.0)
    p3 = os.path.join(RENDER_DIR, "roblox_exact_tentacle_devour.png")
    bpy.context.scene.render.filepath = p3
    bpy.ops.render.render(write_still=True)
    renders.append(p3)

    # 4. Back / Full Silhouette 3/4 View (Exact Rest Pose)
    arm_obj.animation_data.action = bpy.data.actions["00_Roblox_Rest"]
    bpy.context.scene.frame_set(1)
    aim_camera((2.8, 8.8, max_z * 0.50), (0.0, 0.0, max_z * 0.49), lens=40.0)
    p4 = os.path.join(RENDER_DIR, "roblox_exact_back_tail.png")
    bpy.context.scene.render.filepath = p4
    bpy.ops.render.render(write_still=True)
    renders.append(p4)

    # Leave viewport in Rest pose for clean inspection in Blender
    arm_obj.animation_data.action = bpy.data.actions["00_Roblox_Rest"]
    bpy.context.scene.frame_set(1)

    # Save packed .blend file
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # Export FBX (armature + all 15 Roblox meshes + 6 tentacles, with textures embedded)
    export_objs = [arm_obj] + list(mesh_objs.values()) + tent_objs
    for o in bpy.data.objects:
        o.select_set(o in export_objs)
    bpy.context.view_layer.objects.active = arm_obj
    with bpy.context.temp_override(object=arm_obj, active_object=arm_obj, selected_objects=export_objs):
        bpy.ops.export_scene.fbx(
            filepath=OUT_FBX,
            use_selection=True,
            object_types={"ARMATURE", "MESH"},
            add_leaf_bones=False,
            bake_anim=True,
            path_mode="COPY",
            embed_textures=True,
        )

    return {
        "status": "ok",
        "totalHeightMeters": round(max_z, 3),
        "meshParts": len(mesh_objs),
        "tentacles": len(tent_objs),
        "bones": len(arm_data.bones),
        "actions": [a.name for a in bpy.data.actions],
        "blendPath": OUT_BLEND,
        "fbxPath": OUT_FBX,
        "renders": renders,
    }


if __name__ == "__main__":
    result = main()
    print(json.dumps(result, indent=2))
