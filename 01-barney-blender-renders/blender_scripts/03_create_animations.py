import bpy
import math
from mathutils import Vector, Euler

# =============================================================================
# 03_create_animations.py
# Generates ALL 9 complete locomotion & horror combat/jumpscare Actions on
# PurpleDino_Rig (compatible with Blender 5.3 Slotted Actions & Roblox FBX).
# =============================================================================

DEG = math.radians


def get_armature():
    arm = bpy.data.objects.get("PurpleDino_Rig")
    if not arm:
        raise RuntimeError("PurpleDino_Rig not found. Run 02_build_rig_and_skin.py first.")
    return arm


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def set_tentacles_hidden(arm):
    """Tuck all 5 tentacles deep inside the dark throat cavity."""
    for t in range(1, 6):
        root = arm.pose.bones[f"Tentacle_{t}_01"]
        root.location = (0.0, -0.07, 0.0)  # local -Y pulls backward into throat
        root.scale = (0.035, 0.035, 0.035)
        root.rotation_euler = (0.0, 0.0, 0.0)
        for s in range(2, 6):
            b = arm.pose.bones[f"Tentacle_{t}_{s:02d}"]
            b.rotation_euler = (0.0, 0.0, 0.0)
            b.scale = (1.0, 1.0, 1.0)


def set_tentacles_extended(arm, length_scale=1.25, phase=0.0, spread=1.0, curl=0.0, flare_camera=False):
    """Extend and writhe all 5 throat tentacles cleanly forward out of the open maw."""
    for t in range(1, 6):
        root = arm.pose.bones[f"Tentacle_{t}_01"]
        # Local +Y points straight forward out of the mouth; slight -Z drops clear of upper teeth
        root.location = (0.0, 0.06, -0.02)
        root.scale = (1.0, length_scale, 1.0)
        # Gentle organic fan (keeps all tentacles clear of upper snout & lower teeth)
        flare_map = {
            1: (0.0, 0.0),
            2: (-6.0, 8.0),
            3: (6.0, 8.0),
            4: (-8.0, -6.0),
            5: (8.0, -6.0),
        }
        fx, fz = flare_map[t]
        mult = 1.45 if flare_camera else spread
        for s in range(1, 6):
            b = arm.pose.bones[f"Tentacle_{t}_{s:02d}"]
            # Keep segment 1 straight out of the mouth; writhing starts from segment 2 onward!
            if s == 1:
                b.rotation_euler = (DEG(fx * 0.35), 0.0, DEG(fz * 0.35))
            else:
                amp = 5.5 + (s - 1) * 3.8
                wave_a = math.sin(phase - s * 0.85 + t * 1.4) * amp
                wave_b = math.cos(phase * 1.2 - s * 0.75 + t * 1.1) * (amp * 0.85)
                base_x = (fx * 0.4 * mult) if s == 2 else (-fx * 0.25 * curl)
                base_z = (fz * 0.4 * mult) if s == 2 else (-fz * 0.25 * curl)
                b.rotation_euler = (DEG(base_x + wave_a), 0.0, DEG(base_z + wave_b))


def curl_fingers(arm, side, amount_deg):
    """Curl all 4 elongated clawed fingers on Left or Right hand."""
    sx = -1.0 if side == "Left" else 1.0
    for fname in ("Thumb", "Index", "Middle", "Ring"):
        b1 = arm.pose.bones[f"{side}{fname}_01"]
        b2 = arm.pose.bones[f"{side}{fname}_02"]
        if fname == "Thumb":
            b1.rotation_euler = (DEG(-amount_deg * 0.55), 0.0, DEG(sx * -amount_deg * 0.35))
            b2.rotation_euler = (DEG(-amount_deg * 0.65), 0.0, 0.0)
        else:
            b1.rotation_euler = (DEG(-amount_deg * 0.75), 0.0, 0.0)
            b2.rotation_euler = (DEG(-amount_deg * 0.95), 0.0, 0.0)


def key_all_bones(arm, frame):
    """Insert location/rotation/scale keyframes cleanly on all animated bones."""
    for pb in arm.pose.bones:
        if pb.name == "HumanoidRootPart":
            continue
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if pb.name in ("LowerTorso", "Belly_Breath", "Jaw_Lower") or (pb.name.endswith("_01") and pb.name.startswith("Tentacle_")):
            pb.keyframe_insert(data_path="location", frame=frame)
            pb.keyframe_insert(data_path="scale", frame=frame)


def begin_action(arm, name, frame_end):
    act = bpy.data.actions.get(name)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    # Blender 5.3 slotted action binding
    if hasattr(act, "slots") and len(act.slots) == 0:
        slot = act.slots.new(id_type='OBJECT', name=arm.name)
        arm.animation_data.action_slot = slot
    elif hasattr(act, "slots") and len(act.slots) > 0:
        arm.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = frame_end
    reset_pose(arm)
    return act


def set_rot(arm, bone, rx=0.0, ry=0.0, rz=0.0):
    arm.pose.bones[bone].rotation_euler = (DEG(rx), DEG(ry), DEG(rz))


def set_loc(arm, bone, lx=0.0, ly=0.0, lz=0.0):
    arm.pose.bones[bone].location = (lx, ly, lz)


def set_scale(arm, bone, sx=1.0, sy=1.0, sz=1.0):
    arm.pose.bones[bone].scale = (sx, sy, sz)


