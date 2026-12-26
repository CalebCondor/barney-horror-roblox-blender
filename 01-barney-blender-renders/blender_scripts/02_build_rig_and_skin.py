import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# =============================================================================
# 02_build_rig_and_skin.py (v2 - Sculpted Multi-MeshPart Roblox R15 Skinned Rig)
# Binds the high-detail sculpted dinosaur mascot onto PurpleDino_Rig (66 bones):
# - Splits cleanly into 2 Skinned MeshParts under the SAME Armature:
#     1. PurpleDino_Head (Head, Jaw_Lower, Eyes, Teeth, 5 Throat Tentacles)
#     2. PurpleDino_Body (Torso/Belly, Arms, Fingers/Claws, Legs, Feet, Tail)
#   Each stays cleanly under Roblox's 20,000-tri per-MeshPart limit while
#   preserving full sculpted plush fidelity!
# - Assigns surgical vertex weights with smooth breathing belly blend on the
#   front of the continuous sculpted torso!
# =============================================================================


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


def smooth_chain_weights(obj, bone_names, pts):
    mesh = obj.data
    mw = obj.matrix_world
    n_bones = len(bone_names)
    vgs = [obj.vertex_groups.get(bn) or obj.vertex_groups.new(name=bn) for bn in bone_names]

    segs, cum = [], [0.0]
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        slen = (b - a).length
        segs.append((a, b, slen))
        cum.append(cum[-1] + slen)
    total_len = max(cum[-1], 1e-5)

    for v in mesh.vertices:
        p = mw @ v.co
        best_dist, best_s = 1e9, 0.0
        for i, (a, b, slen) in enumerate(segs):
            ab = b - a
            t = 0.0 if slen < 1e-6 else max(0.0, min(1.0, (p - a).dot(ab) / (slen * slen)))
            d = (p - (a + ab * t)).length
            if d < best_dist:
                best_dist = d
                best_s = (cum[i] + t * slen) / total_len

        pos = best_s * (n_bones - 1)
        idx0 = min(n_bones - 1, max(0, int(math.floor(pos))))
        idx1 = min(n_bones - 1, idx0 + 1)
        frac = pos - idx0
        if idx0 == idx1:
            vgs[idx0].add([v.index], 1.0, 'REPLACE')
        else:
            vgs[idx0].add([v.index], 1.0 - frac, 'REPLACE')
            vgs[idx1].add([v.index], frac, 'REPLACE')


def assign_single_bone(obj, bone_name):
    vg = obj.vertex_groups.get(bone_name) or obj.vertex_groups.new(name=bone_name)
    vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')


def assign_sculpted_torso_weights(obj):
    """Smooth blend across LowerTorso, UpperTorso, Neck->Head, AND Belly_Breath!"""
    mesh = obj.data
    mw = obj.matrix_world
    vg_lo = obj.vertex_groups.new(name="LowerTorso")
    vg_hi = obj.vertex_groups.new(name="UpperTorso")
    vg_belly = obj.vertex_groups.new(name="Belly_Breath")
    vg_head = obj.vertex_groups.new(name="Head")

    for v in mesh.vertices:
        p = mw @ v.co
        # Front mossy belly zone gets smooth Belly_Breath expansion weight!
        if p.y < -0.14 and 1.02 < p.z < 1.72 and abs(p.x) < 0.25:
            zn = (p.z - 1.36) / 0.36
            dx = abs(p.x) / 0.24
            radial = max(0.0, 1.0 - math.sqrt(dx * dx + zn * zn))
            front = max(0.0, min(1.0, (-p.y - 0.14) / 0.22))
            bw = 0.78 * radial * front
        else:
            bw = 0.0

        # Top neck collar blends softly into Head above z=1.84
        hw = max(0.0, min(0.55, (p.z - 1.84) / 0.14)) if p.z > 1.84 else 0.0
        rem = max(0.0, 1.0 - bw - hw)
        t = max(0.0, min(1.0, (p.z - 1.18) / 0.32))

        if bw > 0.001:
            vg_belly.add([v.index], bw, 'REPLACE')
        if hw > 0.001:
            vg_head.add([v.index], hw, 'REPLACE')
        if rem * (1.0 - t) > 0.001:
            vg_lo.add([v.index], rem * (1.0 - t), 'REPLACE')
        if rem * t > 0.001:
            vg_hi.add([v.index], rem * t, 'REPLACE')


