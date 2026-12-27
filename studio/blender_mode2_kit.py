#!/usr/bin/env python3
"""
Blender Mode 2 Peak-CG Cinema Kit (`studio/blender_mode2_kit.py`).

Import directly inside any headless Blender 4.2 scene script (auto-bundled by `pack-cloud`!).
Closes the visual quality gap between basic procedural 3D and studio CG:
  1. Cinema Camera Rig with real Depth-of-Field (tracked Focus Empty), Cycles Motion Blur,
     organic handheld micro-shake, and anti-static dynamic camera choreography.
  2. Auto-normalized CC0 `.glb` prop/vehicle/environment importer + dynamic X-Ray glass toggle.
  3. Mixamo / Plask / DeepMotion rigged `.glb`/`.fbx` human character importer (preserves Armature
     actions, auto-scales to 1.75m human height, grounds feet to z=0, adds subtle skin SSS).
  4. Upgraded roadside & studio environment builders (real W-beam steel highway guardrails,
     reflector posts, curbs, street lamps, multi-cluster organic trees, or CC0 `.glb` trees).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

import bpy
from mathutils import Euler, Vector


def setup_peak_cycles_scene(
    fps: int = 24,
    total_frames: int = 480,
    width: int = 1080,
    height: int = 1920,
    exposure: float = -0.10,
    motion_blur: bool = True,
    shutter: float = 0.35,
):
    """Initialize a clean AgX-Punchy 1080x1920 scene with Cycles Motion Blur enabled."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = shutter
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = exposure
    return scene


def load_polyhaven_hdri(hdr_path: str | Path, strength: float = 1.0, rot_z_deg: float = 0.0):
    """Attach a real CC0 Poly Haven HDRI sky to the World shader with Z-rotation control."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("CinemaWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(hdr_path), check_existing=True)

    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
    texcoord = nt.nodes.new("ShaderNodeTexCoord")

    nt.links.new(texcoord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def setup_cinema_camera(
    name: str = "CinemaCam",
    lens_mm: float = 38.0,
    use_dof: bool = True,
    fstop: float = 2.8,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Create a Cinema Camera paired with an animated Focus/Track Target Empty for real Bokeh DoF."""
    target = bpy.data.objects.new(f"{name}_Target", None)
    target.empty_display_type = "PLAIN_AXES"
    target.empty_display_size = 0.4
    bpy.context.collection.objects.link(target)

    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = use_dof
    cam_data.dof.focus_object = target
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.aperture_blades = 7

    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    return cam_obj, target


def animate_dynamic_shot(
    cam_obj: bpy.types.Object,
    target_obj: bpy.types.Object,
    f_start: int,
    f_end: int,
    pos_start: tuple[float, float, float],
    pos_end: tuple[float, float, float],
    look_start: tuple[float, float, float],
    look_end: tuple[float, float, float],
    lens_start: float = 38.0,
    lens_end: float = 42.0,
    fstop: float = 2.8,
    handheld_amp: float = 0.018,
    impact_frame: int | None = None,
    impact_strength: float = 0.08,
):
    """
    Keyframe a non-static cinematic camera shot with smooth interpolation,
    focal-length breathing, organic handheld micro-shake, and optional impact punch!
    """
    cam_data = cam_obj.data
    span = max(1, f_end - f_start)
    # Sample every 4 frames for organic non-robotic curve + micro-shake (and exact cut endpoints)
    sample_frames = sorted(set([f_start, f_end] + list(range(f_start, f_end + 1, 4))))
    if impact_frame is not None and f_start <= impact_frame <= f_end:
        sample_frames = sorted(set(sample_frames + list(range(impact_frame, min(f_end, impact_frame + 10)))))

    for f in sample_frames:
        u = (f - f_start) / span
        # Smooth cubic ease-in-out
        t = u * u * (3.0 - 2.0 * u)

        sx = (math.sin(f * 0.41) * 0.6 + math.sin(f * 1.13) * 0.4) * handheld_amp
        sy = (math.cos(f * 0.37) * 0.6 + math.sin(f * 0.89) * 0.4) * handheld_amp
        sz = (math.sin(f * 0.53) * 0.5 + math.cos(f * 1.27) * 0.5) * handheld_amp * 0.7

        if impact_frame is not None and impact_frame <= f <= impact_frame + 10:
            decay = 1.0 - (f - impact_frame) / 10.0
            sx += math.sin((f - impact_frame) * 3.7) * impact_strength * decay
            sz += math.cos((f - impact_frame) * 4.3) * impact_strength * decay

        cam_obj.location = (
            pos_start[0] + (pos_end[0] - pos_start[0]) * t + sx,
            pos_start[1] + (pos_end[1] - pos_start[1]) * t + sy,
            pos_start[2] + (pos_end[2] - pos_start[2]) * t + sz,
        )
        cam_obj.keyframe_insert("location", frame=f)

        target_obj.location = (
            look_start[0] + (look_end[0] - look_start[0]) * t,
            look_start[1] + (look_end[1] - look_start[1]) * t,
            look_start[2] + (look_end[2] - look_start[2]) * t,
        )
        target_obj.keyframe_insert("location", frame=f)

        cam_data.lens = lens_start + (lens_end - lens_start) * t
        cam_data.keyframe_insert("lens", frame=f)
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.keyframe_insert("aperture_fstop", frame=f)