# =============================================================================
# 1. IDLE (Uncanny Mascot) — 120 frames (4.0s loop)
#    Heavy ragged belly breathing, violent 45° head twitch, unblinking stare,
#    slowly curling/uncurling elongated clawed fingers.
# =============================================================================
def anim_01_idle(arm):
    act = begin_action(arm, "01_Idle_Uncanny", 120)
    pb = arm.pose.bones

    key_frames = [1, 18, 36, 46, 49, 52, 57, 68, 84, 102, 120]
    for f in key_frames:
        reset_pose(arm)
        set_tentacles_hidden(arm)
        t = (f - 1) / 119.0
        # Ragged 2-cycle breathing
        breath = 0.5 - 0.5 * math.cos(t * math.pi * 4.0)
        # Slightly ragged inhale stutter
        if f in (18, 84):
            breath = 1.0
        elif f in (36, 102):
            breath = 0.05

        # Heavy sagging mascot posture
        set_loc(arm, "LowerTorso", 0.0, -0.02 * breath, 0.0)
        set_rot(arm, "LowerTorso", rx=4.0, ry=0.0, rz=1.5 * math.sin(t * math.pi * 2.0))
        set_rot(arm, "UpperTorso", rx=6.0 - 4.0 * breath, ry=0.0, rz=-1.5 * math.sin(t * math.pi * 2.0))
        # Belly expands noticeably during heavy ragged inhale
        set_scale(arm, "Belly_Breath", 1.0 + 0.14 * breath, 1.0 + 0.28 * breath, 1.0 + 0.08 * breath)
        set_loc(arm, "Belly_Breath", 0.0, 0.045 * breath, 0.0)

        # Creepy slightly slack jaw trembling with breath
        jaw_open = 6.0 + 8.0 * breath
        # Head baseline: eerie slight forward crane + subtle tilt
        hx, hy, hz = -4.0 + 2.0 * breath, 0.0, -6.0
        eye_jitter = 0.0

        # VIOLENT 45° HEAD TWITCH at frames 46 -> 49 -> 52 -> 57 -> slow drift back by 68
        if f == 49:
            hx, hy, hz = -10.0, 14.0, 45.0   # SNAP 45° sideways!
            jaw_open = 24.0
            eye_jitter = 6.0
        elif f == 52:
            hx, hy, hz = -6.0, 10.0, 41.0    # Micro twitch shudder
            jaw_open = 18.0
            eye_jitter = -5.0
        elif f == 57:
            hx, hy, hz = -9.0, 12.0, 44.0    # Hold eerie snap
            jaw_open = 20.0
        elif f == 68:
            hx, hy, hz = -5.0, 3.0, 12.0     # Slow robotic tilt back

        set_rot(arm, "Head", hx, hy, hz)
        set_rot(arm, "Jaw_Lower", jaw_open, 0.0, 0.0)
        set_rot(arm, "Eye_L", eye_jitter, 0.0, -eye_jitter * 0.5)
        set_rot(arm, "Eye_R", -eye_jitter * 0.7, 0.0, eye_jitter * 0.5)

        # Arms hang heavily & unnaturally low
        sway = math.sin(t * math.pi * 2.0) * 3.5
        set_rot(arm, "LeftUpperArm",  rx=-6.0 - sway, ry=0.0, rz=6.0 + 2.5 * breath)
        set_rot(arm, "LeftLowerArm",  rx=-16.0 - 4.0 * breath, ry=0.0, rz=0.0)
        set_rot(arm, "LeftHand",      rx=6.0, ry=0.0, rz=4.0)
        set_rot(arm, "RightUpperArm", rx=-8.0 + sway, ry=0.0, rz=-6.0 - 2.5 * breath)
        set_rot(arm, "RightLowerArm", rx=-18.0 - 4.0 * breath, ry=0.0, rz=0.0)
        set_rot(arm, "RightHand",     rx=8.0, ry=0.0, rz=-4.0)

        # Elongated clawed fingers slowly curling and uncurling
        curl_l = 12.0 + 34.0 * (0.5 - 0.5 * math.cos(t * math.pi * 2.0))
        curl_r = 12.0 + 34.0 * (0.5 + 0.5 * math.cos(t * math.pi * 2.0))
        curl_fingers(arm, "Left", curl_l)
        curl_fingers(arm, "Right", curl_r)

        # Planted heavy stance
        set_rot(arm, "LeftUpperLeg",  rx=-6.0, ry=0.0, rz=4.0)
        set_rot(arm, "LeftLowerLeg",  rx=12.0, ry=0.0, rz=0.0)
        set_rot(arm, "LeftFoot",      rx=-6.0, ry=0.0, rz=0.0)
        set_rot(arm, "RightUpperLeg", rx=-4.0, ry=0.0, rz=-4.0)
        set_rot(arm, "RightLowerLeg", rx=10.0, ry=0.0, rz=0.0)
        set_rot(arm, "RightFoot",     rx=-6.0, ry=0.0, rz=0.0)

        # Slow lazy tail sway
        for ti in range(1, 6):
            tw = math.sin(t * math.pi * 2.0 - ti * 0.5) * (4.0 + ti * 1.5)
            set_rot(arm, f"Tail_{ti:02d}", rx=0.0, ry=0.0, rz=tw)

        key_all_bones(arm, f)
    return act


# =============================================================================
# 2. PATROL / WALK — 48 frames (1.6s loop)
#    Heavy lumbering slightly limping gait; arms hang unnaturally low swaying
#    limply; head stays eerily stabilized while body sways!
# =============================================================================
def anim_02_patrol_walk(arm):
    act = begin_action(arm, "02_Patrol_Walk", 48)
    frames = [1, 7, 13, 19, 25, 31, 37, 43, 48]
    for f in frames:
        reset_pose(arm)
        set_tentacles_hidden(arm)
        ph = ((f - 1) / 47.0) * math.pi * 2.0
        s = math.sin(ph)
        c = math.cos(ph)

        # Asymmetric limp: right footstep drops deeper & drags slightly
        limp_drop = -0.09 if s < 0 else -0.035
        bob = abs(s) * 0.045 + limp_drop
        body_sway = s * 10.5 + 3.5  # leans right on limp
        body_yaw = c * 7.5
        body_pitch = 10.0 + 4.0 * abs(c)

        set_loc(arm, "LowerTorso", lx=s * 0.04, ly=bob, lz=0.0)
        set_rot(arm, "LowerTorso", rx=body_pitch, ry=body_yaw, rz=body_sway)
        set_rot(arm, "UpperTorso", rx=5.0, ry=-body_yaw * 0.5, rz=body_sway * 0.35)
        set_scale(arm, "Belly_Breath", 1.05, 1.12, 1.03)

        # EERILY STABILIZED HEAD — counter-rotates body sway & yaw so gaze locks!
        set_rot(arm, "Head", rx=-body_pitch * 0.85, ry=-body_yaw * 0.55, rz=-body_sway * 1.25)
        set_rot(arm, "Jaw_Lower", rx=10.0 + 6.0 * abs(s), ry=0.0, rz=0.0)

        # Heavy limping stride (left normal, right stiffer/dragging limp)
        l_hip = -26.0 * c - 4.0
        l_knee = max(8.0, 38.0 * max(0.0, -s) + 12.0)
        r_hip = 22.0 * c + 2.0
        r_knee = max(14.0, 26.0 * max(0.0, s) + 18.0)  # stiffer injured limp knee

        set_rot(arm, "LeftUpperLeg",  rx=l_hip, ry=0.0, rz=3.0)
        set_rot(arm, "LeftLowerLeg",  rx=l_knee, ry=0.0, rz=0.0)
        set_rot(arm, "LeftFoot",      rx=-l_hip * 0.35 - l_knee * 0.35, ry=0.0, rz=0.0)

        set_rot(arm, "RightUpperLeg", rx=r_hip, ry=0.0, rz=-5.0)
        set_rot(arm, "RightLowerLeg", rx=r_knee, ry=0.0, rz=0.0)
        set_rot(arm, "RightFoot",     rx=-r_hip * 0.25 - r_knee * 0.25 + 6.0, ry=0.0, rz=0.0)

        # Arms hang unnaturally low & limp with delayed sway
        arm_swing = math.sin(ph - 0.45) * 18.0
        set_rot(arm, "LeftUpperArm",  rx=-12.0 - arm_swing, ry=0.0, rz=9.0)
        set_rot(arm, "LeftLowerArm",  rx=-8.0 - max(0.0, arm_swing * 0.4), ry=0.0, rz=0.0)
        set_rot(arm, "LeftHand",      rx=12.0 + math.sin(ph - 0.9) * 10.0, ry=0.0, rz=5.0)
        curl_fingers(arm, "Left", 16.0)

        set_rot(arm, "RightUpperArm", rx=-10.0 + arm_swing, ry=0.0, rz=-9.0)
        set_rot(arm, "RightLowerArm", rx=-10.0 - max(0.0, -arm_swing * 0.4), ry=0.0, rz=0.0)
        set_rot(arm, "RightHand",     rx=12.0 - math.sin(ph - 0.9) * 10.0, ry=0.0, rz=-5.0)
        curl_fingers(arm, "Right", 18.0)

        # Sluggish counter-swaying tail
        for ti in range(1, 6):
            tw = -math.sin(ph - ti * 0.55) * (8.0 + ti * 2.5)
            set_rot(arm, f"Tail_{ti:02d}", rx=-3.0, ry=0.0, rz=tw)

        key_all_bones(arm, f)
    return act