def join_parts_into_mesh(part_objs, new_name, arm_obj, max_tris=19000):
    for o in bpy.data.objects:
        o.select_set(False)
    for o in part_objs:
        o.select_set(True)
    master = part_objs[0]
    with get_view_override(obj=master, selected=part_objs):
        bpy.context.view_layer.objects.active = master
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join()

    master.name = new_name
    master.data.name = new_name + "_Data"
    for c in list(master.users_collection):
        c.objects.unlink(master)
    bpy.context.scene.collection.objects.link(master)

    # Ensure Roblox-friendly triangle budget (< 20,000 tris per MeshPart)
    cur_tris = sum(len(p.vertices) - 2 for p in master.data.polygons)
    if cur_tris > max_tris:
        dec = master.modifiers.new("RobloxBudget", 'DECIMATE')
        dec.ratio = max_tris / float(cur_tris)
        with get_view_override(obj=master, selected=[master]):
            bpy.context.view_layer.objects.active = master
            bpy.ops.object.modifier_apply(modifier=dec.name)

    # Ensure UVMap exists for Roblox FBX importer
    if not master.data.uv_layers:
        uv_layer = master.data.uv_layers.new(name="UVMap")
        mesh = master.data
        for poly in mesh.polygons:
            n = poly.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                if az >= ax and az >= ay:
                    u, v = co.x * 0.5 + 0.5, co.y * 0.5 + 0.5
                elif ax >= ay:
                    u, v = co.y * 0.5 + 0.5, co.z * 0.4
                else:
                    u, v = co.x * 0.5 + 0.5, co.z * 0.4
                uv_layer.data[li].uv = (u, v)

    master.parent = arm_obj
    mod = master.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = arm_obj
    mod.use_vertex_groups = True
    return master, sum(len(p.vertices) - 2 for p in master.data.polygons)


