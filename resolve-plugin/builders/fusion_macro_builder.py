"""
UltraOP Fusion Macro Builder
Generates clean, DaVinci Resolve 21-compatible Fusion .setting macros with:
- AnimCurves (LUTLookup + LUTBezier) duration-adaptive easing
- Edge Handling (Edges = 3 Mirror default) to prevent black borders
- Optical Motion Blur controls
- Clean Inspector InstanceInputs (never exposing messy raw internal graphs)
- Matching 104x58 Resolve icons & 360x202 Asset Browser previews
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from thumb_renderer import render_preset_thumbnail


def _safe_op_id(text: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9_]", "", text.replace(" ", "_").replace("-", "_"))
    if not clean or not clean[0].isalpha():
        clean = "UO_" + clean
    return clean[:48]


def _lut_bezier(name: str, p0: float = 0.0, p1: float = 1.0) -> str:
    return f"""\t\t\t\t{name} = LUTBezier {{
\t\t\t\t\tKeyColorSplines = {{
\t\t\t\t\t\t[0] = {{
\t\t\t\t\t\t\t[0] = {{ {p0}, RH = {{ 0.333333333333333, 0.333333333333333 }}, Flags = {{ Linear = true }} }},
\t\t\t\t\t\t\t[1] = {{ {p1}, LH = {{ 0.666666666666667, 0.666666666666667 }}, Flags = {{ Linear = true }} }}
\t\t\t\t\t\t}}
\t\t\t\t\t}},
\t\t\t\t\tSplineColor = {{ Red = 255, Green = 255, Blue = 255 }},
\t\t\t\t}},"""


def _anim_curve(
    name: str,
    ease_in: str = "Cubic",
    ease_out: str = "Cubic",
    scale: float = 1.0,
    offset: float = 0.0,
    mirror: int = 0,
    invert: int = 0,
    time_scale: float = 1.0,
    time_offset: float = 0.0,
    source: str = "Duration",
) -> str:
    lookup_name = f"{name}Lookup"
    return f"""\t\t\t\t{name} = LUTLookup {{
\t\t\t\t\tCtrlWZoom = false,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ Value = FuID {{ "{source}" }}, }},
\t\t\t\t\t\tCurve = Input {{ Value = FuID {{ "Easing" }}, }},
\t\t\t\t\t\tEaseIn = Input {{ Value = FuID {{ "{ease_in}" }}, }},
\t\t\t\t\t\tEaseOut = Input {{ Value = FuID {{ "{ease_out}" }}, }},
\t\t\t\t\t\tLookup = Input {{
\t\t\t\t\t\t\tSourceOp = "{lookup_name}",
\t\t\t\t\t\t\tSource = "Value",
\t\t\t\t\t\t}},
\t\t\t\t\t\tMirror = Input {{ Value = {mirror}, }},
\t\t\t\t\t\tInvert = Input {{ Value = {invert}, }},
\t\t\t\t\t\tScale = Input {{ Value = {scale}, }},
\t\t\t\t\t\tOffset = Input {{ Value = {offset}, }},
\t\t\t\t\t\tTimeScale = Input {{ Value = {time_scale}, }},
\t\t\t\t\t\tTimeOffset = Input {{ Value = {time_offset}, }},
\t\t\t\t\t}},
\t\t\t\t}},
{_lut_bezier(lookup_name)}"""


def build_camera_motion_macro(spec: dict[str, Any]) -> str:
    """Build a Camera Movement, Camera Shake, or Object Animation Effect macro."""
    op = _safe_op_id(spec["id"])
    mode = spec["topology"]
    ease_in = spec.get("ease_in", "Cubic")
    ease_out = spec.get("ease_out", "Cubic")
    zoom_scale = spec.get("zoom_scale", 0.25)
    zoom_offset = spec.get("zoom_offset", 1.0)
    mirror = spec.get("mirror", 0)
    invert = spec.get("invert", 0)
    time_scale = spec.get("time_scale", 1.0)
    angle_scale = spec.get("angle_scale", 0.0)
    pan_x = spec.get("pan_x", 0.0)
    pan_y = spec.get("pan_y", 0.0)
    shake_strength = spec.get("shake_strength", 0.0)
    shake_speed = spec.get("shake_speed", 0.5)
    shake_rot = spec.get("shake_rot", 0.05)
    shake_rand = spec.get("shake_rand", 0.8)
    motion_blur = spec.get("motion_blur", 1)
    shutter = spec.get("shutter", 180)
    edges = spec.get("edges", 3)  # 3 = Mirror (no black borders)
    dir_blur = spec.get("dir_blur", 0.0)
    prism = spec.get("prism", 0.0)

    # Build clean Inspector inputs
    inputs_lua = [
        '\t\t\t\tMainInput1 = InstanceInput { SourceOp = "CamXf", Source = "Input", },',
        f'\t\t\t\tInputZoomScale = InstanceInput {{ SourceOp = "AnimZoom", Source = "Scale", Name = "Intensity / Zoom Delta", Default = {zoom_scale}, }},',
        f'\t\t\t\tInputSpeed = InstanceInput {{ SourceOp = "AnimZoom", Source = "TimeScale", Name = "Animation Speed", Default = {time_scale}, }},',
        '\t\t\t\tInputEaseIn = InstanceInput { SourceOp = "AnimZoom", Source = "EaseIn", Name = "Ease In", },',
        '\t\t\t\tInputEaseOut = InstanceInput { SourceOp = "AnimZoom", Source = "EaseOut", Name = "Ease Out", },',
        '\t\t\t\tInputPivot = InstanceInput { SourceOp = "CamXf", Source = "Pivot", Name = "Pivot Point", },',
        '\t\t\t\tInputCenter = InstanceInput { SourceOp = "CamXf", Source = "Center", Name = "Target Position", },',
        f'\t\t\t\tInputEdges = InstanceInput {{ SourceOp = "CamXf", Source = "Edges", Name = "Edge Handling (3=Mirror)", Default = {edges}, }},',
        f'\t\t\t\tInputBlur = InstanceInput {{ SourceOp = "CamXf", Source = "MotionBlur", Name = "Motion Blur", Default = {motion_blur}, }},',
        f'\t\t\t\tInputShutter = InstanceInput {{ SourceOp = "CamXf", Source = "ShutterAngle", Name = "Shutter Angle", Default = {shutter}, }},',
    ]

    tools_lua = [
        _anim_curve("AnimZoom", ease_in=ease_in, ease_out=ease_out, scale=zoom_scale, offset=zoom_offset, mirror=mirror, invert=invert, time_scale=time_scale),
        _anim_curve("AnimAngle", ease_in=ease_in, ease_out=ease_out, scale=angle_scale, offset=0.0, mirror=mirror, invert=invert, time_scale=time_scale),
    ]

    # Pan expression or animated center
    center_block = ""
    if abs(pan_x) > 1e-5 or abs(pan_y) > 1e-5:
        tools_lua.append(_anim_curve("AnimPan", ease_in=ease_in, ease_out=ease_out, scale=1.0, offset=0.0, mirror=mirror, invert=invert, time_scale=time_scale))
        center_block = f'\t\t\t\t\t\tCenter = Input {{ Expression = "Point(0.5 + ({pan_x}) * (1 - AnimPan.Value), 0.5 + ({pan_y}) * (1 - AnimPan.Value))", }},'

    cam_xf_size = '\t\t\t\t\t\tSize = Input { SourceOp = "AnimZoom", Source = "Value", },'
    if mode == "dolly":
        # Dolly zoom counter-scales foreground vs optical prism
        prism = max(prism, 0.04)

    tools_lua.append(f"""\t\t\t\tCamXf = Transform {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
{cam_xf_size}
{center_block}
\t\t\t\t\t\tAngle = Input {{ SourceOp = "AnimAngle", Source = "Value", }},
\t\t\t\t\t\tEdges = Input {{ Value = {edges}, }},
\t\t\t\t\t\tMotionBlur = Input {{ Value = {motion_blur}, }},
\t\t\t\t\t\tQuality = Input {{ Value = 4, }},
\t\t\t\t\t\tShutterAngle = Input {{ Value = {shutter}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 16 }}, }},
\t\t\t\t}},""")

    last_op = "CamXf"

    if shake_strength > 0.0 or mode == "shake":
        inputs_lua.extend([
            f'\t\t\t\tInputShakeStrength = InstanceInput {{ SourceOp = "CamShake", Source = "OverallStrength", Name = "Shake Intensity", Default = {shake_strength}, }},',
            f'\t\t\t\tInputShakeSpeed = InstanceInput {{ SourceOp = "CamShake", Source = "Speed", Name = "Shake Frequency", Default = {shake_speed}, }},',
            f'\t\t\t\tInputShakeRot = InstanceInput {{ SourceOp = "CamShake", Source = "RotationDeviation", Name = "Shake Rotation", Default = {shake_rot}, }},',
            f'\t\t\t\tInputShakeRand = InstanceInput {{ SourceOp = "CamShake", Source = "Randomness", Name = "Random Seed / Chaos", Default = {shake_rand}, }},',
        ])
        tools_lua.append(_anim_curve("AnimShakeEnv", ease_in="Expo", ease_out="Expo", scale=shake_strength, offset=0.0, mirror=spec.get("shake_mirror", 0), invert=spec.get("shake_invert", 0), time_scale=time_scale))
        tools_lua.append(f"""\t\t\t\tCamShake = CameraShake {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tOverallStrength = Input {{ SourceOp = "AnimShakeEnv", Source = "Value", }},
\t\t\t\t\t\tSpeed = Input {{ Value = {shake_speed}, }},
\t\t\t\t\t\tRotationDeviation = Input {{ Value = {shake_rot}, }},
\t\t\t\t\t\tRandomness = Input {{ Value = {shake_rand}, }},
\t\t\t\t\t\tEdges = Input {{ Value = {edges}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 140, 16 }}, }},
\t\t\t\t}},""")
        last_op = "CamShake"

    if dir_blur > 0.0:
        inputs_lua.append(f'\t\t\t\tInputDirBlur = InstanceInput {{ SourceOp = "DirBlur", Source = "Length", Name = "Directional Blur", Default = {dir_blur}, }},')
        tools_lua.append(f"""\t\t\t\tDirBlur = DirectionalBlur {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tType = Input {{ Value = {spec.get("dir_blur_type", 2)}, }},
\t\t\t\t\t\tLength = Input {{ Value = {dir_blur}, }},
\t\t\t\t\t\tAngle = Input {{ Value = {spec.get("dir_blur_angle", 0.0)}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 280, 16 }}, }},
\t\t\t\t}},""")
        last_op = "DirBlur"

    if prism > 0.0:
        inputs_lua.append(f'\t\t\t\tInputPrism = InstanceInput {{ SourceOp = "Prism", Source = "AberrationDistance", Name = "Optical Lens Fringe", Default = {prism}, }},')
        tools_lua.append(f"""\t\t\t\tPrism = ofx.com.blackmagicdesign.resolvefx.prismblur {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tBlurStrength = Input {{ Value = 0.08, }},
\t\t\t\t\t\tAberrationDistance = Input {{ Value = {prism}, }},
\t\t\t\t\t\tAberrationStrength = Input {{ Value = 0.5, }},
\t\t\t\t\t\tVignetteSize = Input {{ Value = 0.2, }},
\t\t\t\t\t\tVignetteSharpness = Input {{ Value = 4, }},
\t\t\t\t\t\tresolvefxVersion = Input {{ Value = "2.3", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 420, 16 }}, }},
\t\t\t\t}},""")
        last_op = "Prism"

    # Master Blend output wrapper via Merge or Dissolve on original? Transform has Blend!
    inputs_lua.append('\t\t\t\tInputBlend = InstanceInput { SourceOp = "CamXf", Source = "Blend", Name = "Effect Blend / Opacity", Default = 1.0, },')

    return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
{chr(10).join(inputs_lua)}
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{
\t\t\t\t\tSourceOp = "{last_op}",
\t\t\t\t\tSource = "Output",
\t\t\t\t}},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
{chr(10).join(tools_lua)}
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""


def build_vfx_macro(spec: dict[str, Any]) -> str:
    """Build Action, Comedy, Horror, or Cinematic Video Effect macro."""
    op = _safe_op_id(spec["id"])
    kind = spec["topology"]  # impact_flash, shockwave, glitch, vhs_horror, bloom, vignette_pulse, pixelate, color_grade, film_grain, speed_warp
    tint = spec.get("tint", [1.0, 0.25, 0.2])
    intensity = spec.get("intensity", 0.65)
    glow_size = spec.get("glow_size", 18.0)
    contrast = spec.get("contrast", 0.08)
    sat = spec.get("saturation", 1.15)
    gain = spec.get("gain", 1.05)
    prism_dist = spec.get("prism", 0.03)
    mosaic_freq = spec.get("mosaic", 40)
    refract = spec.get("refract", 0.04)
    shake = spec.get("shake", 0.0)

    inputs_lua = [
        '\t\t\t\tMainInput1 = InstanceInput { SourceOp = "PipeIn", Source = "Input", },',
    ]
    tools_lua = [
        """\t\t\t\tPipeIn = PipeRouter {
\t\t\t\t\tNameSet = true,
\t\t\t\t\tViewInfo = OperatorInfo { Pos = { -200, 16 }, },
\t\t\t\t},""",
    ]
    last_op = "PipeIn"

    if kind in ("glitch", "shockwave", "warp"):
        tools_lua.append(_anim_curve("AnimDisp", ease_in="Expo", ease_out="Expo", scale=refract, offset=0.0, mirror=1))
        tools_lua.append(f"""\t\t\t\tNoiseMap = FastNoise {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\t\t\tDetail = Input {{ Value = {spec.get('noise_detail', 6.0)}, }},
\t\t\t\t\t\tContrast = Input {{ Value = {spec.get('noise_contrast', 2.4)}, }},
\t\t\t\t\t\tXScale = Input {{ Value = {spec.get('noise_xscale', 12.0)}, }},
\t\t\t\t\t\tYScale = Input {{ Value = {spec.get('noise_yscale', 2.0)}, }},
\t\t\t\t\t\tSeetheRate = Input {{ Value = {spec.get('seethe_rate', 0.8)}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -40, -90 }}, }},
\t\t\t\t}},
\t\t\t\tDisplaceNode = Displace {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tForeground = Input {{ SourceOp = "NoiseMap", Source = "Output", }},
\t\t\t\t\t\tRefractionStrength = Input {{ SourceOp = "AnimDisp", Source = "Value", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -40, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.extend([
            f'\t\t\t\tInputRefract = InstanceInput {{ SourceOp = "AnimDisp", Source = "Scale", Name = "Distortion Strength", Default = {refract}, }},',
            f'\t\t\t\tInputSeethe = InstanceInput {{ SourceOp = "NoiseMap", Source = "SeetheRate", Name = "Animation Speed", Default = {spec.get("seethe_rate", 0.8)}, }},',
        ])
        last_op = "DisplaceNode"

    if kind in ("pixelate", "mosaic"):
        tools_lua.append(f"""\t\t\t\tMosaicNode = ofx.com.blackmagicdesign.resolvefx.mosaicblur {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tPixelFrequency = Input {{ Value = {mosaic_freq}, }},
\t\t\t\t\t\tBlendAmount = Input {{ Value = 0.0, }},
\t\t\t\t\t\tresolvefxVersion = Input {{ Value = "1.0", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 80, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.append(f'\t\t\t\tInputPixelFreq = InstanceInput {{ SourceOp = "MosaicNode", Source = "PixelFrequency", Name = "Pixel Block Size", Default = {mosaic_freq}, }},')
        last_op = "MosaicNode"

    if prism_dist > 0.0 or kind in ("rgb", "glitch", "impact_flash", "vhs_horror"):
        tools_lua.append(f"""\t\t\t\tPrismNode = ofx.com.blackmagicdesign.resolvefx.prismblur {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tBlurStrength = Input {{ Value = {spec.get('blur_strength', 0.14)}, }},
\t\t\t\t\t\tAberrationDistance = Input {{ Value = {prism_dist}, }},
\t\t\t\t\t\tAberrationStrength = Input {{ Value = {intensity}, }},
\t\t\t\t\t\tVignetteSize = Input {{ Value = {spec.get('vig_size', 0.22)}, }},
\t\t\t\t\t\tVignetteSharpness = Input {{ Value = {spec.get('vig_sharp', 4.5)}, }},
\t\t\t\t\t\tresolvefxVersion = Input {{ Value = "2.3", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 200, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.extend([
            f'\t\t\t\tInputPrism = InstanceInput {{ SourceOp = "PrismNode", Source = "AberrationDistance", Name = "RGB Split / Prism", Default = {prism_dist}, }},',
            f'\t\t\t\tInputVignette = InstanceInput {{ SourceOp = "PrismNode", Source = "VignetteSize", Name = "Vignette Falloff", Default = {spec.get("vig_size", 0.22)}, }},',
        ])
        last_op = "PrismNode"

    if glow_size > 0.0 or kind in ("bloom", "impact_flash", "cinematic", "fire_energy"):
        tools_lua.append(_anim_curve("AnimGlow", ease_in="Quad", ease_out="Quad", scale=spec.get("glow_gain", 0.75), offset=0.0, mirror=spec.get("glow_mirror", 0)))
        tools_lua.append(f"""\t\t\t\tGlowNode = SoftGlow {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tThreshold = Input {{ Value = {spec.get('glow_thresh', 0.55)}, }},
\t\t\t\t\t\tGain = Input {{ SourceOp = "AnimGlow", Source = "Value", }},
\t\t\t\t\t\tXGlowSize = Input {{ Value = {glow_size}, }},
\t\t\t\t\t\tColorScale = Input {{ Value = 1, }},
\t\t\t\t\t\tRedScale = Input {{ Value = {tint[0]}, }},
\t\t\t\t\t\tGreenScale = Input {{ Value = {tint[1]}, }},
\t\t\t\t\t\tBlueScale = Input {{ Value = {tint[2]}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 340, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.extend([
            f'\t\t\t\tInputGlowThresh = InstanceInput {{ SourceOp = "GlowNode", Source = "Threshold", Name = "Glow / Flash Threshold", Default = {spec.get("glow_thresh", 0.55)}, }},',
            f'\t\t\t\tInputGlowSize = InstanceInput {{ SourceOp = "GlowNode", Source = "XGlowSize", Name = "Glow Spread", Default = {glow_size}, }},',
        ])
        last_op = "GlowNode"

    tools_lua.append(f"""\t\t\t\tGradeNode = ColorCorrector {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tMasterRGBContrast = Input {{ Value = {1.0 + contrast}, }},
\t\t\t\t\t\tMasterRGBGain = Input {{ Value = {gain}, }},
\t\t\t\t\t\tMasterRGBSaturation = Input {{ Value = {sat}, }},
\t\t\t\t\t\tMasterRedGain = Input {{ Value = {tint[0]}, }},
\t\t\t\t\t\tMasterGreenGain = Input {{ Value = {tint[1]}, }},
\t\t\t\t\t\tMasterBlueGain = Input {{ Value = {tint[2]}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 480, 16 }}, }},
\t\t\t\t}},""")
    inputs_lua.extend([
        f'\t\t\t\tInputContrast = InstanceInput {{ SourceOp = "GradeNode", Source = "MasterRGBContrast", Name = "Contrast", Default = {1.0 + contrast}, }},',
        f'\t\t\t\tInputSaturation = InstanceInput {{ SourceOp = "GradeNode", Source = "MasterRGBSaturation", Name = "Saturation", Default = {sat}, }},',
        '\t\t\t\tInputBlend = InstanceInput { SourceOp = "GradeNode", Source = "Blend", Name = "Effect Blend", Default = 1.0, },',
    ])
    last_op = "GradeNode"

    if shake > 0.0:
        tools_lua.append(f"""\t\t\t\tVfxShake = CameraShake {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tOverallStrength = Input {{ Value = {shake}, }},
\t\t\t\t\t\tSpeed = Input {{ Value = 0.85, }},
\t\t\t\t\t\tEdges = Input {{ Value = 3, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 620, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.append(f'\t\t\t\tInputShake = InstanceInput {{ SourceOp = "VfxShake", Source = "OverallStrength", Name = "Impact Shake", Default = {shake}, }},')
        last_op = "VfxShake"

    return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
{chr(10).join(inputs_lua)}
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{
\t\t\t\t\tSourceOp = "{last_op}",
\t\t\t\t\tSource = "Output",
\t\t\t\t}},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
{chr(10).join(tools_lua)}
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""


def build_transition_macro(spec: dict[str, Any]) -> str:
    """Build duration-adaptive Edit-page Transition macro with MainInput1 & MainInput2."""
    op = _safe_op_id(spec["id"])
    kind = spec["topology"]
    ease_in = spec.get("ease_in", "Expo")
    ease_out = spec.get("ease_out", "Expo")
    zoom_scale = spec.get("zoom_scale", 1.2)
    angle_scale = spec.get("angle_scale", 0.0)
    pan_x = spec.get("pan_x", 0.0)
    pan_y = spec.get("pan_y", 0.0)
    prism = spec.get("prism", 0.08)
    blur = spec.get("blur", 1)
    shutter = spec.get("shutter", 210)
    luma_noise = spec.get("luma_noise", False)
    flash_gain = spec.get("flash_gain", 0.0)

    inputs_lua = [
        '\t\t\t\tMainInput1 = InstanceInput { SourceOp = "Dissolve1", Source = "Background", },',
        '\t\t\t\tMainInput2 = InstanceInput { SourceOp = "Dissolve1", Source = "Foreground", },',
        f'\t\t\t\tInputZoom = InstanceInput {{ SourceOp = "AnimTransZoom", Source = "Scale", Name = "Zoom / Push Intensity", Default = {zoom_scale}, }},',
        f'\t\t\t\tInputAngle = InstanceInput {{ SourceOp = "AnimTransRot", Source = "Scale", Name = "Rotation / Spin Angle", Default = {angle_scale}, }},',
        '\t\t\t\tInputEaseIn = InstanceInput { SourceOp = "AnimMix", Source = "EaseIn", Name = "Transition Ease In", },',
        '\t\t\t\tInputEaseOut = InstanceInput { SourceOp = "AnimMix", Source = "EaseOut", Name = "Transition Ease Out", },',
        f'\t\t\t\tInputMotionBlur = InstanceInput {{ SourceOp = "TransXf", Source = "MotionBlur", Name = "Motion Blur", Default = {blur}, }},',
        f'\t\t\t\tInputShutter = InstanceInput {{ SourceOp = "TransXf", Source = "ShutterAngle", Name = "Shutter Angle", Default = {shutter}, }},',
    ]

    dissolve_op = "DFTLumaRamp" if luma_noise else "DFTDissolve"
    tools_lua = [
        _anim_curve("AnimMix", ease_in=ease_in, ease_out=ease_out, scale=1.0, offset=0.0, source="Transition"),
        _anim_curve("AnimTransZoom", ease_in=ease_in, ease_out=ease_out, scale=zoom_scale, offset=1.0, mirror=1, source="Transition"),
        _anim_curve("AnimTransRot", ease_in=ease_in, ease_out=ease_out, scale=angle_scale, offset=0.0, mirror=1, source="Transition"),
        _anim_curve("AnimTransPan", ease_in=ease_in, ease_out=ease_out, scale=1.0, offset=0.0, mirror=1, source="Transition"),
    ]

    map_input = ""
    if luma_noise:
        tools_lua.append(f"""\t\t\t\tNoisePattern = FastNoise {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\t\t\tDetail = Input {{ Value = {spec.get('noise_detail', 2.0)}, }},
\t\t\t\t\t\tXScale = Input {{ Value = {spec.get('noise_xscale', 6.0)}, }},
\t\t\t\t\t\tYScale = Input {{ Value = {spec.get('noise_yscale', 6.0)}, }},
\t\t\t\t\t\tSeethe = Input {{ Value = {spec.get('seethe', 0.4)}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -60, -80 }}, }},
\t\t\t\t}},""")
        map_input = '\t\t\t\t\t\tMap = Input { SourceOp = "NoisePattern", Source = "Output", },\n\t\t\t\t\t\t["DFTLumaRamp.Softness"] = Input { Value = 0.08, },'
        inputs_lua.append('\t\t\t\tInputNoiseScale = InstanceInput { SourceOp = "NoisePattern", Source = "XScale", Name = "Pattern Scale", Default = 6.0, },')

    tools_lua.append(f"""\t\t\t\tDissolve1 = Dissolve {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tTransitions = {{ [0] = "{dissolve_op}" }},
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tOperation = Input {{ Value = FuID {{ "{dissolve_op}" }}, }},
\t\t\t\t\t\tMix = Input {{ SourceOp = "AnimMix", Source = "Value", }},
{map_input}
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 16 }}, }},
\t\t\t\t}},""")

    center_expr = ""
    if abs(pan_x) > 1e-5 or abs(pan_y) > 1e-5:
        center_expr = f'\t\t\t\t\t\tCenter = Input {{ Expression = "Point(0.5 + ({pan_x}) * AnimTransPan.Value, 0.5 + ({pan_y}) * AnimTransPan.Value)", }},'

    tools_lua.append(f"""\t\t\t\tTransXf = Transform {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "Dissolve1", Source = "Output", }},
\t\t\t\t\t\tSize = Input {{ SourceOp = "AnimTransZoom", Source = "Value", }},
\t\t\t\t\t\tAngle = Input {{ SourceOp = "AnimTransRot", Source = "Value", }},
{center_expr}
\t\t\t\t\t\tEdges = Input {{ Value = 3, }},
\t\t\t\t\t\tMotionBlur = Input {{ Value = {blur}, }},
\t\t\t\t\t\tQuality = Input {{ Value = 4, }},
\t\t\t\t\t\tShutterAngle = Input {{ Value = {shutter}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 160, 16 }}, }},
\t\t\t\t}},""")
    last_op = "TransXf"

    if prism > 0.0:
        tools_lua.append(_anim_curve("AnimPrism", ease_in="Quart", ease_out="Quart", scale=prism, offset=0.0, mirror=1, source="Transition"))
        tools_lua.append(f"""\t\t\t\tTransPrism = ofx.com.blackmagicdesign.resolvefx.prismblur {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSource = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tBlurStrength = Input {{ Value = 0.2, }},
\t\t\t\t\t\tAberrationDistance = Input {{ SourceOp = "AnimPrism", Source = "Value", }},
\t\t\t\t\t\tAberrationStrength = Input {{ Value = 0.65, }},
\t\t\t\t\t\tresolvefxVersion = Input {{ Value = "2.3", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 300, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.append(f'\t\t\t\tInputPrism = InstanceInput {{ SourceOp = "AnimPrism", Source = "Scale", Name = "RGB / Optical Edge", Default = {prism}, }},')
        last_op = "TransPrism"

    if flash_gain > 0.0:
        tools_lua.append(_anim_curve("AnimFlash", ease_in="Expo", ease_out="Expo", scale=flash_gain, offset=0.0, mirror=1, source="Transition"))
        tools_lua.append(f"""\t\t\t\tTransFlash = SoftGlow {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "{last_op}", Source = "Output", }},
\t\t\t\t\t\tThreshold = Input {{ Value = 0.2, }},
\t\t\t\t\t\tGain = Input {{ SourceOp = "AnimFlash", Source = "Value", }},
\t\t\t\t\t\tXGlowSize = Input {{ Value = 32.0, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 440, 16 }}, }},
\t\t\t\t}},""")
        inputs_lua.append(f'\t\t\t\tInputFlash = InstanceInput {{ SourceOp = "AnimFlash", Source = "Scale", Name = "Flash / Light Burn", Default = {flash_gain}, }},')
        last_op = "TransFlash"

    return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
{chr(10).join(inputs_lua)}
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{
\t\t\t\t\tSourceOp = "{last_op}",
\t\t\t\t\tSource = "Output",
\t\t\t\t}},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
{chr(10).join(tools_lua)}
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""


def build_quality_macro(spec: dict[str, Any]) -> str:
    """Build Video Quality / Sharpen / Detail / Color Enhancement Fusion Effect macro."""
    op = _safe_op_id(spec["id"])
    sharpen = spec.get("sharpen", 0.35)
    contrast = spec.get("contrast", 1.06)
    gamma = spec.get("gamma", 1.0)
    gain = spec.get("gain", 1.02)
    lift = spec.get("lift", 0.0)
    sat = spec.get("saturation", 1.12)
    r_gain = spec.get("r_gain", 1.0)
    g_gain = spec.get("g_gain", 1.0)
    b_gain = spec.get("b_gain", 1.0)
    glow_gain = spec.get("glow_gain", 0.0)
    blend = spec.get("blend", 1.0)

    return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
\t\t\t\tMainInput1 = InstanceInput {{ SourceOp = "ColorStage", Source = "Input", }},
\t\t\t\tInputStrength = InstanceInput {{ SourceOp = "ColorStage", Source = "Blend", Name = "Overall Strength", Default = {blend}, }},
\t\t\t\tInputContrast = InstanceInput {{ SourceOp = "ColorStage", Source = "MasterRGBContrast", Name = "Contrast / Clarity", Default = {contrast}, }},
\t\t\t\tInputSaturation = InstanceInput {{ SourceOp = "ColorStage", Source = "MasterRGBSaturation", Name = "Vibrance / Saturation", Default = {sat}, }},
\t\t\t\tInputGamma = InstanceInput {{ SourceOp = "ColorStage", Source = "MasterRGBGamma", Name = "Midtone / Dark Lift", Default = {gamma}, }},
\t\t\t\tInputGain = InstanceInput {{ SourceOp = "ColorStage", Source = "MasterRGBGain", Name = "Highlight Gain", Default = {gain}, }},
\t\t\t\tInputSharpen = InstanceInput {{ SourceOp = "DetailStage", Source = "Amount", Name = "Edge Detail / Sharpen", Default = {sharpen}, }},
\t\t\t\tInputGlow = InstanceInput {{ SourceOp = "GlowFinish", Source = "Gain", Name = "Cinematic Bloom", Default = {glow_gain}, }},
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{ SourceOp = "GlowFinish", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
\t\t\t\tColorStage = ColorCorrector {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tMasterRGBContrast = Input {{ Value = {contrast}, }},
\t\t\t\t\t\tMasterRGBGamma = Input {{ Value = {gamma}, }},
\t\t\t\t\t\tMasterRGBGain = Input {{ Value = {gain}, }},
\t\t\t\t\t\tMasterRGBLift = Input {{ Value = {lift}, }},
\t\t\t\t\t\tMasterRGBSaturation = Input {{ Value = {sat}, }},
\t\t\t\t\t\tMasterRedGain = Input {{ Value = {r_gain}, }},
\t\t\t\t\t\tMasterGreenGain = Input {{ Value = {g_gain}, }},
\t\t\t\t\t\tMasterBlueGain = Input {{ Value = {b_gain}, }},
\t\t\t\t\t\tBlend = Input {{ Value = {blend}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 16 }}, }},
\t\t\t\t}},
\t\t\t\tDetailStage = UnsharpMask {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "ColorStage", Source = "Output", }},
\t\t\t\t\t\tAmount = Input {{ Value = {sharpen}, }},
\t\t\t\t\t\tSize = Input {{ Value = 1.6, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 140, 16 }}, }},
\t\t\t\t}},
\t\t\t\tGlowFinish = SoftGlow {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "DetailStage", Source = "Output", }},
\t\t\t\t\t\tThreshold = Input {{ Value = 0.72, }},
\t\t\t\t\t\tGain = Input {{ Value = {glow_gain}, }},
\t\t\t\t\t\tXGlowSize = Input {{ Value = 14.0, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 280, 16 }}, }},
\t\t\t\t}},
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""


def build_title_macro(spec: dict[str, Any]) -> str:
    """Build native editable Fusion TextPlus or Text3D Title macro."""
    op = _safe_op_id(spec["id"])
    use_3d = spec.get("is_3d", False)
    text_default = spec.get("default_text", "ULTRAOP TITLE")
    font = spec.get("font", "Montserrat")
    style = spec.get("font_style", "ExtraBold")
    size = spec.get("size", 0.11)
    c1 = spec.get("c1", [1.0, 1.0, 1.0])
    c2 = spec.get("c2", [0.25, 0.75, 1.0])
    outline = spec.get("outline", 0.015)
    glow = spec.get("glow", 0.35)
    extrude = spec.get("extrude", 0.08)

    if use_3d:
        return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
\t\t\t\tInputText = InstanceInput {{ SourceOp = "Title3D", Source = "StyledText", Name = "Text Content", }},
\t\t\t\tInputFont = InstanceInput {{ SourceOp = "Title3D", Source = "Font", Name = "Font Family", }},
\t\t\t\tInputStyle = InstanceInput {{ SourceOp = "Title3D", Source = "Style", Name = "Font Style", }},
\t\t\t\tInputSize = InstanceInput {{ SourceOp = "Title3D", Source = "Size", Name = "Text Size", Default = {size * 12:.3f}, }},
\t\t\t\tInputExtrude = InstanceInput {{ SourceOp = "Title3D", Source = "ExtrusionDepth", Name = "3D Extrusion Depth", Default = {extrude}, }},
\t\t\t\tInputBevel = InstanceInput {{ SourceOp = "Title3D", Source = "BevelDepth", Name = "Bevel Depth", Default = 0.018, }},
\t\t\t\tInputRotY = InstanceInput {{ SourceOp = "Title3D", Source = "Transform3DOp.Rotate.Y", Name = "3D Orbit Y", Default = 0, }},
\t\t\t\tInputSpeed = InstanceInput {{ SourceOp = "AnimTitleScale", Source = "TimeScale", Name = "Entrance Speed", Default = 1.0, }},
\t\t\t\tInputGlow = InstanceInput {{ SourceOp = "TitleGlow", Source = "Gain", Name = "Lighting Glow", Default = {glow}, }},
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{ SourceOp = "TitleGlow", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
{_anim_curve("AnimTitleScale", ease_in="Back", ease_out="Cubic", scale=0.45, offset=0.55)}
\t\t\t\tTitle3D = Text3D {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tStyledText = Input {{ Value = "{text_default}", }},
\t\t\t\t\t\tFont = Input {{ Value = "{font}", }},
\t\t\t\t\t\tStyle = Input {{ Value = "{style}", }},
\t\t\t\t\t\tSize = Input {{ Value = {size * 12:.3f}, }},
\t\t\t\t\t\tExtrusion = Input {{ Value = 1, }},
\t\t\t\t\t\tExtrusionDepth = Input {{ Value = {extrude}, }},
\t\t\t\t\t\tBevelDepth = Input {{ Value = 0.018, }},
\t\t\t\t\t\tBevelWidth = Input {{ Value = 0.014, }},
\t\t\t\t\t\t["Transform3DOp.Scale.X"] = Input {{ SourceOp = "AnimTitleScale", Source = "Value", }},
\t\t\t\t\t\t["Transform3DOp.Scale.Y"] = Input {{ SourceOp = "AnimTitleScale", Source = "Value", }},
\t\t\t\t\t\t["Transform3DOp.Scale.Z"] = Input {{ SourceOp = "AnimTitleScale", Source = "Value", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 16 }}, }},
\t\t\t\t}},
\t\t\t\tKeyLight = DirectionalLight {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\t["Transform3DOp.Rotate.X"] = Input {{ Value = -28, }},
\t\t\t\t\t\t["Transform3DOp.Rotate.Y"] = Input {{ Value = 32, }},
\t\t\t\t\t\tRed = Input {{ Value = {c1[0]}, }},
\t\t\t\t\t\tGreen = Input {{ Value = {c1[1]}, }},
\t\t\t\t\t\tBlue = Input {{ Value = {c1[2]}, }},
\t\t\t\t\t\tIntensity = Input {{ Value = 1.25, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, -80 }}, }},
\t\t\t\t}},
\t\t\t\tMergeScene = Merge3D {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tSceneInput1 = Input {{ SourceOp = "Title3D", Source = "Output", }},
\t\t\t\t\t\tSceneInput2 = Input {{ SourceOp = "KeyLight", Source = "Output", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 140, 16 }}, }},
\t\t\t\t}},
\t\t\t\tRender3D = Renderer3D {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\t\t\tSceneInput = Input {{ SourceOp = "MergeScene", Source = "Output", }},
\t\t\t\t\t\tRendererType = Input {{ Value = FuID {{ "RendererOpenGL" }}, }},
\t\t\t\t\t\t["RendererOpenGL.LightingEnabled"] = Input {{ Value = 1, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 280, 16 }}, }},
\t\t\t\t}},
\t\t\t\tTitleGlow = SoftGlow {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "Render3D", Source = "Output", }},
\t\t\t\t\t\tThreshold = Input {{ Value = 0.5, }},
\t\t\t\t\t\tGain = Input {{ Value = {glow}, }},
\t\t\t\t\t\tXGlowSize = Input {{ Value = 14.0, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 420, 16 }}, }},
\t\t\t\t}},
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""

    return f"""{{
\tTools = ordered() {{
\t\t{op} = GroupOperator {{
\t\t\tCtrlWZoom = false,
\t\t\tInputs = ordered() {{
\t\t\t\tComments = Input {{ Value = "{spec['description']}", }},
\t\t\t\tInputText = InstanceInput {{ SourceOp = "Title2D", Source = "StyledText", Name = "Text Content", }},
\t\t\t\tInputFont = InstanceInput {{ SourceOp = "Title2D", Source = "Font", Name = "Font Family", }},
\t\t\t\tInputStyle = InstanceInput {{ SourceOp = "Title2D", Source = "Style", Name = "Font Style", }},
\t\t\t\tInputSize = InstanceInput {{ SourceOp = "Title2D", Source = "Size", Name = "Font Size", Default = {size}, }},
\t\t\t\tInputTracking = InstanceInput {{ SourceOp = "Title2D", Source = "CharacterSpacing", Name = "Letter Spacing", Default = 1.0, }},
\t\t\t\tInputFillR = InstanceInput {{ SourceOp = "Title2D", Source = "Red1", Name = "Primary Color", ControlGroup = 1, Default = {c1[0]}, }},
\t\t\t\tInputFillG = InstanceInput {{ SourceOp = "Title2D", Source = "Green1", ControlGroup = 1, Default = {c1[1]}, }},
\t\t\t\tInputFillB = InstanceInput {{ SourceOp = "Title2D", Source = "Blue1", ControlGroup = 1, Default = {c1[2]}, }},
\t\t\t\tInputOutline = InstanceInput {{ SourceOp = "Title2D", Source = "Thickness2", Name = "Outline Thickness", Default = {outline}, }},
\t\t\t\tInputCenter = InstanceInput {{ SourceOp = "TitleXf", Source = "Center", Name = "Position", }},
\t\t\t\tInputScale = InstanceInput {{ SourceOp = "AnimTitlePop", Source = "Scale", Name = "Animation Pop", Default = 0.25, }},
\t\t\t\tInputGlow = InstanceInput {{ SourceOp = "TitleGlow", Source = "Gain", Name = "Glow Intensity", Default = {glow}, }},
\t\t\t}},
\t\t\tOutputs = {{
\t\t\t\tMainOutput1 = InstanceOutput {{ SourceOp = "TitleGlow", Source = "Output", }},
\t\t\t}},
\t\t\tViewInfo = GroupInfo {{ Pos = {{ 0, 0 }}, }},
\t\t\tTools = ordered() {{
{_anim_curve("AnimTitlePop", ease_in=spec.get("ease_in", "Back"), ease_out="Cubic", scale=0.25, offset=0.75)}
\t\t\t\tTitle2D = TextPlus {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},
\t\t\t\t\t\tStyledText = Input {{ Value = "{text_default}", }},
\t\t\t\t\t\tFont = Input {{ Value = "{font}", }},
\t\t\t\t\t\tStyle = Input {{ Value = "{style}", }},
\t\t\t\t\t\tSize = Input {{ Value = {size}, }},
\t\t\t\t\t\tType1 = Input {{ Value = 2, }},
\t\t\t\t\t\tRed1 = Input {{ Value = {c1[0]}, }},
\t\t\t\t\t\tGreen1 = Input {{ Value = {c1[1]}, }},
\t\t\t\t\t\tBlue1 = Input {{ Value = {c1[2]}, }},
\t\t\t\t\t\tShadingGradient1 = Input {{
\t\t\t\t\t\t\tValue = Gradient {{
\t\t\t\t\t\t\t\tColors = {{
\t\t\t\t\t\t\t\t\t[0] = {{ {c1[0]}, {c1[1]}, {c1[2]}, 1 }},
\t\t\t\t\t\t\t\t\t[1] = {{ {c2[0]}, {c2[1]}, {c2[2]}, 1 }},
\t\t\t\t\t\t\t\t}},
\t\t\t\t\t\t\t}},
\t\t\t\t\t\t}},
\t\t\t\t\t\tEnabled2 = Input {{ Value = 1, }},
\t\t\t\t\t\tThickness2 = Input {{ Value = {outline}, }},
\t\t\t\t\t\tRed2 = Input {{ Value = 0.04, }},
\t\t\t\t\t\tGreen2 = Input {{ Value = 0.05, }},
\t\t\t\t\t\tBlue2 = Input {{ Value = 0.08, }},
\t\t\t\t\t\tEnabled3 = Input {{ Value = 1, }},
\t\t\t\t\t\tOffset3 = Input {{ Value = {{ 0.004, -0.006 }}, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 0, 16 }}, }},
\t\t\t\t}},
\t\t\t\tTitleXf = Transform {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "Title2D", Source = "Output", }},
\t\t\t\t\t\tSize = Input {{ SourceOp = "AnimTitlePop", Source = "Value", }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 140, 16 }}, }},
\t\t\t\t}},
\t\t\t\tTitleGlow = SoftGlow {{
\t\t\t\t\tNameSet = true,
\t\t\t\t\tInputs = {{
\t\t\t\t\t\tInput = Input {{ SourceOp = "TitleXf", Source = "Output", }},
\t\t\t\t\t\tThreshold = Input {{ Value = 0.55, }},
\t\t\t\t\t\tGain = Input {{ Value = {glow}, }},
\t\t\t\t\t\tXGlowSize = Input {{ Value = 12.0, }},
\t\t\t\t\t}},
\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 280, 16 }}, }},
\t\t\t\t}},
\t\t\t}},
\t\t}},
\t}},
\tActiveTool = "{op}"
}}
"""