# =============================================================================
# 3. CHASE / SPRINT — 24 frames (0.8s loop)
#    Aggressive erratic predator sprint leaning heavily forward; jaw drops open
#    twitching on each heavy footstep; arms reach frantically forward; tail whips!
# =============================================================================
def anim_03_chase_sprint(arm):
    act = begin_action(arm, "03_Chase_Sprint", 24)
    frames = [1, 4, 7, 10, 13, 16, 19, 22, 24]
    for f in frames:
        reset_pose(arm)
        ph = ((f - 1) / 23.0) * math.pi * 2.0
        s = math.sin(ph)
        c = math.cos(ph)
        stomp = abs(c)

        # Heavy forward predator lean + vertical stomp bounce
        set_loc(arm, "LowerTorso", lx=s * 0.05, ly=-0.16 + 0.09 * abs(s), lz=0.0)
        set_rot(arm, "LowerTorso", rx=24.0 + 4.0 * stomp, ry=c * 14.0, rz=s * 9.0)
        set_rot(arm, "UpperTorso", rx=18.0 + 3.0 * stomp, ry=-c * 10.0, rz=-s * 5.0)

        # Head cranes forward glaring at prey, erratic micro-twitch
        twitch = 8.0 if f in (7, 19) else -5.0 if f in (4, 16) else 0.0
        set_rot(arm, "Head", rx=-28.0 + 5.0 * stomp, ry=c * 6.0, rz=twitch)
        # Jaw drops open 45°-72° and snaps/twitches on every footstep!
        set_rot(arm, "Jaw_Lower", rx=44.0 + 26.0 * stomp, ry=0.0, rz=0.0)

        # Subtle pulsing dark tentacles just peeking inside the open throat
        set_tentacles_extended(arm, length_scale=0.22 + 0.08 * stomp, phase=ph * 2.0, spread=0.45)

        # Aggressive bounding stride
        l_hip = -52.0 * c - 12.0
        l_knee = 22.0 + 55.0 * max(0.0, -s)
        r_hip = 52.0 * c - 12.0
        r_knee = 22.0 + 55.0 * max(0.0, s)

        set_rot(arm, "LeftUpperLeg",  rx=l_hip, ry=0.0, rz=4.0)
        set_rot(arm, "LeftLowerLeg",  rx=l_knee, ry=0.0, rz=0.0)
        set_rot(arm, "LeftFoot",      rx=-l_hip * 0.4 - l_knee * 0.3, ry=0.0, rz=0.0)

        set_rot(arm, "RightUpperLeg", rx=r_hip, ry=0.0, rz=-4.0)
        set_rot(arm, "RightLowerLeg", rx=r_knee, ry=0.0, rz=0.0)
        set_rot(arm, "RightFoot",     rx=-r_hip * 0.4 - r_knee * 0.3, ry=0.0, rz=0.0)

        # Elongated arms reaching frantically forward to grab player!
        reach_l = -72.0 - 24.0 * c
        reach_r = -72.0 + 24.0 * c
        set_rot(arm, "LeftUpperArm",  rx=reach_l, ry=-12.0, rz=16.0)
        set_rot(arm, "LeftLowerArm",  rx=-28.0 - 14.0 * max(0.0, c), ry=0.0, rz=0.0)
        set_rot(arm, "LeftHand",      rx=-12.0, ry=0.0, rz=8.0)
        curl_fingers(arm, "Left", 28.0 + 18.0 * max(0.0, c))

        set_rot(arm, "RightUpperArm", rx=reach_r, ry=12.0, rz=-16.0)
        set_rot(arm, "RightLowerArm", rx=-28.0 - 14.0 * max(0.0, -c), ry=0.0, rz=0.0)
        set_rot(arm, "RightHand",     rx=-12.0, ry=0.0, rz=-8.0)
        curl_fingers(arm, "Right", 28.0 + 18.0 * max(0.0, -c))

        # Tail whips violently side-to-side for balance!
        for ti in range(1, 6):
            tw = math.sin(ph - ti * 0.65) * (16.0 + ti * 6.0)
            set_rot(arm, f"Tail_{ti:02d}", rx=-12.0, ry=0.0, rz=tw)

        key_all_bones(arm, f)
    return act