def set_visibility_recursive(root: bpy.types.Object, frame: int, visible: bool):
    """Hide/unhide a parent AND all recursive children cleanly (fixes Blender Empty visibility gotcha)."""
    for obj in [root] + list(root.children_recursive):
        obj.hide_viewport = not visible
        obj.hide_render = not visible
        obj.keyframe_insert("hide_viewport", frame=frame)
        obj.keyframe_insert("hide_render", frame=frame)
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                if fc.data_path in ("hide_viewport", "hide_render"):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def _world_bounds(objs: Iterable[bpy.types.Object]) -> tuple[Vector, Vector]:
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for obj in objs:
        if obj.type != "MESH" or not obj.bound_box:
            continue
        for corner in obj.bound_box:
            w = obj.matrix_world @ Vector(corner)
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)
    return mn, mx


def import_glb_normalized(
    glb_path: str | Path,
    name: str,
    target_length: float = 4.9,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_z_deg: float = 0.0,
) -> bpy.types.Object:
    """Import any CC0 `.glb` prop/vehicle/tree, center X/Y, ground bottom at Z=0, scale cleanly."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    imported = [o for o in bpy.data.objects if o not in before]
    top_level = [o for o in imported if o.parent is None]

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in top_level:
        o.parent = root

    bpy.context.view_layer.update()
    mn, mx = _world_bounds(imported)
    size = mx - mn
    max_dim = max(size.x, size.y, size.z, 1e-4)
    scale = target_length / max_dim
    root.scale = (scale, scale, scale)
    bpy.context.view_layer.update()

    mn2, mx2 = _world_bounds(imported)
    center = (mn2 + mx2) * 0.5
    root.location = (
        location[0] - center.x,
        location[1] - center.y,
        location[2] - mn2.z,
    )
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    bpy.context.view_layer.update()
    return root


def import_mixamo_character(
    char_path: str | Path,
    name: str = "HeroHuman",
    target_height_m: float = 1.75,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_z_deg: float = 0.0,
    frame_offset: int = 0,
    skin_sss: float = 0.18,
) -> bpy.types.Object:
    """
    Import a rigged & animated human `.glb` or `.fbx` from Mixamo / Plask / DeepMotion.
    Preserves Armature animation keyframes, scales to real human height, grounds feet at z=0,
    and upgrades skin materials with subtle Cycles subsurface scattering.
    """
    p = Path(char_path)
    before = set(bpy.data.objects)
    if p.suffix.lower() == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(p), automatic_bone_orientation=True)
    else:
        bpy.ops.import_scene.gltf(filepath=str(p))

    imported = [o for o in bpy.data.objects if o not in before]
    top_level = [o for o in imported if o.parent is None]

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in top_level:
        o.parent = root

    bpy.context.view_layer.update()
    mn, mx = _world_bounds(imported)
    height = max(0.01, mx.z - mn.z)
    scale = target_height_m / height
    root.scale = (scale, scale, scale)
    bpy.context.view_layer.update()

    mn2, mx2 = _world_bounds(imported)
    center = (mn2 + mx2) * 0.5
    root.location = (location[0] - center.x, location[1] - center.y, location[2] - mn2.z)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")

    # Shift animation timing if requested & add natural skin SSS
    for o in imported:
        if frame_offset and o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.co.x += frame_offset
                    kp.handle_left.x += frame_offset
                    kp.handle_right.x += frame_offset
        if o.type == "MESH" and o.data:
            for mat in o.data.materials:
                if mat and mat.use_nodes and any(k in mat.name.lower() for k in ("skin", "body", "head", "face")):
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            if "Subsurface Weight" in node.inputs:
                                node.inputs["Subsurface Weight"].default_value = skin_sss
                            elif "Subsurface" in node.inputs:
                                node.inputs["Subsurface"].default_value = skin_sss
    return root


def build_detailed_highway_props(
    road_half_width: float = 5.6,
    length: float = 110.0,
    tree_glb: str | Path | None = None,
) -> bpy.types.Object:
    """
    Replace basic low-poly cones with studio-grade roadside realism:
    - Galvanized steel W-beam highway guardrails + I-beam posts + glowing orange/white reflectors
    - Concrete road curbs
    - Curved overhead highway street lamps
    - Either real CC0 `.glb` trees (if `tree_glb` provided) OR multi-cluster organic foliage trees
    """
    env_root = bpy.data.objects.new("DetailedHighwayProps", None)
    bpy.context.collection.objects.link(env_root)

    # Materials
    def make_mat(name, color, metallic=0.0, rough=0.5, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if emit and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        return m

    mat_steel = make_mat("GuardrailSteel", (0.58, 0.62, 0.66), metallic=0.88, rough=0.34)
    mat_curb = make_mat("ConcreteCurb", (0.52, 0.51, 0.49), metallic=0.0, rough=0.84)
    mat_refl = make_mat("ReflectorOrange", (0.98, 0.42, 0.04), metallic=0.1, rough=0.2, emit=(1.0, 0.42, 0.05), emit_str=2.2)
    mat_lamp = make_mat("StreetLampPole", (0.28, 0.30, 0.34), metallic=0.82, rough=0.32)
    mat_bulb = make_mat("StreetLampGlow", (1.0, 0.94, 0.84), emit=(1.0, 0.92, 0.78), emit_str=5.5)
    mat_bark = make_mat("OrganicBark", (0.22, 0.14, 0.09), rough=0.92)
    mat_leaf1 = make_mat("FoliageDeep", (0.09, 0.24, 0.09), rough=0.78)
    mat_leaf2 = make_mat("FoliageMid", (0.14, 0.34, 0.12), rough=0.74)

    for side in (-1, 1):
        gx = side * (road_half_width + 0.55)
        # Concrete curb
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side * (road_half_width + 0.15), 0.0, 0.09))
        curb = bpy.context.active_object
        curb.scale = (0.32, length, 0.18)
        curb.data.materials.append(mat_curb)
        curb.parent = env_root

        # Galvanized W-beam steel guardrail
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx, 0.0, 0.62))
        rail = bpy.context.active_object
        rail.scale = (0.10, length, 0.28)
        rail.data.materials.append(mat_steel)
        rail.parent = env_root

        # Support posts + reflector tabs every 4.5m
        y_vals = [(-length * 0.48) + i * 4.5 for i in range(int(length / 4.5))]
        for idx, y in enumerate(y_vals):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx + side * 0.07, y, 0.38))
            post = bpy.context.active_object
            post.scale = (0.11, 0.11, 0.76)
            post.data.materials.append(mat_steel)
            post.parent = env_root

            if idx % 2 == 0:
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx - side * 0.06, y, 0.65))
                ref = bpy.context.active_object
                ref.scale = (0.03, 0.14, 0.07)
                ref.data.materials.append(mat_refl)
                ref.parent = env_root

        # Overhead highway street lamps every 18m
        for y in range(-int(length * 0.4), int(length * 0.45), 18):
            lx = side * (road_half_width + 1.15)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.085, depth=6.4, location=(lx, y, 3.2))
            pole = bpy.context.active_object
            pole.data.materials.append(mat_lamp)
            pole.parent = env_root

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx - side * 0.85, y, 6.28))
            arm = bpy.context.active_object
            arm.scale = (1.85, 0.10, 0.10)
            arm.data.materials.append(mat_lamp)
            arm.parent = env_root

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx - side * 1.65, y, 6.18))
            head = bpy.context.active_object
            head.scale = (0.48, 0.24, 0.08)
            head.data.materials.append(mat_bulb)
            head.parent = env_root

        # Organic multi-cluster trees (or imported CC0 .glb trees!)
        for ti, y in enumerate(range(-int(length * 0.44), int(length * 0.46), 7)):
            tx = side * (road_half_width + 3.4 + ((ti * 17) % 9) * 0.85)
            tscale = 0.85 + ((ti * 13) % 7) * 0.11
            if tree_glb and Path(tree_glb).is_file():
                t_obj = import_glb_normalized(
                    tree_glb,
                    name=f"TreeGLB_{side}_{ti}",
                    target_length=5.5 * tscale,
                    location=(tx, float(y), 0.0),
                    rot_z_deg=(ti * 73) % 360,
                )
                t_obj.parent = env_root
            else:
                # Organic sculpted multi-cluster canopy (far more realistic than flat single cones!)
                bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.22 * tscale, depth=2.6 * tscale, location=(tx, y, 1.3 * tscale))
                trunk = bpy.context.active_object
                trunk.data.materials.append(mat_bark)
                trunk.parent = env_root
                clusters = [
                    (0.0, 0.0, 3.4, 1.55),
                    (0.75, 0.45, 2.8, 1.15),
                    (-0.70, -0.40, 2.9, 1.18),
                    (0.35, -0.65, 3.6, 1.05),
                    (-0.45, 0.55, 3.8, 1.02),
                    (0.0, 0.0, 4.4, 0.92),
                ]
                for ci, (ox, oy, oz, r) in enumerate(clusters):
                    bpy.ops.mesh.primitive_ico_sphere_add(
                        subdivisions=2,
                        radius=r * tscale,
                        location=(tx + ox * tscale, y + oy * tscale, oz * tscale),
                    )
                    fol = bpy.context.active_object
                    fol.scale = (1.0, 1.0, 0.82)
                    bpy.ops.object.shade_smooth()
                    fol.data.materials.append(mat_leaf1 if ci % 2 == 0 else mat_leaf2)
                    fol.parent = env_root

    return env_root


def setup_three_point_rim_lighting(
    target_loc: tuple[float, float, float] = (0.0, 0.0, 0.9),
    key_energy: float = 4.2,
    fill_energy: float = 180.0,
    rim_energy: float = 650.0,
    rim_color: tuple[float, float, float] = (0.58, 0.86, 1.0),
) -> bpy.types.Object:
    """
    Create a calibrated Zack-D.-style 3-Point Studio Rim Lighting Rig:
    - Warm directional Key Sun (5500K, soft shadow angle)
    - Wide soft Area Fill light (prevents muddy black undersides)
    - Strong Back Rim Area light (separates hero silhouettes cleanly on phone screens)
    """
    rig = bpy.data.objects.new("ThreePointRimRig", None)
    bpy.context.collection.objects.link(rig)

    aim = bpy.data.objects.new("LightAimTarget", None)
    aim.location = target_loc
    bpy.context.collection.objects.link(aim)
    aim.parent = rig

    def _add_light(name, ltype, loc, energy, color, size=2.5, angle_deg=2.2):
        ld = bpy.data.lights.new(name=name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "SUN":
            ld.angle = math.radians(angle_deg)
        elif ltype == "AREA":
            ld.size = size
        obj = bpy.data.objects.new(name=name, object_data=ld)
        obj.location = loc
        bpy.context.collection.objects.link(obj)
        obj.parent = rig
        tr = obj.constraints.new(type="TRACK_TO")
        tr.target = aim
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
        return obj

    tx, ty, tz = target_loc
    _add_light("KeySun", "SUN", (tx + 6.0, ty - 5.0, tz + 8.0), key_energy, (1.0, 0.96, 0.90), angle_deg=2.0)
    _add_light("SoftFill", "AREA", (tx - 5.5, ty - 4.0, tz + 3.2), fill_energy, (0.86, 0.92, 1.0), size=4.5)
    _add_light("StudioRim", "AREA", (tx - 2.5, ty + 6.5, tz + 3.8), rim_energy, rim_color, size=3.2)
    return rig


def make_fresnel_xray_material(
    name: str = "FresnelXRayGlass",
    rim_color: tuple[float, float, float] = (0.45, 0.88, 1.0),
    tint_color: tuple[float, float, float] = (0.72, 0.90, 1.0),
    base_opacity: float = 0.16,
    rim_strength: float = 3.2,
    fresnel_blend: float = 0.35,
) -> bpy.types.Material:
    """
    Create a crisp Cycles Fresnel-Rim Frosted X-Ray Glass Shader:
    transparent interior (base_opacity) with bright edge-only Fresnel rim glow
    so hero silhouettes stay sharp while internal mechanisms pop inside.
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = fresnel_blend

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint_color, 1.0)

    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (*tint_color, 1.0)
    gloss.inputs["Roughness"].default_value = 0.18

    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*rim_color, 1.0)
    emit.inputs["Strength"].default_value = rim_strength

    # Base frosted glass mix
    mix_base = nt.nodes.new("ShaderNodeMixShader")
    mix_base.inputs["Fac"].default_value = base_opacity
    nt.links.new(transp.outputs["BSDF"], mix_base.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_base.inputs[2])

    # Layer Fresnel rim glow strictly along grazing edges
    mix_rim = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix_rim.inputs["Fac"])
    nt.links.new(mix_base.outputs["Shader"], mix_rim.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_rim.inputs[2])
    nt.links.new(mix_rim.outputs["Shader"], out.inputs["Surface"])
    return mat