def build_rig_and_skin():
    parts_col = bpy.data.collections.get("PurpleDino_Parts")
    if not parts_col:
        raise RuntimeError("PurpleDino_Parts not found. Run 01_build_sculpted_mascot.py first.")

    # Remove old rig if re-running
    old_arm = bpy.data.objects.get("PurpleDino_Rig")
    if old_arm:
        bpy.data.objects.remove(old_arm, do_unlink=True)

    arm_data = bpy.data.armatures.new("PurpleDino_Rig")
    arm_data.display_type = 'STICK'
    arm_obj = bpy.data.objects.new("PurpleDino_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    arm_obj.show_in_front = True

    tail_pts = [
        (0.00, 0.18, 0.96),
        (0.14, 0.44, 0.72),
        (0.36, 0.70, 0.46),
        (0.62, 0.92, 0.26),
        (0.92, 1.04, 0.14),
        (1.22, 1.02, 0.10),
    ]
    tentacle_roots = [
        (0.0,   -0.06, 2.02,  0.00,  0.00),
        (-0.055,-0.06, 2.04, -0.15,  0.06),
        (0.055, -0.06, 2.04,  0.15,  0.06),
        (-0.048,-0.06, 1.98, -0.12, -0.08),
        (0.048, -0.06, 1.98,  0.12, -0.08),
    ]
    tentacle_chains = {}
    for t_idx, (rx, ry, rz, sx_s, sz_s) in enumerate(tentacle_roots, start=1):
        pts = []
        for k in range(6):
            f = k / 5.0
            pts.append((
                rx + sx_s * f * 1.3 + 0.025 * math.sin(f * math.pi * 2.0 + t_idx),
                ry - f * 1.25,
                rz + sz_s * f * 1.0 - 0.07 * (f ** 2),
            ))
        tentacle_chains[t_idx] = pts

    with get_view_override(obj=arm_obj):
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode='EDIT')
        eb = arm_data.edit_bones

        def add_bone(name, head, tail, parent=None, connected=False, deform=True):
            b = eb.new(name)
            b.head = Vector(head)
            b.tail = Vector(tail)
            if parent:
                b.parent = eb[parent]
                b.use_connect = connected
            b.use_deform = deform
            return b

        # ROBLOX R15 CORE
        add_bone("HumanoidRootPart", (0, 0, 0.0),  (0, 0, 0.92), parent=None, deform=False)
        add_bone("LowerTorso",       (0, 0, 0.92), (0, 0, 1.32), parent="HumanoidRootPart")
        add_bone("UpperTorso",       (0, 0, 1.32), (0, 0, 1.88), parent="LowerTorso", connected=True)
        add_bone("Head",             (0, 0, 1.88), (0, 0, 2.52), parent="UpperTorso", connected=True)

        # CUSTOM HORROR BONES
        add_bone("Belly_Breath", (0, -0.15, 1.36), (0, -0.40, 1.36), parent="UpperTorso")
        add_bone("Jaw_Lower",    (0, -0.05, 2.02), (0, -0.44, 1.93), parent="Head")
        add_bone("Eye_L",        (-0.118, -0.248, 2.385), (-0.118, -0.34, 2.385), parent="Head")
        add_bone("Eye_R",        (0.118,  -0.246, 2.392), (0.118,  -0.34, 2.392), parent="Head")

        # 5 THROAT TENTACLES (25 bones)
        for t_idx, pts in tentacle_chains.items():
            prev = "Head"
            for b_i in range(5):
                bname = f"Tentacle_{t_idx}_{b_i+1:02d}"
                add_bone(bname, pts[b_i], pts[b_i + 1], parent=prev, connected=(b_i > 0))
                prev = bname

        # ARTICULATED TAIL (5 bones)
        prev = "LowerTorso"
        for i in range(5):
            bname = f"Tail_{i+1:02d}"
            add_bone(bname, tail_pts[i], tail_pts[i + 1], parent=prev, connected=(i > 0))
            prev = bname

        # ARMS & BIG CLAWED FINGERS
        for sx, side in ((-1, "Left"), (1, "Right")):
            sh = Vector((sx * 0.35,  0.00, 1.71))
            el = Vector((sx * 0.51, -0.03, 1.33))
            wr = Vector((sx * 0.60, -0.11, 0.96))
            palm = wr + Vector((sx * 0.04, -0.04, -0.11))

            add_bone(f"{side}UpperArm", sh, el, parent="UpperTorso")
            add_bone(f"{side}LowerArm", el, wr, parent=f"{side}UpperArm", connected=True)
            add_bone(f"{side}Hand",     wr, palm + Vector((0, 0, -0.10)), parent=f"{side}LowerArm", connected=True)

            fspecs = [
                ("Thumb",  Vector((sx * -0.068, -0.065, -0.035)), Vector((sx * -0.130, -0.115, -0.15)), Vector((sx * -0.095, -0.135, -0.255))),
                ("Index",  Vector((sx * 0.018,  -0.072, -0.095)), Vector((sx * 0.012,  -0.110, -0.22)), Vector((sx * -0.042, -0.105, -0.340))),
                ("Middle", Vector((sx * 0.068,  -0.012, -0.105)), Vector((sx * 0.072,  -0.035, -0.25)), Vector((sx * 0.008,  -0.048, -0.380))),
                ("Ring",   Vector((sx * 0.062,   0.052, -0.095)), Vector((sx * 0.060,   0.038, -0.22)), Vector((sx * 0.002,   0.025, -0.340))),
            ]
            for fname, o0, o1, o2 in fspecs:
                b1, b2 = f"{side}{fname}_01", f"{side}{fname}_02"
                add_bone(b1, palm + o0, palm + o1, parent=f"{side}Hand")
                add_bone(b2, palm + o1, palm + o2, parent=b1, connected=True)

        # LEGS & 3-TOED FEET
        for sx, side in ((-1, "Left"), (1, "Right")):
            hip = Vector((sx * 0.21, 0.0, 0.95))
            knee = Vector((sx * 0.24, -0.05, 0.55))
            ankle = Vector((sx * 0.24, 0.01, 0.18))
            toe = Vector((sx * 0.24, -0.32, 0.06))
            add_bone(f"{side}UpperLeg", hip, knee, parent="LowerTorso")
            add_bone(f"{side}LowerLeg", knee, ankle, parent=f"{side}UpperLeg", connected=True)
            add_bone(f"{side}Foot",     ankle, toe, parent=f"{side}LowerLeg", connected=True)

        bpy.ops.object.mode_set(mode='OBJECT')

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'

    # Assign surgical vertex weights & split into Head vs Body MeshParts
    head_parts, body_parts = [], []
    for obj in [o for o in parts_col.objects if o.type == 'MESH']:
        name = obj.name
        if name == "Part_Torso" or name.startswith("Part_Stitches_Torso"):
            assign_sculpted_torso_weights(obj)
            body_parts.append(obj)
        elif name.startswith("Part_Head_"):
            assign_single_bone(obj, "Head")
            head_parts.append(obj)
        elif name == "Part_Eye_L":
            assign_single_bone(obj, "Eye_L")
            head_parts.append(obj)
        elif name == "Part_Eye_R":
            assign_single_bone(obj, "Eye_R")
            head_parts.append(obj)
        elif name.startswith("Part_Jaw_"):
            assign_single_bone(obj, "Jaw_Lower")
            head_parts.append(obj)
        elif name.startswith("Part_Tentacle_"):
            t_idx = int(name.split("_")[-1])
            smooth_chain_weights(obj, [f"Tentacle_{t_idx}_{i+1:02d}" for i in range(5)], tentacle_chains[t_idx])
            head_parts.append(obj)
        elif name.startswith("Part_Tail_"):
            smooth_chain_weights(obj, [f"Tail_{i+1:02d}" for i in range(5)], tail_pts)
            body_parts.append(obj)
        else:
            matched = False
            for side in ("Left", "Right"):
                if name.startswith(f"Part_{side}UpperArm"):
                    assign_single_bone(obj, f"{side}UpperArm"); matched = True; break
                if name.startswith(f"Part_{side}LowerArm"):
                    assign_single_bone(obj, f"{side}LowerArm"); matched = True; break
                if name.startswith(f"Part_{side}Hand"):
                    assign_single_bone(obj, f"{side}Hand"); matched = True; break
                if name.startswith(f"Part_{side}UpperLeg"):
                    assign_single_bone(obj, f"{side}UpperLeg"); matched = True; break
                if name.startswith(f"Part_{side}LowerLeg"):
                    assign_single_bone(obj, f"{side}LowerLeg"); matched = True; break
                if name.startswith(f"Part_{side}Foot"):
                    assign_single_bone(obj, f"{side}Foot"); matched = True; break
                for fname in ("Thumb", "Index", "Middle", "Ring"):
                    if name == f"Part_{side}Finger_{fname}_A":
                        assign_single_bone(obj, f"{side}{fname}_01"); matched = True; break
                    if name in (f"Part_{side}Finger_{fname}_B", f"Part_{side}Claw_{fname}"):
                        assign_single_bone(obj, f"{side}{fname}_02"); matched = True; break
                if matched:
                    break
            if not matched:
                assign_single_bone(obj, "UpperTorso")
            body_parts.append(obj)

    head_mesh, head_tris = join_parts_into_mesh(head_parts, "PurpleDino_Head", arm_obj, max_tris=18500)
    body_mesh, body_tris = join_parts_into_mesh(body_parts, "PurpleDino_Body", arm_obj, max_tris=18500)
    bpy.data.collections.remove(parts_col)

    return {
        "armature": arm_obj.name,
        "bones": len(arm_data.bones),
        "head_mesh": head_mesh.name,
        "head_tris": head_tris,
        "body_mesh": body_mesh.name,
        "body_tris": body_tris,
    }


result = build_rig_and_skin()