# =============================================================================
# 4. STALK / CRAWL — 32 frames (1.07s loop)
#    Distorted quadrupedal crawl for vents / low hallways, limbs bent at
#    unnatural spider-like mascot angles.
# =============================================================================
def anim_04_stalk_crawl(arm):
    act = begin_action(arm, "04_Stalk_Crawl", 32)
    frames = [1, 5, 9, 13, 17, 21, 25, 29, 32]
    for f in frames:
        reset_pose(arm)
        set_tentacles_hidden(arm)
        ph = ((f - 1) / 31.0) * math.pi * 2.0
        s = math.sin(ph)
        c = math.cos(ph)

        # Low crouched quadrupedal spine
        set_loc(arm, "LowerTorso", lx=s * 0.06, ly=-0.58 + 0.04 * abs(s), lz=0.0)
        set_rot(arm, "LowerTorso", rx=64.0, ry=s * 12.0, rz=c * 8.0)
        set_rot(arm, "UpperTorso", rx=14.0, ry=-s * 10.0, rz=-c * 6.0)

        # Head craned back staring dead-ahead in tight vent + creepy grin
        set_rot(arm, "Head", rx=-62.0, ry=s * 8.0, rz=-12.0 + c * 10.0)
        set_rot(arm, "Jaw_Lower", rx=26.0 + 10.0 * abs(s), ry=0.0, rz=0.0)

        # Contorted unnatural spider-like arms crawling forward
        set_rot(arm, "LeftUpperArm",  rx=-102.0 - 22.0 * c, ry=24.0, rz=34.0)
        set_rot(arm, "LeftLowerArm",  rx=-34.0 + 18.0 * s, ry=-20.0, rz=12.0)
        set_rot(arm, "LeftHand",      rx=42.0, ry=0.0, rz=0.0)
        curl_fingers(arm, "Left", 15.0)

        set_rot(arm, "RightUpperArm", rx=-102.0 + 22.0 * c, ry=-24.0, rz=-34.0)
        set_rot(arm, "RightLowerArm", rx=-34.0 - 18.0 * s, ry=20.0, rz=-12.0)
        set_rot(arm, "RightHand",     rx=42.0, ry=0.0, rz=0.0)
        curl_fingers(arm, "Right", 15.0)

        # Unnatural splayed low scrambling legs
        set_rot(arm, "LeftUpperLeg",  rx=-82.0 + 24.0 * c, ry=14.0, rz=24.0)
        set_rot(arm, "LeftLowerLeg",  rx=88.0 - 18.0 * s, ry=0.0, rz=0.0)
        set_rot(arm, "LeftFoot",      rx=18.0, ry=0.0, rz=0.0)

        set_rot(arm, "RightUpperLeg", rx=-82.0 - 24.0 * c, ry=-14.0, rz=-24.0)
        set_rot(arm, "RightLowerLeg", rx=88.0 + 18.0 * s, ry=0.0, rz=0.0)
        set_rot(arm, "RightFoot",     rx=18.0, ry=0.0, rz=0.0)

        # Tail trails low and slithers horizontally
        for ti in range(1, 6):
            tw = math.sin(ph - ti * 0.7) * (12.0 + ti * 3.0)
            set_rot(arm, f"Tail_{ti:02d}", rx=-32.0 if ti == 1 else -4.0, ry=0.0, rz=tw)

        key_all_bones(arm, f)
    return act


# =============================================================================
# 5. CLAW SWIPE (Basic Attack) — 36 frames (1.2s one-shot)
#    Heavy windup -> explosive diagonal overhead/horizontal claw slash -> recover.
# =============================================================================
def anim_05_claw_swipe(arm):
    act = begin_action(arm, "05_Attack_ClawSwipe", 36)
    # Key poses: 1=ready, 10=high windup, 14=slash contact, 18=follow-through, 28=settle, 36=ready
    poses = {
        1:  dict(lt=(8, 0, 0),    ut=(6, 0, 0),    hd=(-6, 0, -4),  jaw=14,
                 lua=(-16, 0, 10), lla=(-22, 0, 0), rua=(-16, 0, -10), rla=(-22, 0, 0), cl=20, cr=20),
        10: dict(lt=(4, -26, -8), ut=(-8, -28, -8), hd=(-4, 34, -14), jaw=58,
                 lua=(-34, 0, 20), lla=(-46, 0, 0), rua=(-138, -24, -42), rla=(-36, 0, 0), cl=35, cr=8),
        14: dict(lt=(24, 18, 6),  ut=(18, 28, 10), hd=(-18, -16, 12), jaw=76,
                 lua=(18, 0, 16),  lla=(-32, 0, 0), rua=(-82, 34, 24),   rla=(-12, 0, 0), cl=42, cr=45),
        18: dict(lt=(26, 36, 10), ut=(20, 38, 12), hd=(-20, -24, 18), jaw=48,
                 lua=(24, 0, 18),  lla=(-38, 0, 0), rua=(-22, 52, 46),   rla=(-44, 0, 0), cl=38, cr=58),
        28: dict(lt=(12, 8, 2),   ut=(10, 8, 2),   hd=(-8, -4, 2),  jaw=20,
                 lua=(-12, 0, 10), lla=(-24, 0, 0), rua=(-20, 8, -8),    rla=(-26, 0, 0), cl=24, cr=26),
        36: dict(lt=(8, 0, 0),    ut=(6, 0, 0),    hd=(-6, 0, -4),  jaw=14,
                 lua=(-16, 0, 10), lla=(-22, 0, 0), rua=(-16, 0, -10), rla=(-22, 0, 0), cl=20, cr=20),
    }
    for f, p in poses.items():
        reset_pose(arm)
        set_tentacles_hidden(arm)
        lunge_z = -0.10 if f in (14, 18) else -0.04
        set_loc(arm, "LowerTorso", 0.0, lunge_z, 0.0)
        set_rot(arm, "LowerTorso", *p["lt"])
        set_rot(arm, "UpperTorso", *p["ut"])
        set_rot(arm, "Head", *p["hd"])
        set_rot(arm, "Jaw_Lower", p["jaw"], 0.0, 0.0)
        set_rot(arm, "LeftUpperArm", *p["lua"])
        set_rot(arm, "LeftLowerArm", *p["lla"])
        set_rot(arm, "RightUpperArm", *p["rua"])
        set_rot(arm, "RightLowerArm", *p["rla"])
        curl_fingers(arm, "Left", p["cl"])
        curl_fingers(arm, "Right", p["cr"])
        # Athletic combat stance legs
        set_rot(arm, "LeftUpperLeg", -22.0 if f in (14, 18) else -10.0, 0.0, 6.0)
        set_rot(arm, "LeftLowerLeg", 32.0 if f in (14, 18) else 16.0, 0.0, 0.0)
        set_rot(arm, "RightUpperLeg", 14.0 if f in (14, 18) else -6.0, 0.0, -6.0)
        set_rot(arm, "RightLowerLeg", 18.0, 0.0, 0.0)
        # Whip tail opposite slash
        tw_dir = -22.0 if f == 10 else 28.0 if f in (14, 18) else 4.0
        for ti in range(1, 6):
            set_rot(arm, f"Tail_{ti:02d}", -6.0, 0.0, tw_dir * (0.4 + ti * 0.16))
        key_all_bones(arm, f)
    return act