def apply_tactile_pbr_preset(
    mat: bpy.types.Material,
    roughness: float = 0.34,
    sss_weight: float = 0.20,
    coat_weight: float = 0.35,
) -> None:
    """Apply Zack-D.-style tactile figurine realism (controlled roughness + subtle SSS + coat)."""
    if not mat or not mat.use_nodes:
        return
    for node in mat.node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            if "Roughness" in node.inputs and not node.inputs["Roughness"].is_linked:
                node.inputs["Roughness"].default_value = roughness
            if "Subsurface Weight" in node.inputs:
                node.inputs["Subsurface Weight"].default_value = sss_weight
            elif "Subsurface" in node.inputs:
                node.inputs["Subsurface"].default_value = sss_weight
            if "Coat Weight" in node.inputs:
                node.inputs["Coat Weight"].default_value = coat_weight
            elif "Clearcoat" in node.inputs:
                node.inputs["Clearcoat"].default_value = coat_weight


def set_snappy_ease_out(obj: bpy.types.Object, data_path_prefix: str | None = None) -> None:
    """
    Upgrade linear/default keyframes to snappy ease-out Bezier motion curves
    so mechanical reveals, drops, and camera snaps land with tactile weight.
    """
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if data_path_prefix and not fc.data_path.startswith(data_path_prefix):
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.easing = "EASE_OUT"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"