# =============================================================================
# 6. TENTACLE GRAB (Mid-Range Snare) — 75 frames (2.5s one-shot)
#    Stops, UNHINGES JAW 128°, shoots 5 slimy tentacles forward to wrap victim,
#    reels them violently back toward its mouth!
# =============================================================================
def anim_06_tentacle_grab(arm):
    act = begin_action(arm, "06_Ability_TentacleGrab", 75)
    frames = [1, 8, 14, 20, 26, 36, 46, 56, 65, 75]
    for f in frames:
        reset_pose(arm)
        if f <= 10:
            # Brace & unhinge jaw wide!
            u = (f - 1) / 9.0
            set_loc(arm, "LowerTorso", 0.0, -0.08 * u, 0.0)
            set_rot(arm, "LowerTorso", 12.0 * u, 0.0, 0.0)
            set_rot(arm, "UpperTorso", -10.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -18.0 * u, 0.0, 0.0)
            set_rot(arm, "Jaw_Lower", 14.0 + 78.0 * u, 0.0, 0.0)   # Unhinged wide open
            set_loc(arm, "Jaw_Lower", 0.0, 0.045 * u, 0.065 * u)   # Physical jaw dislocation!
            set_tentacles_hidden(arm)
            set_rot(arm, "LeftUpperArm", -20.0, 0.0, 18.0 + 14.0 * u)
            set_rot(arm, "LeftLowerArm", -34.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -20.0, 0.0, -18.0 - 14.0 * u)
            set_rot(arm, "RightLowerArm", -34.0, 0.0, 0.0)
        elif f <= 26:
            # Explosive whip lash forward!
            u = (f - 10) / 16.0
            set_loc(arm, "LowerTorso", 0.0, -0.14, 0.0)
            set_rot(arm, "LowerTorso", 22.0, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 16.0, 0.0, 0.0)
            set_rot(arm, "Head", -24.0, 0.0, 0.0)
            set_rot(arm, "Jaw_Lower", 94.0, 0.0, 0.0)
            set_loc(arm, "Jaw_Lower", 0.0, 0.055, 0.08)
            set_tentacles_extended(arm, length_scale=0.3 + 1.15 * u, phase=u * 5.0, spread=1.15, curl=0.2)
            set_rot(arm, "LeftUpperArm", -55.0 * u, 0.0, 28.0)
            set_rot(arm, "LeftLowerArm", -22.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -55.0 * u, 0.0, -28.0)
            set_rot(arm, "RightLowerArm", -22.0, 0.0, 0.0)
        elif f <= 56:
            # Wrap victim tightly & reel them in toward mouth!
            u = (f - 26) / 30.0
            reel_len = 1.45 - 0.80 * u
            set_loc(arm, "LowerTorso", 0.0, -0.10 + 0.06 * u, 0.0)
            set_rot(arm, "LowerTorso", 18.0 - 24.0 * u, 0.0, math.sin(u * 12.0) * 4.0)
            set_rot(arm, "UpperTorso", 12.0 - 20.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -20.0 + 10.0 * u, math.sin(u * 14.0) * 5.0, math.cos(u * 10.0) * 6.0)
            set_rot(arm, "Jaw_Lower", 92.0 - 6.0 * math.sin(u * 12.0), 0.0, 0.0)
            set_loc(arm, "Jaw_Lower", 0.0, 0.055, 0.08)
            set_tentacles_extended(arm, length_scale=reel_len, phase=5.0 + u * 8.0, spread=0.85, curl=1.4)
            # Arms open wide to catch reeled-in victim
            set_rot(arm, "LeftUpperArm", -74.0, -18.0, 26.0)
            set_rot(arm, "LeftLowerArm", -38.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -74.0, 18.0, -26.0)
            set_rot(arm, "RightLowerArm", -38.0, 0.0, 0.0)
        else:
            # Retract back into throat & snap jaw
            u = (f - 56) / 19.0
            set_loc(arm, "LowerTorso", 0.0, -0.04 * (1.0 - u), 0.0)
            set_rot(arm, "LowerTorso", 4.0, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 4.0, 0.0, 0.0)
            set_rot(arm, "Head", -6.0, 0.0, 0.0)
            set_rot(arm, "Jaw_Lower", 126.0 * (1.0 - u) + 12.0 * u, 0.0, 0.0)
            if f >= 68:
                set_tentacles_hidden(arm)
            else:
                set_tentacles_extended(arm, length_scale=max(0.08, 0.70 * (1.0 - u * 1.4)), phase=14.0, spread=0.3)
            set_rot(arm, "LeftUpperArm", -18.0, 0.0, 10.0)
            set_rot(arm, "LeftLowerArm", -20.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -18.0, 0.0, -10.0)
            set_rot(arm, "RightLowerArm", -20.0, 0.0, 0.0)

        curl_fingers(arm, "Left", 32.0 if f <= 56 else 18.0)
        curl_fingers(arm, "Right", 32.0 if f <= 56 else 18.0)
        set_rot(arm, "LeftUpperLeg", -16.0, 0.0, 8.0)
        set_rot(arm, "LeftLowerLeg", 28.0, 0.0, 0.0)
        set_rot(arm, "RightUpperLeg", -16.0, 0.0, -8.0)
        set_rot(arm, "RightLowerLeg", 28.0, 0.0, 0.0)
        for ti in range(1, 6):
            set_rot(arm, f"Tail_{ti:02d}", -10.0, 0.0, math.sin(f * 0.25 - ti * 0.5) * 14.0)
        key_all_bones(arm, f)
    return act


# =============================================================================
# 7. DEVOUR / JUMPSCARE KILL — 90 frames (3.0s one-shot)
#    Grabs victim's shoulders -> violent shake -> dislocates jaw 135° ->
#    tentacles erupt & wrap around camera edges -> lunges into camera & SNAPS SHUT!
# =============================================================================
def anim_07_devour_jumpscare(arm):
    act = begin_action(arm, "07_Kill_DevourJumpscare", 90)
    frames = [1, 8, 14, 19, 24, 29, 34, 42, 50, 58, 66, 70, 76, 90]
    for f in frames:
        reset_pose(arm)
        if f <= 12:
            # Lunge in & clamp both oversized clawed hands onto player's shoulders!
            u = (f - 1) / 11.0
            set_loc(arm, "LowerTorso", 0.0, -0.06, -0.20 * u)
            set_rot(arm, "LowerTorso", 16.0 * u, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 14.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -22.0 * u, 0.0, -8.0 * u)
            set_rot(arm, "Jaw_Lower", 20.0 + 25.0 * u, 0.0, 0.0)
            set_tentacles_hidden(arm)
            set_rot(arm, "LeftUpperArm", -88.0 * u, -16.0 * u, 12.0)
            set_rot(arm, "LeftLowerArm", -32.0 * u, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -88.0 * u, 16.0 * u, -12.0)
            set_rot(arm, "RightLowerArm", -32.0 * u, 0.0, 0.0)
            curl_fingers(arm, "Left", 62.0 * u)
            curl_fingers(arm, "Right", 62.0 * u)
        elif f <= 34:
            # VIOLENT SHOULDER SHAKE right in player's face!
            side_sign = 1.0 if (f % 10) < 5 else -1.0
            set_loc(arm, "LowerTorso", lx=side_sign * 0.06, ly=-0.06, lz=-0.22)
            set_rot(arm, "LowerTorso", 18.0, side_sign * 14.0, side_sign * 10.0)
            set_rot(arm, "UpperTorso", 14.0, side_sign * 12.0, side_sign * 8.0)
            set_rot(arm, "Head", -24.0, -side_sign * 14.0, side_sign * 18.0)
            set_rot(arm, "Jaw_Lower", 55.0 + 18.0 * abs(side_sign), 0.0, 0.0)
            set_tentacles_hidden(arm)
            set_rot(arm, "LeftUpperArm", -92.0, -20.0 + side_sign * 10.0, 8.0)
            set_rot(arm, "LeftLowerArm", -40.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -92.0, 20.0 + side_sign * 10.0, -8.0)
            set_rot(arm, "RightLowerArm", -40.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 72.0)
            curl_fingers(arm, "Right", 72.0)
        elif f <= 58:
            # DISLOCATE JAW TO 135° + TENTACLES ERUPT & WRAP AROUND CAMERA EDGES!
            u = (f - 34) / 24.0
            set_loc(arm, "LowerTorso", 0.0, -0.05, -0.24 - 0.14 * u)
            set_rot(arm, "LowerTorso", 22.0 + 10.0 * u, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 18.0 + 12.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -32.0 - 8.0 * u, 0.0, math.sin(u * 14.0) * 6.0)
            set_rot(arm, "Jaw_Lower", 68.0 + 34.0 * u, 0.0, 0.0)   # FULL DISLOCATED UNHINGE!
            set_loc(arm, "Jaw_Lower", 0.0, 0.06 * u, 0.09 * u)
            set_tentacles_extended(arm, length_scale=0.35 + 1.05 * u, phase=u * 9.0, spread=1.35, flare_camera=True)
            # Pull player's shoulders inward toward the gaping maw!
            set_rot(arm, "LeftUpperArm", -96.0, -28.0, 14.0)
            set_rot(arm, "LeftLowerArm", -64.0 * u - 30.0 * (1.0 - u), 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -96.0, 28.0, -14.0)
            set_rot(arm, "RightLowerArm", -64.0 * u - 30.0 * (1.0 - u), 0.0, 0.0)
            curl_fingers(arm, "Left", 75.0)
            curl_fingers(arm, "Right", 75.0)
        elif f <= 66:
            # Lunge directly into camera lens!
            set_loc(arm, "LowerTorso", 0.0, -0.02, -0.52)
            set_rot(arm, "LowerTorso", 34.0, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 28.0, 0.0, 0.0)
            set_rot(arm, "Head", -42.0, 0.0, 0.0)
            set_rot(arm, "Jaw_Lower", 104.0, 0.0, 0.0)
            set_loc(arm, "Jaw_Lower", 0.0, 0.065, 0.095)
            set_tentacles_extended(arm, length_scale=1.35, phase=12.0, spread=1.6, flare_camera=True)
            set_rot(arm, "LeftUpperArm", -104.0, -34.0, 18.0)
            set_rot(arm, "LeftLowerArm", -78.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -104.0, 34.0, -18.0)
            set_rot(arm, "RightLowerArm", -78.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 80.0)
            curl_fingers(arm, "Right", 80.0)
        else:
            # FRAME 70: SNAP JAW SHUT ON IMPACT! (Cut-to-black + blood/static cue!)
            set_loc(arm, "LowerTorso", 0.0, -0.02, -0.58)
            set_rot(arm, "LowerTorso", 36.0, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 30.0, 0.0, 0.0)
            set_rot(arm, "Head", -36.0, 0.0, 4.0 if f == 70 else 0.0)
            set_rot(arm, "Jaw_Lower", -12.0, 0.0, 0.0)  # VIOLENT BITE SHUT!
            set_tentacles_hidden(arm)
            set_rot(arm, "LeftUpperArm", -98.0, -38.0, 10.0)
            set_rot(arm, "LeftLowerArm", -84.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -98.0, 38.0, -10.0)
            set_rot(arm, "RightLowerArm", -84.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 85.0)
            curl_fingers(arm, "Right", 85.0)

        set_rot(arm, "LeftUpperLeg", -24.0, 0.0, 8.0)
        set_rot(arm, "LeftLowerLeg", 38.0, 0.0, 0.0)
        set_rot(arm, "RightUpperLeg", -24.0, 0.0, -8.0)
        set_rot(arm, "RightLowerLeg", 38.0, 0.0, 0.0)
        for ti in range(1, 6):
            set_rot(arm, f"Tail_{ti:02d}", -14.0, 0.0, math.sin(f * 0.4 - ti * 0.5) * 20.0)
        key_all_bones(arm, f)
    return act


# =============================================================================
# 8. "FRIENDLY STATUE" FAKE-OUT — 96 frames (3.2s one-shot)
#    Frames 1-54: Eerily frozen cheerful mascot wave pose in the dark.
#    Frames 55-64: SUDDEN violent neck-crack 52° snap!
#    Frames 65-96: Instant aggro predatory crouch transition!
# =============================================================================
def anim_08_friendly_statue(arm):
    act = begin_action(arm, "08_Fakeout_FriendlyStatue", 96)
    frames = [1, 52, 55, 58, 62, 70, 82, 96]
    for f in frames:
        reset_pose(arm)
        set_tentacles_hidden(arm)
        if f <= 52:
            # FROZEN CHEERFUL MASCOT WAVE (completely still robotic statue!)
            set_loc(arm, "LowerTorso", 0.0, 0.0, 0.0)
            set_rot(arm, "LowerTorso", -2.0, 8.0, -4.0)
            set_rot(arm, "UpperTorso", -4.0, 6.0, -6.0)
            set_rot(arm, "Head", -4.0, -10.0, -18.0)       # "Cute" cheerful tilt
            set_rot(arm, "Jaw_Lower", 10.0, 0.0, 0.0)       # Big frozen smile
            # Right arm raised high OUT TO THE SIDE in exaggerated friendly mascot wave!
            set_rot(arm, "RightUpperArm", -12.0, 10.0, -134.0)
            set_rot(arm, "RightLowerArm", -22.0, 0.0, -24.0)
            set_rot(arm, "RightHand", 6.0, 0.0, -14.0)
            curl_fingers(arm, "Right", 4.0)                 # Open waving hand
            # Left hand cheerily on hip
            set_rot(arm, "LeftUpperArm", 6.0, 0.0, 32.0)
            set_rot(arm, "LeftLowerArm", -64.0, 0.0, -24.0)
            curl_fingers(arm, "Left", 28.0)
            # Jaunty mascot stance
            set_rot(arm, "LeftUpperLeg", -8.0, 0.0, 8.0)
            set_rot(arm, "LeftLowerLeg", 10.0, 0.0, 0.0)
            set_rot(arm, "RightUpperLeg", 4.0, 0.0, -6.0)
            set_rot(arm, "RightLowerLeg", 6.0, 0.0, 0.0)
            for ti in range(1, 6):
                set_rot(arm, f"Tail_{ti:02d}", 4.0, 0.0, 8.0)
        elif f <= 62:
            # SUDDEN VIOLENT NECK-CRACK TWITCH! (Frames 55-62)
            snap_z = 52.0 if f in (55, 62) else 44.0
            set_loc(arm, "LowerTorso", 0.0, -0.02, 0.0)
            set_rot(arm, "LowerTorso", 2.0, 4.0, 2.0)
            set_rot(arm, "UpperTorso", 4.0, 2.0, 4.0)
            set_rot(arm, "Head", -12.0, 8.0, snap_z)        # VIOLENT 52° NECK CRACK!
            set_rot(arm, "Jaw_Lower", 48.0, 0.0, 0.0)
            set_rot(arm, "Eye_L", 8.0, 0.0, -6.0)
            set_rot(arm, "Eye_R", -6.0, 0.0, 8.0)
            # Wave arm drops lifelessly!
            set_rot(arm, "RightUpperArm", -18.0, 0.0, -34.0)
            set_rot(arm, "RightLowerArm", -12.0, 0.0, 0.0)
            curl_fingers(arm, "Right", 42.0)
            set_rot(arm, "LeftUpperArm", -12.0, 0.0, 14.0)
            set_rot(arm, "LeftLowerArm", -22.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 42.0)
            set_rot(arm, "LeftUpperLeg", -10.0, 0.0, 6.0)
            set_rot(arm, "LeftLowerLeg", 16.0, 0.0, 0.0)
            set_rot(arm, "RightUpperLeg", -8.0, 0.0, -6.0)
            set_rot(arm, "RightLowerLeg", 14.0, 0.0, 0.0)
        else:
            # INSTANT AGGRO PREDATORY CROUCH TRANSITION!
            u = (f - 62) / 34.0
            set_loc(arm, "LowerTorso", 0.0, -0.16 * u - 0.02, 0.0)
            set_rot(arm, "LowerTorso", 26.0 * u, 0.0, 0.0)
            set_rot(arm, "UpperTorso", 20.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -28.0 * u, 0.0, 52.0 * (1.0 - u))
            set_rot(arm, "Jaw_Lower", 48.0 + 44.0 * u, 0.0, 0.0)  # Drops wide open 92°
            set_rot(arm, "LeftUpperArm", -74.0 * u - 12.0 * (1.0 - u), -14.0 * u, 18.0)
            set_rot(arm, "LeftLowerArm", -34.0, 0.0, 0.0)
            set_rot(arm, "RightUpperArm", -74.0 * u - 18.0 * (1.0 - u), 14.0 * u, -18.0)
            set_rot(arm, "RightLowerArm", -34.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 52.0)
            curl_fingers(arm, "Right", 52.0)
            set_rot(arm, "LeftUpperLeg", -32.0 * u - 10.0 * (1.0 - u), 0.0, 8.0)
            set_rot(arm, "LeftLowerLeg", 48.0 * u + 16.0 * (1.0 - u), 0.0, 0.0)
            set_rot(arm, "RightUpperLeg", -26.0 * u - 8.0 * (1.0 - u), 0.0, -8.0)
            set_rot(arm, "RightLowerLeg", 40.0 * u + 14.0 * (1.0 - u), 0.0, 0.0)
            for ti in range(1, 6):
                set_rot(arm, f"Tail_{ti:02d}", -12.0, 0.0, -18.0 * u)
        key_all_bones(arm, f)
    return act


# =============================================================================
# 9. STUN / RECOIL — 60 frames (2.0s one-shot)
#    Triggered by bright flashlight: shrieks, covers oversized eyes with left hand,
#    flails right arm wildly, tentacles violently retract into mouth!
# =============================================================================
def anim_09_stun_recoil(arm):
    act = begin_action(arm, "09_Stun_Recoil", 60)
    frames = [1, 6, 12, 20, 28, 36, 44, 52, 60]
    for f in frames:
        reset_pose(arm)
        if f <= 12:
            # Flash hit! Shriek & tentacles rapidly retract into throat
            u = (f - 1) / 11.0
            set_loc(arm, "LowerTorso", 0.0, -0.05, 0.14 * u)
            set_rot(arm, "LowerTorso", -12.0 * u, -10.0 * u, -6.0 * u)
            set_rot(arm, "UpperTorso", -22.0 * u, -8.0 * u, -8.0 * u)
            set_rot(arm, "Head", -24.0 * u, 16.0 * u, 18.0 * u)
            set_rot(arm, "Jaw_Lower", 108.0 * u + 14.0 * (1.0 - u), 0.0, 0.0)  # Shriek!
            if f <= 6:
                # Rapidly retracting tentacles recoiling from bright light
                set_tentacles_extended(arm, length_scale=max(0.1, 0.85 * (1.0 - u * 1.6)), phase=f * 1.2, spread=0.8)
            else:
                set_tentacles_hidden(arm)
            # Left arm shoots up to cover bulging eyes!
            set_rot(arm, "LeftUpperArm", -118.0 * u, -24.0 * u, 28.0 * u)
            set_rot(arm, "LeftLowerArm", -92.0 * u, 0.0, -24.0 * u)
            curl_fingers(arm, "Left", 22.0)
            # Right arm flails outward
            set_rot(arm, "RightUpperArm", -64.0 * u, 16.0, -56.0 * u)
            set_rot(arm, "RightLowerArm", -28.0 * u, 0.0, 0.0)
            curl_fingers(arm, "Right", 12.0)
        elif f <= 44:
            # Blinded stagger — left hand shields eyes, right arm flails frantically!
            flail = math.sin((f - 12) * 0.65)
            set_loc(arm, "LowerTorso", lx=flail * 0.05, ly=-0.08, lz=0.18)
            set_rot(arm, "LowerTorso", -10.0, -12.0 + flail * 10.0, -6.0 + flail * 6.0)
            set_rot(arm, "UpperTorso", -18.0, -10.0 + flail * 12.0, -6.0)
            set_rot(arm, "Head", -18.0 + flail * 6.0, 22.0, 20.0 + flail * 8.0)
            set_rot(arm, "Jaw_Lower", 88.0 + 18.0 * abs(flail), 0.0, 0.0)
            set_tentacles_hidden(arm)
            # Left hand firmly shielding oversized eyes
            set_rot(arm, "LeftUpperArm", -124.0, -32.0, 26.0)
            set_rot(arm, "LeftLowerArm", -98.0, 0.0, -28.0)
            set_rot(arm, "LeftHand", 18.0, 0.0, 0.0)
            curl_fingers(arm, "Left", 18.0)
            # Right arm flailing wildly!
            set_rot(arm, "RightUpperArm", -74.0 + flail * 38.0, 22.0, -48.0 - flail * 28.0)
            set_rot(arm, "RightLowerArm", -34.0 - flail * 28.0, 0.0, 0.0)
            curl_fingers(arm, "Right", 10.0 + 25.0 * abs(flail))
        else:
            # Angry recovery snapping back toward player
            u = (f - 44) / 16.0
            set_loc(arm, "LowerTorso", 0.0, -0.06 * (1.0 - u), 0.18 * (1.0 - u))
            set_rot(arm, "LowerTorso", -10.0 * (1.0 - u) + 8.0 * u, 0.0, 0.0)
            set_rot(arm, "UpperTorso", -18.0 * (1.0 - u) + 8.0 * u, 0.0, 0.0)
            set_rot(arm, "Head", -18.0 * (1.0 - u) - 8.0 * u, 22.0 * (1.0 - u), 20.0 * (1.0 - u))
            set_rot(arm, "Jaw_Lower", 88.0 * (1.0 - u) + 22.0 * u, 0.0, 0.0)
            set_tentacles_hidden(arm)
            set_rot(arm, "LeftUpperArm", -124.0 * (1.0 - u) - 18.0 * u, -32.0 * (1.0 - u), 26.0 * (1.0 - u) + 10.0 * u)
            set_rot(arm, "LeftLowerArm", -98.0 * (1.0 - u) - 22.0 * u, 0.0, -28.0 * (1.0 - u))
            set_rot(arm, "RightUpperArm", -74.0 * (1.0 - u) - 18.0 * u, 22.0 * (1.0 - u), -48.0 * (1.0 - u) - 10.0 * u)
            set_rot(arm, "RightLowerArm", -34.0 * (1.0 - u) - 22.0 * u, 0.0, 0.0)
            curl_fingers(arm, "Left", 28.0)
            curl_fingers(arm, "Right", 28.0)

        set_rot(arm, "LeftUpperLeg", -16.0, 0.0, 6.0)
        set_rot(arm, "LeftLowerLeg", 24.0, 0.0, 0.0)
        set_rot(arm, "RightUpperLeg", 12.0 if f <= 44 else -10.0, 0.0, -6.0)
        set_rot(arm, "RightLowerLeg", 20.0, 0.0, 0.0)
        for ti in range(1, 6):
            set_rot(arm, f"Tail_{ti:02d}", 10.0, 0.0, math.sin(f * 0.5) * 18.0)
        key_all_bones(arm, f)
    return act


def build_all_animations():
    arm = get_armature()
    builders = [
        anim_01_idle,
        anim_02_patrol_walk,
        anim_03_chase_sprint,
        anim_04_stalk_crawl,
        anim_05_claw_swipe,
        anim_06_tentacle_grab,
        anim_07_devour_jumpscare,
        anim_08_friendly_statue,
        anim_09_stun_recoil,
    ]
    created = []
    # Clear old NLA tracks so export is clean
    if arm.animation_data:
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)

    for fn in builders:
        act = fn(arm)
        # Push to an NLA track (muted) so FBX NLA export includes EVERY single action!
        tr = arm.animation_data.nla_tracks.new()
        tr.name = act.name
        strip = tr.strips.new(act.name, 1, act)
        strip.action_frame_start = act.frame_range[0]
        strip.action_frame_end = act.frame_range[1]
        tr.mute = True
        created.append({
            "name": act.name,
            "frames": [int(act.frame_range[0]), int(act.frame_range[1])],
        })

    # Leave Idle active in viewport on frame 1 so the model looks clean in Blender
    idle_act = bpy.data.actions["01_Idle_Uncanny"]
    arm.animation_data.action = idle_act
    if hasattr(idle_act, "slots") and len(idle_act.slots) > 0:
        arm.animation_data.action_slot = idle_act.slots[0]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 120
    bpy.context.scene.frame_set(1)

    return {"actions_created": len(created), "actions": created}


result = build_all_animations()
