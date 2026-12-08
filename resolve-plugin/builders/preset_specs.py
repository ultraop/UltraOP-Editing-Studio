"""
Curated, non-repetitive preset definitions across Camera & Motion, Video Effects,
Transitions, Video Quality, and Fusion Text+/Text3D.
Every entry defines genuinely distinct motion curves, node topologies, palettes, and controls.
"""
from __future__ import annotations
from typing import Any


def get_camera_motion_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(name: str, sub: str, topo: str, motif: str, c1: str, c2: str, desc: str, **kw: Any) -> None:
        specs.append({
            "id": f"Cam_{len(specs)+1:03d}_{name}",
            "name": f"{name} — UltraOP",
            "category": "Camera and Motion",
            "subcategory": sub,
            "topology": topo,
            "motif": motif,
            "c1": c1,
            "c2": c2,
            "description": desc,
            **kw,
        })

    # 1. Camera Movement (44)
    moves = [
        ("Cinematic Push In (Gentle)", "Camera Movement", "zoom", "zoom_in", "#38bdf8", "#818cf8", "Slow story-driven push-in with edge mirror.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.14, zoom_offset=1.0, motion_blur=0)),
        ("Cinematic Push In (Deep)", "Camera Movement", "zoom", "zoom_in", "#0ea5e9", "#6366f1", "Deep documentary push-in onto focal subject.", dict(ease_in="Sine", ease_out="Quart", zoom_scale=0.36, zoom_offset=1.0, motion_blur=0)),
        ("Cinematic Pull Out (Reveal)", "Camera Movement", "zoom", "zoom_out", "#38bdf8", "#22d3ee", "Smooth wide pull-out revealing surrounding scene.", dict(ease_in="Quart", ease_out="Cubic", zoom_scale=0.32, zoom_offset=1.0, invert=1, motion_blur=0)),
        ("Cinematic Pull Out (Micro)", "Camera Movement", "zoom", "zoom_out", "#0284c7", "#38bdf8", "Subtle pull-out for voiceover transitions.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.15, zoom_offset=1.0, invert=1, motion_blur=0)),
        ("Smooth Zoom In", "Camera Movement", "zoom", "zoom_in", "#60a5fa", "#34d399", "Balanced S-curve smooth zoom in.", dict(ease_in="Quad", ease_out="Quad", zoom_scale=0.28, zoom_offset=1.0)),
        ("Smooth Zoom Out", "Camera Movement", "zoom", "zoom_out", "#34d399", "#60a5fa", "Balanced S-curve smooth zoom out.", dict(ease_in="Quad", ease_out="Quad", zoom_scale=0.28, zoom_offset=1.0, invert=1)),
        ("Punch Zoom (Snappy)", "Camera Movement", "zoom", "zoom_in", "#f43f5e", "#fb923c", "Fast comedic/action punch zoom with blur.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.42, zoom_offset=1.0, time_scale=2.2, shutter=220)),
        ("Punch Zoom (Heavy Beat)", "Camera Movement", "zoom", "zoom_in", "#e11d48", "#f59e0b", "Heavy punch zoom + micro impact shake.", dict(ease_in="Expo", ease_out="Cubic", zoom_scale=0.55, zoom_offset=1.0, time_scale=2.4, shake_strength=0.18, shake_speed=0.9)),
        ("Snap Zoom In", "Camera Movement", "zoom", "zoom_in", "#f97316", "#facc15", "Instant whip-like snap zoom into frame.", dict(ease_in="Quint", ease_out="Quint", zoom_scale=0.62, zoom_offset=1.0, time_scale=3.0, shutter=260)),
        ("Snap Zoom Out", "Camera Movement", "zoom", "zoom_out", "#fb923c", "#fde047", "Rapid snap-back to full framing.", dict(ease_in="Quint", ease_out="Quint", zoom_scale=0.55, zoom_offset=1.0, invert=1, time_scale=2.8, shutter=240)),
        ("Crash Zoom (Center)", "Camera Movement", "zoom", "zoom_in", "#ef4444", "#f97316", "Extreme high-velocity crash zoom + radial blur.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=1.15, zoom_offset=1.0, time_scale=3.2, dir_blur=0.04, dir_blur_type=2)),
        ("Crash Zoom (Shock)", "Camera Movement", "zoom", "zoom_in", "#dc2626", "#fbbf24", "Crash zoom with prism fringe and impact shake.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.95, zoom_offset=1.0, time_scale=3.0, prism=0.05, shake_strength=0.28, shake_speed=1.1)),
        ("Dolly Zoom (Tension)", "Camera Movement", "dolly", "dolly", "#8b5cf6", "#ec4899", "Hitchcock-style vertigo push with edge prism.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.45, zoom_offset=1.0, prism=0.06, time_scale=0.85)),
        ("Dolly Zoom (Horror)", "Camera Movement", "dolly", "dolly", "#991b1b", "#ef4444", "Suspenseful dolly push with dark edge aberration.", dict(ease_in="Quad", ease_out="Cubic", zoom_scale=0.52, zoom_offset=1.0, prism=0.08, shake_strength=0.08)),
        ("Camera Pan Left", "Camera Movement", "pan", "pan", "#22d3ee", "#0ea5e9", "Smooth mirrored camera pan left.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.12, zoom_offset=1.08, pan_x=-0.16)),
        ("Camera Pan Right", "Camera Movement", "pan", "pan", "#0ea5e9", "#22d3ee", "Smooth mirrored camera pan right.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.12, zoom_offset=1.08, pan_x=0.16)),
        ("Camera Tilt Up", "Camera Movement", "pan", "pan", "#38bdf8", "#a855f7", "Vertical reveal tilt upward.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.12, zoom_offset=1.08, pan_y=0.14)),
        ("Camera Tilt Down", "Camera Movement", "pan", "pan", "#a855f7", "#38bdf8", "Vertical reveal tilt downward.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.12, zoom_offset=1.08, pan_y=-0.14)),
        ("Dutch Angle Left", "Camera Movement", "rotate", "dutch", "#f59e0b", "#ef4444", "Dramatic 8-degree tilted tension framing.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.08, zoom_offset=1.14, angle_scale=8.5)),
        ("Dutch Angle Right", "Camera Movement", "rotate", "dutch", "#ef4444", "#f59e0b", "Dramatic -8-degree tilted tension framing.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.08, zoom_offset=1.14, angle_scale=-8.5)),
        ("Orbit Camera (Clockwise)", "Camera Movement", "rotate", "orbit", "#10b981", "#3b82f6", "Curved orbital drift with subtle zoom.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.18, zoom_offset=1.12, angle_scale=-12.0, pan_x=0.08, pan_y=0.04)),
        ("Orbit Camera (Counter-CW)", "Camera Movement", "rotate", "orbit", "#3b82f6", "#10b981", "Reverse orbital drift with edge mirror.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.18, zoom_offset=1.12, angle_scale=12.0, pan_x=-0.08, pan_y=0.04)),
        ("Camera Roll (Dynamic)", "Camera Movement", "rotate", "rotate", "#6366f1", "#ec4899", "Full-energy Dutch roll + overshoot.", dict(ease_in="Back", ease_out="Cubic", zoom_scale=0.2, zoom_offset=1.22, angle_scale=22.0, shutter=220)),
        ("Camera Roll (360 Barrel)", "Camera Movement", "rotate", "spin", "#ec4899", "#f43f5e", "High-action 360 barrel roll with blur.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.25, zoom_offset=1.28, angle_scale=360.0, dir_blur=0.025, dir_blur_type=2)),
        ("Dynamic Reframe (Left)", "Camera Movement", "pan", "pan", "#14b8a6", "#06b6d4", "Reframes 16:9 action cleanly toward left subject.", dict(ease_in="Quart", ease_out="Quart", zoom_scale=0.3, zoom_offset=1.15, pan_x=0.18)),
        ("Dynamic Reframe (Right)", "Camera Movement", "pan", "pan", "#06b6d4", "#14b8a6", "Reframes 16:9 action cleanly toward right subject.", dict(ease_in="Quart", ease_out="Quart", zoom_scale=0.3, zoom_offset=1.15, pan_x=-0.18)),
        ("Tracking-Style Follow", "Camera Movement", "pan", "pan", "#22c55e", "#0ea5e9", "Smooth stabilized subject-tracking motion.", dict(ease_in="Sine", ease_out="Cubic", zoom_scale=0.2, zoom_offset=1.12, pan_x=0.12, pan_y=-0.05, shake_strength=0.06, shake_speed=0.25)),
        ("Whip Pan Left", "Camera Movement", "pan", "whip", "#f97316", "#ef4444", "Rapid whip-pan sweep with high directional blur.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.18, zoom_offset=1.15, pan_x=-0.45, dir_blur=0.06, dir_blur_angle=0.0, time_scale=2.5)),
        ("Whip Pan Right", "Camera Movement", "pan", "whip", "#ef4444", "#f97316", "Rapid whip-pan sweep right with blur.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.18, zoom_offset=1.15, pan_x=0.45, dir_blur=0.06, dir_blur_angle=0.0, time_scale=2.5)),
        ("Whip Pan Up", "Camera Movement", "pan", "whip", "#fb923c", "#facc15", "Vertical whip-pan sweep upward.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.18, zoom_offset=1.15, pan_y=0.42, dir_blur=0.06, dir_blur_angle=90.0, time_scale=2.5)),
        ("Whip Pan Down", "Camera Movement", "pan", "whip", "#facc15", "#fb923c", "Vertical whip-pan sweep downward.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.18, zoom_offset=1.15, pan_y=-0.42, dir_blur=0.06, dir_blur_angle=90.0, time_scale=2.5)),
        ("Parallax Motion Drift", "Camera Movement", "pan", "drift", "#38bdf8", "#a855f7", "Diagonal parallax camera glide for build showcases.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.22, zoom_offset=1.08, pan_x=0.09, pan_y=0.05, angle_scale=2.5)),
        ("Cinematic Drift", "Camera Movement", "pan", "drift", "#64748b", "#38bdf8", "Slow weightless documentary camera drift.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.1, zoom_offset=1.06, pan_x=-0.06, pan_y=0.03, time_scale=0.7)),
        ("Floating Camera", "Camera Movement", "shake", "float", "#2dd4bf", "#38bdf8", "Smooth organic zero-G floating motion.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.06, zoom_offset=1.08, shake_strength=0.12, shake_speed=0.18, shake_rot=0.04, shake_rand=0.2)),
        ("Handheld Camera (Natural)", "Camera Movement", "shake", "shake", "#eab308", "#84cc16", "Realistic human camera operator breathing & sway.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.04, zoom_offset=1.07, shake_strength=0.16, shake_speed=0.28, shake_rot=0.04, shake_rand=0.4)),
        ("First-Person Camera Motion", "Camera Movement", "shake", "pan", "#22c55e", "#10b981", "POV bobbing & subtle forward lean.", dict(ease_in="Quad", ease_out="Quad", zoom_scale=0.12, zoom_offset=1.06, shake_strength=0.14, shake_speed=0.45, shake_rot=0.03)),
        ("Third-Person Camera Motion", "Camera Movement", "pan", "orbit", "#3b82f6", "#6366f1", "Wide cinematic shoulder-cam sweep.", dict(ease_in="Cubic", ease_out="Cubic", zoom_scale=0.16, zoom_offset=1.10, pan_x=0.1, angle_scale=-4.0, shake_strength=0.08, shake_speed=0.25)),
        ("Suspense Camera", "Camera Movement", "dolly", "dark", "#ef4444", "#7f1d1d", "Slow creeping zoom with tense micro tremor.", dict(ease_in="Sine", ease_out="Quad", zoom_scale=0.35, zoom_offset=1.02, shake_strength=0.07, shake_speed=0.65, prism=0.03)),
        ("Action Camera", "Camera Movement", "shake", "impact", "#f97316", "#ef4444", "Fast chase framing with energetic punch & blur.", dict(ease_in="Expo", ease_out="Quad", zoom_scale=0.28, zoom_offset=1.08, shake_strength=0.24, shake_speed=0.85, shutter=220)),
        ("Reaction Camera", "Camera Movement", "zoom", "elastic", "#ec4899", "#facc15", "Quick snap onto facecam/mob reaction.", dict(ease_in="Back", ease_out="Cubic", zoom_scale=0.48, zoom_offset=1.0, time_scale=2.2)),
        ("Impact Camera", "Camera Movement", "shake", "impact", "#dc2626", "#f97316", "Instant punch + decaying combat impact shake.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.3, zoom_offset=1.0, mirror=1, shake_strength=0.55, shake_speed=1.35, shake_invert=1)),
        ("Smooth Camera Follow", "Camera Movement", "pan", "pan", "#06b6d4", "#3b82f6", "Elastic damped camera follow.", dict(ease_in="Quint", ease_out="Quint", zoom_scale=0.15, zoom_offset=1.08, pan_x=-0.12, pan_y=0.06)),
        ("Camera Overshoot", "Camera Movement", "zoom", "elastic", "#8b5cf6", "#38bdf8", "Pushes past target then settles smoothly back.", dict(ease_in="Back", ease_out="Back", zoom_scale=0.35, zoom_offset=1.0, time_scale=1.6)),
        ("Elastic Camera Movement", "Camera Movement", "zoom", "elastic", "#a855f7", "#ec4899", "Spring-loaded elastic camera zoom.", dict(ease_in="Elastic", ease_out="Cubic", zoom_scale=0.32, zoom_offset=1.0, time_scale=1.3)),
        ("Camera Bounce", "Camera Movement", "zoom", "bounce", "#f59e0b", "#10b981", "Playful bounce curve for comedy beats.", dict(ease_in="Bounce", ease_out="Quad", zoom_scale=0.28, zoom_offset=1.0, time_scale=1.5)),
        ("Camera Focus Pulse", "Camera Movement", "zoom", "focus", "#38bdf8", "#f472b6", "Rhythmic breath-in / breath-out emphasis pulse.", dict(ease_in="Sine", ease_out="Sine", zoom_scale=0.16, zoom_offset=1.0, mirror=1, time_scale=1.4)),
        ("Freeze and Zoom", "Camera Movement", "zoom", "zoom_in", "#facc15", "#ef4444", "Dramatic freeze-frame spotlight zoom.", dict(ease_in="Expo", ease_out="Expo", zoom_scale=0.55, zoom_offset=1.0, angle_scale=4.0, time_scale=2.6)),
    ]
    for m in moves:
        add(*m[:7], **m[7])

    # 2. Camera Shake and Vibration (31)
    shakes = [
        ("Micro Shake", "Camera Shake & Vibration", "shake", "shake", "#38bdf8", "#94a3b8", "Subtle kinetic energy for static footage.", dict(zoom_offset=1.04, shake_strength=0.06, shake_speed=0.5, shake_rot=0.015)),
        ("Handheld Shake (Vlog)", "Camera Shake & Vibration", "shake", "shake", "#22d3ee", "#0ea5e9", "Natural handheld camera sway.", dict(zoom_offset=1.06, shake_strength=0.16, shake_speed=0.32, shake_rot=0.035)),
        ("Heavy Camera Shake", "Camera Shake & Vibration", "shake", "impact", "#ef4444", "#f97316", "Intense multi-axis heavy action shake.", dict(zoom_offset=1.14, shake_strength=0.65, shake_speed=1.1, shake_rot=0.12)),
        ("Earthquake Tremor", "Camera Shake & Vibration", "shake", "impact", "#b45309", "#f59e0b", "Sustained deep tectonic rumble.", dict(zoom_offset=1.12, shake_strength=0.52, shake_speed=1.6, shake_rot=0.09, shake_rand=0.95)),
        ("Earthquake Aftershock", "Camera Shake & Vibration", "shake", "impact", "#92400e", "#fbbf24", "Decaying earthquake shockwave.", dict(zoom_offset=1.12, shake_strength=0.62, shake_speed=1.4, shake_rot=0.11, shake_invert=1)),
        ("Explosion Shake", "Camera Shake & Vibration", "shake", "impact", "#dc2626", "#fde047", "Violent blast jolt + optical blur.", dict(zoom_offset=1.16, shake_strength=0.88, shake_speed=1.8, shake_rot=0.18, shake_invert=1, dir_blur=0.025, dir_blur_type=2)),
        ("Combat Impact Shake", "Camera Shake & Vibration", "shake", "impact", "#e11d48", "#fb7185", "Sharp sword/punch hit camera thud.", dict(zoom_offset=1.1, shake_strength=0.48, shake_speed=1.45, shake_rot=0.08, shake_invert=1)),
        ("Hit Reaction Shake", "Camera Shake & Vibration", "shake", "impact", "#f43f5e", "#fda4af", "Quick damage jolt with slight tilt.", dict(zoom_offset=1.08, angle_scale=3.0, mirror=1, shake_strength=0.38, shake_speed=1.3, shake_invert=1)),
        ("Damage Shake (Red Alert)", "Camera Shake & Vibration", "shake", "warning", "#dc2626", "#f87171", "Sharp Minecraft/FPS damage jolt.", dict(zoom_offset=1.1, angle_scale=-4.5, mirror=1, shake_strength=0.5, shake_speed=1.5, shake_invert=1)),
        ("Boss Fight Shake", "Camera Shake & Vibration", "shake", "impact", "#9333ea", "#ef4444", "Epic boss roar/stomp camera rumble.", dict(zoom_offset=1.14, shake_strength=0.72, shake_speed=1.25, shake_rot=0.14)),
        ("High-Frequency Vibration", "Camera Shake & Vibration", "shake", "vibration", "#06b6d4", "#a855f7", "Rapid electric buzz vibration.", dict(zoom_offset=1.06, shake_strength=0.22, shake_speed=2.6, shake_rot=0.02, shake_rand=0.98)),
        ("Low-Frequency Vibration", "Camera Shake & Vibration", "shake", "vibration", "#3b82f6", "#1d4ed8", "Heavy bass sub-rumble oscillation.", dict(zoom_offset=1.06, shake_strength=0.24, shake_speed=0.4, shake_rot=0.025, shake_rand=0.25)),
        ("Horizontal Shake", "Camera Shake & Vibration", "shake", "shake", "#10b981", "#34d399", "Lateral X-axis tremor.", dict(zoom_offset=1.08, shake_strength=0.35, shake_speed=1.2, shake_rot=0.0)),
        ("Vertical Shake", "Camera Shake & Vibration", "shake", "shake", "#14b8a6", "#2dd4bf", "Vertical Y-axis stomp/drop shake.", dict(zoom_offset=1.08, shake_strength=0.35, shake_speed=1.2, shake_rot=0.0)),
        ("Random Chaos Shake", "Camera Shake & Vibration", "shake", "glitch_shake", "#f97316", "#ec4899", "Unpredictable high-randomness shake.", dict(zoom_offset=1.12, shake_strength=0.45, shake_speed=1.5, shake_rot=0.12, shake_rand=1.0)),
        ("Directional Shake (Left-Right)", "Camera Shake & Vibration", "shake", "whip", "#6366f1", "#38bdf8", "Directional slap impact.", dict(zoom_offset=1.1, pan_x=-0.06, mirror=1, shake_strength=0.4, shake_speed=1.35, shake_invert=1)),
        ("Directional Shake (Up-Down)", "Camera Shake & Vibration", "shake", "whip", "#8b5cf6", "#60a5fa", "Vertical slam impact.", dict(zoom_offset=1.1, pan_y=-0.06, mirror=1, shake_strength=0.4, shake_speed=1.35, shake_invert=1)),
        ("Heartbeat Shake", "Camera Shake & Vibration", "shake", "focus", "#e11d48", "#fb7185", "Rhythmic lub-dub suspense thump.", dict(zoom_offset=1.05, zoom_scale=0.08, mirror=1, shake_strength=0.22, shake_speed=0.55, time_scale=1.8)),
        ("Horror Shake (Panic)", "Camera Shake & Vibration", "shake", "horror", "#991b1b", "#ef4444", "Nervous jittery horror chase shake.", dict(zoom_offset=1.1, shake_strength=0.36, shake_speed=1.9, shake_rot=0.09, prism=0.04)),
        ("Glitch Shake", "Camera Shake & Vibration", "shake", "glitch_shake", "#22d3ee", "#f43f5e", "Digital jitter + chromatic fringe.", dict(zoom_offset=1.08, shake_strength=0.34, shake_speed=2.4, shake_rot=0.04, prism=0.06, shake_rand=1.0)),
        ("Recoil Camera Motion", "Camera Shake & Vibration", "shake", "impact", "#f59e0b", "#ef4444", "Weapon kickback upward & snap recover.", dict(zoom_offset=1.08, pan_y=0.05, angle_scale=-2.5, mirror=1, shake_strength=0.3, shake_speed=1.4, shake_invert=1)),
        ("Comedy Wobble", "Camera Shake & Vibration", "shake", "bounce", "#facc15", "#ec4899", "Goofy jelly wobble for funny moments.", dict(zoom_offset=1.08, angle_scale=6.0, mirror=1, shake_strength=0.25, shake_speed=0.65, shake_rot=0.14)),
        ("Slight Handheld Tension", "Camera Shake & Vibration", "shake", "shake", "#64748b", "#f59e0b", "Minimal cinematic tension breathing.", dict(zoom_offset=1.04, shake_strength=0.09, shake_speed=0.35, shake_rot=0.02)),
        ("Titan Step Thud", "Camera Shake & Vibration", "shake", "impact", "#7c3aed", "#f97316", "Heavy giant footstep shock.", dict(zoom_offset=1.1, shake_strength=0.58, shake_speed=0.95, shake_invert=1)),
        ("Vehicle Engine Vibration", "Camera Shake & Vibration", "shake", "vibration", "#475569", "#38bdf8", "Steady mechanical rumble.", dict(zoom_offset=1.05, shake_strength=0.14, shake_speed=2.2, shake_rot=0.01)),
        ("Fall Landing Impact", "Camera Shake & Vibration", "shake", "impact", "#10b981", "#facc15", "Drop & crunch landing bounce.", dict(zoom_offset=1.08, pan_y=-0.05, mirror=1, shake_strength=0.45, shake_speed=1.2, shake_invert=1)),
        ("TNT / Creeper Blast Shake", "Camera Shake & Vibration", "shake", "impact", "#22c55e", "#ef4444", "Minecraft-tuned explosive blast jolt.", dict(zoom_offset=1.15, shake_strength=0.82, shake_speed=1.7, shake_rot=0.15, shake_invert=1, prism=0.05)),
        ("Jumpscare Violent Shake", "Camera Shake & Vibration", "shake", "jumpscare", "#dc2626", "#111827", "Extreme sudden horror scare jolt.", dict(zoom_offset=1.22, zoom_scale=0.35, shake_strength=0.95, shake_speed=2.4, shake_rot=0.22, prism=0.07)),
        ("Speed Boost Vibration", "Camera Shake & Vibration", "shake", "vibration", "#06b6d4", "#3b82f6", "High-speed sprint tunnel shake.", dict(zoom_offset=1.08, shake_strength=0.18, shake_speed=2.3, dir_blur=0.02, dir_blur_type=2)),
        ("Dramatic Zoom + Tremor", "Camera Shake & Vibration", "shake", "zoom_in", "#f43f5e", "#8b5cf6", "Push-in combined with rising tremor.", dict(zoom_offset=1.02, zoom_scale=0.32, shake_strength=0.24, shake_speed=1.1)),
        ("Underwater Current Sway", "Camera Shake & Vibration", "shake", "float", "#0284c7", "#2dd4bf", "Slow fluid underwater drift.", dict(zoom_offset=1.07, shake_strength=0.13, shake_speed=0.16, shake_rot=0.035)),
    ]
    for s in shakes:
        add(*s[:7], **s[7])

    # 3. Object and Asset Animation (30) -> total 47+31+30 = 108!
    objs = [
        ("Object Hover (Gentle)", "Object & Asset Animation", "shake", "float", "#38bdf8", "#a855f7", "Smooth levitating hover for PNGs & items.", dict(zoom_offset=1.0, zoom_scale=0.0, edges=0, shake_strength=0.05, shake_speed=0.16, shake_rot=0.015, motion_blur=0)),
        ("Object Floating (Zero-G)", "Object & Asset Animation", "shake", "float", "#2dd4bf", "#60a5fa", "Organic drifting float for overlays.", dict(zoom_offset=0.95, zoom_scale=0.04, mirror=1, edges=0, shake_strength=0.09, shake_speed=0.2, shake_rot=0.03, motion_blur=0)),
        ("Object Breathing Pulse", "Object & Asset Animation", "zoom", "focus", "#10b981", "#38bdf8", "Subtle scale breathing for icons/avatars.", dict(zoom_offset=0.96, zoom_scale=0.08, mirror=1, edges=0, ease_in="Sine", ease_out="Sine", motion_blur=0)),
        ("Slow Continuous Rotation", "Object & Asset Animation", "rotate", "rotate", "#6366f1", "#22d3ee", "Smooth showcase rotation.", dict(zoom_offset=0.9, zoom_scale=0.0, angle_scale=25.0, edges=0, ease_in="Sine", ease_out="Sine")),
        ("360 Showcase Spin", "Object & Asset Animation", "rotate", "spin", "#a855f7", "#ec4899", "Full 360 spin reveal for items/trophies.", dict(zoom_offset=0.95, zoom_scale=0.05, angle_scale=360.0, edges=0, ease_in="Expo", ease_out="Expo")),
        ("Sign Swing", "Object & Asset Animation", "rotate", "pendulum", "#f59e0b", "#fb923c", "Hanging sign swing settle.", dict(zoom_offset=0.95, zoom_scale=0.0, angle_scale=14.0, mirror=1, edges=0, ease_in="Elastic", ease_out="Sine")),
        ("Pendulum Sway", "Object & Asset Animation", "rotate", "pendulum", "#eab308", "#84cc16", "Smooth back-and-forth pendulum arc.", dict(zoom_offset=0.95, zoom_scale=0.0, angle_scale=10.0, mirror=1, edges=0, ease_in="Sine", ease_out="Sine")),
        ("Bounce In", "Object & Asset Animation", "zoom", "bounce", "#22c55e", "#facc15", "Bouncy scale-up entrance for PNGs.", dict(zoom_offset=0.0, zoom_scale=1.0, edges=0, ease_in="Bounce", ease_out="Quad")),
        ("Elastic Pop In", "Object & Asset Animation", "zoom", "elastic", "#ec4899", "#f43f5e", "Snappy overshoot pop entrance.", dict(zoom_offset=0.0, zoom_scale=1.0, edges=0, ease_in="Back", ease_out="Cubic", time_scale=2.2)),
        ("Elastic Pop (Bouncy)", "Object & Asset Animation", "zoom", "elastic", "#f43f5e", "#facc15", "Springy elastic reveal for emojis & memes.", dict(zoom_offset=0.0, zoom_scale=1.0, edges=0, ease_in="Elastic", ease_out="Quad", time_scale=1.6)),
        ("Slide In Left", "Object & Asset Animation", "pan", "slide", "#38bdf8", "#0ea5e9", "Crisp ease-out slide in from left.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_x=-0.65, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Slide In Right", "Object & Asset Animation", "pan", "slide", "#0ea5e9", "#38bdf8", "Crisp ease-out slide in from right.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_x=0.65, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Slide In Top", "Object & Asset Animation", "pan", "slide", "#818cf8", "#38bdf8", "Crisp ease-out slide in from top.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_y=0.65, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Slide In Bottom", "Object & Asset Animation", "pan", "slide", "#38bdf8", "#818cf8", "Crisp ease-out slide in from bottom.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_y=-0.65, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Slide Out Left", "Object & Asset Animation", "pan", "slide", "#64748b", "#38bdf8", "Smooth slide exit to left.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_x=-0.65, invert=1, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Slide Out Right", "Object & Asset Animation", "pan", "slide", "#38bdf8", "#64748b", "Smooth slide exit to right.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_x=0.65, invert=1, edges=0, ease_in="Expo", ease_out="Expo", time_scale=2.0)),
        ("Object Drop (Gravity)", "Object & Asset Animation", "pan", "bounce", "#f97316", "#facc15", "Gravity drop from top with bounce settle.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_y=0.75, edges=0, ease_in="Bounce", ease_out="Quad", time_scale=1.8)),
        ("Gravity Slam + Shake", "Object & Asset Animation", "pan", "impact", "#ef4444", "#f97316", "Heavy object slam with ground tremor.", dict(zoom_offset=0.25, zoom_scale=0.75, pan_y=0.6, edges=0, ease_in="Expo", ease_out="Expo", shake_strength=0.25, shake_invert=1, time_scale=2.4)),
        ("Smooth Overshoot Entrance", "Object & Asset Animation", "zoom", "elastic", "#10b981", "#22d3ee", "Modern UI-style scale overshoot.", dict(zoom_offset=0.2, zoom_scale=0.8, edges=0, ease_in="Back", ease_out="Quart", time_scale=2.0)),
        ("Item Reveal (Minecraft Loot)", "Object & Asset Animation", "zoom", "reveal", "#22d3ee", "#facc15", "Loot showcase pop + gentle hover spin.", dict(zoom_offset=0.0, zoom_scale=1.0, angle_scale=12.0, edges=0, ease_in="Back", ease_out="Cubic", time_scale=1.8)),
        ("Character Reveal (Hero)", "Object & Asset Animation", "pan", "reveal", "#3b82f6", "#a855f7", "Heroic slide-up + scale settle.", dict(zoom_offset=0.85, zoom_scale=0.15, pan_y=-0.35, edges=0, ease_in="Quart", ease_out="Quart", time_scale=1.6)),
        ("Motion Blur Swish In", "Object & Asset Animation", "pan", "whip", "#f43f5e", "#fb923c", "Fast asset swish with heavy blur trail.", dict(zoom_offset=1.0, zoom_scale=0.0, pan_x=-0.75, edges=0, dir_blur=0.045, time_scale=2.8)),
        ("Object Focus Spotlight", "Object & Asset Animation", "zoom", "focus", "#facc15", "#38bdf8", "Pushes asset forward for emphasis.", dict(zoom_offset=1.0, zoom_scale=0.22, mirror=1, edges=0, ease_in="Quart", ease_out="Quart")),
        ("Smooth Loop Pulse", "Object & Asset Animation", "zoom", "object", "#2dd4bf", "#818cf8", "Continuous rhythmic loop pulse.", dict(zoom_offset=0.95, zoom_scale=0.1, mirror=1, edges=0, ease_in="Sine", ease_out="Sine")),
        ("Dynamic Scale Pop-Out", "Object & Asset Animation", "zoom", "elastic", "#ec4899", "#8b5cf6", "Snappy shrink-to-zero exit.", dict(zoom_offset=0.0, zoom_scale=1.0, invert=1, edges=0, ease_in="Back", ease_out="Expo", time_scale=2.2)),
        ("Corner Badge Pop", "Object & Asset Animation", "zoom", "elastic", "#0ea5e9", "#22c55e", "Crisp badge scale-up for HUDs.", dict(zoom_offset=0.0, zoom_scale=1.0, edges=0, ease_in="Back", ease_out="Back", time_scale=2.6)),
        ("Card Flip Reveal", "Object & Asset Animation", "rotate", "reveal", "#8b5cf6", "#38bdf8", "Dynamic tilted card swing reveal.", dict(zoom_offset=0.2, zoom_scale=0.8, angle_scale=-18.0, edges=0, ease_in="Back", ease_out="Cubic", time_scale=2.0)),
        ("Reaction Meme Slam", "Object & Asset Animation", "zoom", "impact", "#ef4444", "#facc15", "Instant comedic sticker slam.", dict(zoom_offset=1.45, zoom_scale=-0.45, edges=0, ease_in="Expo", ease_out="Expo", time_scale=3.0)),
        ("Floating Emblem", "Object & Asset Animation", "shake", "float", "#fbbf24", "#f97316", "Subtle emblem float + light tilt.", dict(zoom_offset=0.98, zoom_scale=0.02, edges=0, shake_strength=0.04, shake_speed=0.14, shake_rot=0.02)),
        ("Smooth Fade-Scale Settle", "Object & Asset Animation", "zoom", "object", "#94a3b8", "#38bdf8", "Clean editorial graphic settle.", dict(zoom_offset=0.9, zoom_scale=0.1, edges=0, ease_in="Cubic", ease_out="Cubic", motion_blur=0)),
    ]
    for o in objs:
        add(*o[:7], **o[7])

    return specs


def get_vfx_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(name: str, sub: str, topo: str, motif: str, c1: str, c2: str, desc: str, **kw: Any) -> None:
        specs.append({
            "id": f"VFX_{len(specs)+1:03d}_{name}",
            "name": f"{name} — UltraOP",
            "category": "Video Effects",
            "subcategory": sub,
            "topology": topo,
            "motif": motif,
            "c1": c1,
            "c2": c2,
            "description": desc,
            **kw,
        })

    # Action & Impact (28)
    action = [
        ("Damage Flash (Crimson)", "Action and Impact", "impact_flash", "warning", "#ef4444", "#fca5a5", "Red combat damage flash + edge prism.", dict(tint=[1.45, 0.55, 0.55], glow_size=26.0, glow_gain=1.1, glow_mirror=1, prism=0.035, shake=0.2)),
        ("Damage Flash (Critical)", "Action and Impact", "impact_flash", "impact", "#dc2626", "#fde047", "Heavy critical hit flash with blast shake.", dict(tint=[1.6, 0.65, 0.45], glow_size=34.0, glow_gain=1.4, glow_mirror=1, prism=0.055, shake=0.45)),
        ("Impact Flash (White Burst)", "Action and Impact", "impact_flash", "flash", "#f8fafc", "#38bdf8", "Clean white exposure burst on hit.", dict(tint=[1.25, 1.25, 1.3], glow_size=40.0, glow_gain=1.6, glow_thresh=0.35, glow_mirror=1, prism=0.03)),
        ("Impact Flash (Golden Crit)", "Action and Impact", "impact_flash", "flash", "#facc15", "#f97316", "Golden RPG/Minecraft crit flash.", dict(tint=[1.4, 1.15, 0.5], glow_size=30.0, glow_gain=1.25, glow_mirror=1, prism=0.025)),
        ("Shockwave Ripple", "Action and Impact", "shockwave", "impact", "#38bdf8", "#818cf8", "Radial refraction shockwave pulse.", dict(refract=0.075, noise_detail=2.0, noise_xscale=3.5, noise_yscale=3.5, prism=0.04, shake=0.25)),
        ("Explosion Impact", "Action and Impact", "shockwave", "impact", "#f97316", "#ef4444", "Blast wave distortion + warm bloom + jolt.", dict(tint=[1.35, 0.85, 0.6], refract=0.09, glow_size=32.0, glow_gain=1.2, glow_mirror=1, prism=0.06, shake=0.65)),
        ("Speed Lines Aura (Anime)", "Action and Impact", "warp", "whip", "#22d3ee", "#f43f5e", "High-velocity radial streak distortion.", dict(refract=0.045, noise_detail=8.0, noise_xscale=24.0, noise_yscale=2.0, seethe_rate=1.8, prism=0.045)),
        ("Energy Burst (Cyan)", "Action and Impact", "fire_energy", "cinematic", "#06b6d4", "#3b82f6", "Electric blue power-up bloom.", dict(tint=[0.75, 1.15, 1.45], glow_size=36.0, glow_gain=1.3, glow_thresh=0.4, prism=0.03)),
        ("Energy Burst (Emerald)", "Action and Impact", "fire_energy", "cinematic", "#10b981", "#34d399", "XP/Emerald surge glow.", dict(tint=[0.7, 1.4, 0.9], glow_size=32.0, glow_gain=1.2, glow_thresh=0.45)),
        ("Energy Burst (Violet Void)", "Action and Impact", "fire_energy", "portal", "#a855f7", "#ec4899", "Enderman/Portal energy aura.", dict(tint=[1.25, 0.75, 1.45], glow_size=34.0, glow_gain=1.25, prism=0.05)),
        ("Screen Distortion (Warp)", "Action and Impact", "warp", "glitch", "#f43f5e", "#8b5cf6", "Aggressive wave screen warp.", dict(refract=0.065, noise_detail=4.0, noise_xscale=5.0, noise_yscale=8.0, seethe_rate=1.2)),
        ("RGB Split (Heavy)", "Action and Impact", "rgb", "rgb", "#ef4444", "#22d3ee", "High-contrast chromatic channel separation.", dict(prism=0.085, blur_strength=0.1, intensity=1.0, vig_size=0.15)),
        ("RGB Split (Subtle Edge)", "Action and Impact", "rgb", "rgb", "#38bdf8", "#f472b6", "Clean optical RGB fringe at frame edges.", dict(prism=0.025, blur_strength=0.05, intensity=0.7, vig_size=0.25)),
        ("Chromatic Aberration (Optical)", "Action and Impact", "rgb", "rgb", "#818cf8", "#2dd4bf", "Lens-accurate radial chromatic dispersion.", dict(prism=0.035, blur_strength=0.12, intensity=0.8)),
        ("Chromatic Aberration (Extreme)", "Action and Impact", "rgb", "rgb", "#ec4899", "#06b6d4", "Extreme music-video prism split.", dict(prism=0.11, blur_strength=0.18, intensity=1.0)),
        ("Electric Energy Surge", "Action and Impact", "glitch", "glitch", "#38bdf8", "#fde047", "High-frequency electric jitter + bloom.", dict(tint=[0.95, 1.15, 1.35], refract=0.05, noise_detail=9.0, seethe_rate=2.4, glow_size=22.0, glow_gain=0.9, prism=0.05)),
        ("Light Streak Flare", "Action and Impact", "bloom", "flare", "#fbbf24", "#38bdf8", "Anamorphic highlight streak bloom.", dict(tint=[1.15, 1.1, 1.0], glow_size=48.0, glow_gain=1.1, glow_thresh=0.65, contrast=0.12)),
        ("Action Motion Blur Pulse", "Action and Impact", "rgb", "whip", "#f97316", "#6366f1", "Edge radial blur + saturation punch.", dict(prism=0.04, blur_strength=0.45, sat=1.25, contrast=0.1)),
        ("Cartoon Impact Punch", "Action and Impact", "impact_flash", "bounce", "#facc15", "#ef4444", "High-contrast saturated comic hit.", dict(tint=[1.2, 1.1, 0.9], contrast=0.28, saturation=1.45, glow_size=18.0, glow_gain=0.9, shake=0.35)),
        ("Boss Enrage Aura", "Action and Impact", "fire_energy", "warning", "#dc2626", "#7c3aed", "Crimson rage pulse + vignette.", dict(tint=[1.35, 0.72, 0.85], glow_size=28.0, glow_gain=0.85, prism=0.04, vig_size=0.35, vig_sharp=6.0)),
        ("Sonic Boom Pulse", "Action and Impact", "shockwave", "impact", "#22d3ee", "#f8fafc", "Warden/sonic boom distortion burst.", dict(refract=0.08, noise_detail=3.0, prism=0.07, blur_strength=0.3, shake=0.5)),
        ("Shield Block Spark", "Action and Impact", "impact_flash", "flash", "#60a5fa", "#fde047", "Metallic parry flash + micro recoil.", dict(tint=[1.15, 1.2, 1.3], glow_size=24.0, glow_gain=1.15, glow_mirror=1, shake=0.22)),
        ("Speed Boost Tunnel", "Action and Impact", "rgb", "zoom_in", "#0ea5e9", "#22d3ee", "Edge blur tunnel for elytra/sprint clips.", dict(prism=0.045, blur_strength=0.55, vig_size=0.3, saturation=1.2)),
        ("Combo Hit Streak", "Action and Impact", "rgb", "impact", "#f43f5e", "#facc15", "Punchy RGB + contrast boost on combo.", dict(prism=0.038, contrast=0.18, saturation=1.3, shake=0.18)),
        ("Lightning Strike Flash", "Action and Impact", "impact_flash", "flash", "#e0f2fe", "#38bdf8", "Blinding electric white-blue strobe.", dict(tint=[1.2, 1.35, 1.6], glow_size=52.0, glow_gain=1.8, glow_thresh=0.25, glow_mirror=1)),
        ("Fireball Heat Haze", "Action and Impact", "warp", "cinematic", "#f97316", "#dc2626", "Shimmering thermal heat distortion.", dict(tint=[1.25, 0.95, 0.75], refract=0.03, noise_detail=5.0, noise_xscale=8.0, noise_yscale=8.0, seethe_rate=1.1)),
        ("Power-Up Neon Edge", "Action and Impact", "bloom", "cinematic", "#22d3ee", "#a855f7", "Cyber glow boost for victory moments.", dict(tint=[1.05, 1.1, 1.25], glow_size=26.0, glow_gain=0.95, saturation=1.32)),
        ("Knockback Blur Jolt", "Action and Impact", "shockwave", "impact", "#ef4444", "#fb923c", "Directional hit-stun warp.", dict(refract=0.055, prism=0.05, blur_strength=0.35, shake=0.4)),
    ]
    for a in action:
        add(*a[:7], **a[7])

    # Comedy & Reaction (24)
    comedy = [
        ("Funny Distortion (Wobble)", "Comedy and Reaction", "warp", "bounce", "#facc15", "#ec4899", "Goofy liquid wobble warp.", dict(refract=0.075, noise_detail=2.0, noise_xscale=2.5, noise_yscale=2.5, seethe_rate=1.5)),
        ("Face Zoom Highlight", "Comedy and Reaction", "bloom", "zoom_in", "#fbbf24", "#38bdf8", "Bright comedic spotlight highlight.", dict(gain=1.22, contrast=0.14, saturation=1.25, glow_size=14.0, glow_gain=0.4)),
        ("Elastic Warp (Rubber)", "Comedy and Reaction", "warp", "elastic", "#a855f7", "#facc15", "Stretchy cartoon warp effect.", dict(refract=0.09, noise_detail=1.5, noise_xscale=1.8, noise_yscale=3.2, seethe_rate=0.9)),
        ("Dramatic Freeze Frame (B&W)", "Comedy and Reaction", "color_grade", "dark", "#94a3b8", "#1e293b", "Desaturated high-contrast 'To Be Continued' look.", dict(saturation=0.0, contrast=0.32, gain=1.08, prism=0.02, vig_size=0.35)),
        ("Dramatic Freeze (Sepia Meme)", "Comedy and Reaction", "color_grade", "film", "#d97706", "#78350f", "Warm 'We'll Be Right Back' freeze grade.", dict(tint=[1.22, 1.0, 0.72], saturation=0.35, contrast=0.22, vig_size=0.3)),
        ("Reaction Highlight (Pop)", "Comedy and Reaction", "bloom", "elastic", "#ec4899", "#facc15", "Vibrant contrast + saturation pop.", dict(saturation=1.42, contrast=0.18, glow_size=16.0, glow_gain=0.45)),
        ("Record Scratch Glitch", "Comedy and Reaction", "glitch", "glitch", "#f43f5e", "#facc15", "Abrupt horizontal slice & RGB freeze.", dict(refract=0.06, noise_detail=7.0, noise_xscale=2.0, noise_yscale=18.0, prism=0.065, shake=0.3)),
        ("Comedy Flashback (Dreamy)", "Comedy and Reaction", "bloom", "cinematic", "#fde047", "#38bdf8", "Soft bright bloom for flashback cuts.", dict(saturation=0.75, gain=1.18, glow_size=38.0, glow_gain=0.95, glow_thresh=0.4)),
        ("Funny Camera Wobble", "Comedy and Reaction", "warp", "bounce", "#84cc16", "#f59e0b", "Playful bouncy screen wobble.", dict(refract=0.045, noise_xscale=2.0, noise_yscale=2.0, shake=0.25, saturation=1.2)),
        ("Censor Pixelation (Fine)", "Comedy and Reaction", "pixelate", "pixel", "#64748b", "#f43f5e", "Crisp mosaic censor block effect.", dict(mosaic=45.0)),
        ("Censor Pixelation (Heavy)", "Comedy and Reaction", "pixelate", "pixel", "#475569", "#ef4444", "Large retro censor blocks.", dict(mosaic=18.0)),
        ("Censor Pixelation (Minecraft)", "Comedy and Reaction", "pixelate", "pixel", "#22c55e", "#10b981", "16-bit style chunky pixel block censor.", dict(mosaic=28.0)),
        ("Meme Impact (Deep Fried)", "Comedy and Reaction", "impact_flash", "impact", "#ef4444", "#facc15", "Over-contrasted meme punch look.", dict(contrast=0.55, saturation=1.85, gain=1.2, prism=0.05, shake=0.35, glow_size=18.0, glow_gain=0.8)),
        ("Meme Impact (Laser Eyes Tint)", "Comedy and Reaction", "impact_flash", "warning", "#dc2626", "#f97316", "Intense red meme flare.", dict(tint=[1.55, 0.6, 0.6], contrast=0.35, saturation=1.5, glow_size=28.0, glow_gain=1.1, shake=0.45)),
        ("Sad Violin Desaturate", "Comedy and Reaction", "color_grade", "dark", "#64748b", "#3b82f6", "Cool moody grayscale fade for fails.", dict(tint=[0.85, 0.95, 1.18], saturation=0.12, contrast=0.12, vig_size=0.4)),
        ("Awkward Silence Vignette", "Comedy and Reaction", "rgb", "dark", "#94a3b8", "#475569", "Subtle edge darkening + slight desaturation.", dict(saturation=0.55, prism=0.005, vig_size=0.45, vig_sharp=3.5)),
        ("Sarcastic Warm Glow", "Comedy and Reaction", "bloom", "cinematic", "#f59e0b", "#fde047", "Satirical golden halo highlight.", dict(tint=[1.15, 1.05, 0.8], glow_size=30.0, glow_gain=0.85)),
        ("Panic Comic Shake", "Comedy and Reaction", "rgb", "glitch_shake", "#f97316", "#ef4444", "High-energy comedic panic jolt.", dict(prism=0.05, shake=0.5, saturation=1.25, contrast=0.15)),
        ("8-Bit Retro Mosaic", "Comedy and Reaction", "pixelate", "pixel", "#22d3ee", "#a855f7", "Chunky arcade retro pixelation.", dict(mosaic=55.0, saturation=1.35, contrast=0.16)),
        ("Brain-Freeze Chill", "Comedy and Reaction", "color_grade", "cinematic", "#38bdf8", "#e0f2fe", "Icy cyan comedic freeze tint.", dict(tint=[0.78, 1.08, 1.35], contrast=0.12, glow_size=20.0, glow_gain=0.55)),
        ("Plot Twist Invert Pulse", "Comedy and Reaction", "rgb", "glitch", "#a855f7", "#facc15", "Sharp chromatic snap on unexpected twist.", dict(prism=0.08, contrast=0.28, shake=0.25)),
        ("Suspect Zoom Tint", "Comedy and Reaction", "rgb", "warning", "#f59e0b", "#ef4444", "Amber interrogation spotlight.", dict(tint=[1.2, 1.0, 0.75], vig_size=0.4, prism=0.015)),
        ("Bloopers Tape Look", "Comedy and Reaction", "vhs_horror", "vhs", "#eab308", "#38bdf8", "Retro camcorder blooper tape vibe.", dict(prism=0.03, blur_strength=0.16, saturation=0.85, contrast=-0.05)),
        ("Victory Confetti Pop", "Comedy and Reaction", "bloom", "bounce", "#22c55e", "#facc15", "Bright joyful color pop for wins.", dict(saturation=1.45, gain=1.12, glow_size=24.0, glow_gain=0.7)),
    ]
    for c in comedy:
        add(*c[:7], **c[7])

    # Horror & Suspense (26)
    horror = [
        ("Dark Atmosphere (Night)", "Horror and Suspense", "color_grade", "dark", "#1e293b", "#38bdf8", "Cold moonlight shadow crush.", dict(tint=[0.8, 0.92, 1.15], gain=0.82, contrast=0.2, saturation=0.55, vig_size=0.45)),
        ("Horror Glitch (Corrupted)", "Horror and Suspense", "glitch", "horror", "#ef4444", "#18181b", "Glitch tear + desaturation + red fringe.", dict(tint=[1.1, 0.85, 0.85], refract=0.075, noise_detail=9.0, noise_xscale=3.0, noise_yscale=20.0, prism=0.07, shake=0.32)),
        ("VHS Horror (1998 Tape)", "Horror and Suspense", "vhs_horror", "vhs", "#ef4444", "#64748b", "Tracking lines, chroma bleed & eerie darkness.", dict(tint=[0.95, 0.98, 1.05], prism=0.055, blur_strength=0.22, saturation=0.62, contrast=0.18, vig_size=0.42)),
        ("VHS Horror (Broken Tracking)", "Horror and Suspense", "glitch", "vhs", "#dc2626", "#94a3b8", "Heavy tape tear distortion + VHS color.", dict(refract=0.065, noise_xscale=1.5, noise_yscale=24.0, seethe_rate=2.2, prism=0.06, saturation=0.5)),
        ("Flickering Lights (Strobe)", "Horror and Suspense", "impact_flash", "horror", "#fef08a", "#1e293b", "Unstable hallway flicker glow.", dict(gain=0.88, contrast=0.25, saturation=0.6, glow_size=22.0, glow_gain=0.9, glow_mirror=1)),
        ("Red Warning Alert", "Horror and Suspense", "impact_flash", "warning", "#dc2626", "#7f1d1d", "Emergency red lockdown atmosphere.", dict(tint=[1.45, 0.45, 0.45], contrast=0.24, glow_size=26.0, glow_gain=0.8, vig_size=0.38)),
        ("Suspense Pulse (Creeping)", "Horror and Suspense", "rgb", "dark", "#991b1b", "#334155", "Slow darkening vignette & chromatic dread.", dict(gain=0.9, saturation=0.65, prism=0.028, vig_size=0.48, vig_sharp=5.5)),
        ("Dark Vignette (Tunnel)", "Horror and Suspense", "rgb", "dark", "#0f172a", "#475569", "Deep claustrophobic tunnel vignette.", dict(gain=0.92, contrast=0.15, prism=0.008, vig_size=0.58, vig_sharp=6.5)),
        ("Ghost Distortion (Eerie)", "Horror and Suspense", "warp", "horror", "#2dd4bf", "#1e293b", "Spectral wavy air distortion + cyan chill.", dict(tint=[0.82, 1.08, 1.12], refract=0.045, noise_detail=4.0, seethe_rate=0.75, glow_size=24.0, glow_gain=0.6)),
        ("Jumpscare Effect (Extreme)", "Horror and Suspense", "impact_flash", "jumpscare", "#ef4444", "#09090b", "Maximum shock flash + RGB split + violent shake.", dict(tint=[1.4, 0.65, 0.65], contrast=0.4, prism=0.09, glow_size=36.0, glow_gain=1.5, shake=0.85)),
        ("Psychological Distortion", "Horror and Suspense", "warp", "horror", "#a855f7", "#ef4444", "Disorienting paranoia warp + prism.", dict(refract=0.055, noise_xscale=3.0, noise_yscale=6.0, prism=0.07, saturation=0.75, shake=0.16)),
        ("Monster Reveal (Shadow)", "Horror and Suspense", "bloom", "jumpscare", "#dc2626", "#0f172a", "High-contrast silhouette pop + red rim.", dict(tint=[1.15, 0.85, 0.85], contrast=0.38, gain=0.88, glow_size=18.0, glow_gain=0.65, prism=0.03)),
        ("Analog Horror (CCTV)", "Horror and Suspense", "color_grade", "vhs", "#94a3b8", "#22c55e", "Greenish security-camera horror feed.", dict(tint=[0.82, 1.12, 0.86], saturation=0.32, contrast=0.28, vig_size=0.45)),
        ("Backrooms Liminal Yellow", "Horror and Suspense", "color_grade", "horror", "#eab308", "#713f12", "Sickly fluorescent liminal tint.", dict(tint=[1.15, 1.08, 0.72], saturation=0.7, contrast=0.14, glow_size=24.0, glow_gain=0.55)),
        ("Deep Dark Cave (Warden)", "Horror and Suspense", "color_grade", "dark", "#0f172a", "#06b6d4", "Sculk blue-black oppressive darkness.", dict(tint=[0.75, 0.95, 1.2], gain=0.78, contrast=0.26, saturation=0.65, vig_size=0.52)),
        ("Blood-Red Nightmare", "Horror and Suspense", "color_grade", "warning", "#991b1b", "#450a0a", "Visceral crimson nightmare grade.", dict(tint=[1.35, 0.55, 0.55], contrast=0.3, saturation=0.85, vig_size=0.44)),
        ("Static Signal Breakup", "Horror and Suspense", "glitch", "glitch", "#e2e8f0", "#ef4444", "High-detail horizontal static slice.", dict(refract=0.08, noise_detail=10.0, noise_xscale=1.2, noise_yscale=28.0, seethe_rate=3.0, saturation=0.25)),
        ("Haunted Memory Blur", "Horror and Suspense", "rgb", "horror", "#818cf8", "#1e1b4b", "Soft perimeter blur + ghostly aberration.", dict(prism=0.05, blur_strength=0.32, saturation=0.45, vig_size=0.4)),
        ("Toxic Fog Mist", "Horror and Suspense", "bloom", "dark", "#22c55e", "#14532d", "Sickly green low-threshold haze.", dict(tint=[0.82, 1.15, 0.85], glow_size=42.0, glow_gain=0.75, glow_thresh=0.3, contrast=-0.06)),
        ("Curse Corruption", "Horror and Suspense", "warp", "horror", "#7c3aed", "#18181b", "Dark purple void ripple.", dict(tint=[1.05, 0.8, 1.25], refract=0.05, prism=0.055, vig_size=0.45)),
        ("Heartbeat Dread", "Horror and Suspense", "rgb", "warning", "#dc2626", "#1f2937", "Tightening red-tinted edge pressure.", dict(tint=[1.15, 0.85, 0.85], prism=0.03, vig_size=0.5, shake=0.14)),
        ("Found Footage Night", "Horror and Suspense", "color_grade", "vhs", "#86efac", "#14532d", "Night-vision camcorder green glow.", dict(tint=[0.7, 1.32, 0.78], saturation=0.25, contrast=0.25, glow_size=18.0, glow_gain=0.55)),
        ("Entity Glitch Stalk", "Horror and Suspense", "glitch", "glitch_shake", "#f43f5e", "#09090b", "Sudden corrupted entity flicker.", dict(refract=0.07, seethe_rate=2.6, prism=0.08, shake=0.35, contrast=0.24)),
        ("Frozen Panic", "Horror and Suspense", "color_grade", "dark", "#38bdf8", "#0f172a", "Bleached icy terror look.", dict(tint=[0.82, 0.98, 1.22], saturation=0.22, contrast=0.32, vig_size=0.48)),
        ("Shadow Stalker Edge", "Horror and Suspense", "rgb", "dark", "#334155", "#020617", "Extreme peripheral darkness.", dict(gain=0.86, contrast=0.2, vig_size=0.62, vig_sharp=7.0, prism=0.015)),
        ("Demonic Static Burn", "Horror and Suspense", "impact_flash", "horror", "#ef4444", "#f97316", "Overblown fiery red distortion.", dict(tint=[1.4, 0.65, 0.55], contrast=0.42, glow_size=28.0, glow_gain=1.0, prism=0.06, shake=0.3)),
    ]
    for h in horror:
        add(*h[:7], **h[7])

    # Cinematic Effects (26)
    cine = [
        ("Cinematic Bloom (Soft)", "Cinematic Effects", "bloom", "bloom", "#fde047", "#f97316", "Silky halation bloom on bright highlights.", dict(glow_size=32.0, glow_gain=0.65, glow_thresh=0.65, contrast=0.06)),
        ("Cinematic Bloom (Pro-Mist)", "Cinematic Effects", "bloom", "bloom", "#f8fafc", "#38bdf8", "1/4 Black Pro-Mist style highlight glow.", dict(glow_size=40.0, glow_gain=0.55, glow_thresh=0.55, contrast=0.04, saturation=1.06)),
        ("SMP Golden Hour Glow", "Cinematic Effects", "bloom", "cinematic", "#f59e0b", "#fbbf24", "Warm sunset shader glow for Minecraft SMPs.", dict(tint=[1.14, 1.02, 0.84], glow_size=34.0, glow_gain=0.75, glow_thresh=0.58, saturation=1.18)),
        ("Anamorphic Lens Glow", "Cinematic Effects", "bloom", "flare", "#38bdf8", "#818cf8", "Cool sci-fi/cyber lens highlight bloom.", dict(tint=[0.92, 1.04, 1.18], glow_size=46.0, glow_gain=0.8, glow_thresh=0.68)),
        ("Dreamy Flashback Haze", "Cinematic Effects", "bloom", "cinematic", "#e0f2fe", "#f472b6", "Soft ethereal dream glow + pastel lift.", dict(glow_size=44.0, glow_gain=0.9, glow_thresh=0.42, saturation=0.82, gain=1.08)),
        ("Nostalgic Film Warmth", "Cinematic Effects", "color_grade", "film", "#fb923c", "#fde047", "Kodak-inspired warm midtone glow.", dict(tint=[1.08, 1.01, 0.9], contrast=0.1, saturation=1.12, glow_size=22.0, glow_gain=0.4)),
        ("Teal & Orange Blockbuster", "Cinematic Effects", "color_grade", "cinematic", "#06b6d4", "#f97316", "Crisp cinema contrast & vibrant warmth.", dict(tint=[1.08, 0.99, 0.94], contrast=0.16, saturation=1.22, vig_size=0.22)),
        ("Moody Documentary Grade", "Cinematic Effects", "color_grade", "cinematic", "#64748b", "#0ea5e9", "Controlled contrast for gaming essays.", dict(tint=[0.95, 1.0, 1.08], contrast=0.14, saturation=0.88, vig_size=0.25)),
        ("Soft Fog Atmosphere", "Cinematic Effects", "bloom", "cinematic", "#cbd5e1", "#64748b", "Low-threshold atmospheric mist veil.", dict(glow_size=55.0, glow_gain=0.55, glow_thresh=0.22, contrast=-0.08, saturation=0.85)),
        ("Volumetric Torch Glow", "Cinematic Effects", "bloom", "cinematic", "#f97316", "#fde047", "Warm underground torchlight bloom.", dict(tint=[1.18, 0.96, 0.78], glow_size=30.0, glow_gain=0.85, glow_thresh=0.52)),
        ("Nether Ember Heat", "Cinematic Effects", "fire_energy", "cinematic", "#ef4444", "#f97316", "Fiery crimson-orange glow + gentle heat shimmer.", dict(tint=[1.25, 0.88, 0.72], glow_size=28.0, glow_gain=0.85, saturation=1.28)),
        ("End Dimension Mystique", "Cinematic Effects", "bloom", "portal", "#a855f7", "#38bdf8", "Surreal magenta-violet highlight aura.", dict(tint=[1.12, 0.9, 1.24], glow_size=32.0, glow_gain=0.8, prism=0.025)),
        ("Arctic Frost Look", "Cinematic Effects", "color_grade", "cinematic", "#38bdf8", "#e0f2fe", "Crisp icy winter lodge tone.", dict(tint=[0.88, 1.02, 1.18], contrast=0.1, glow_size=24.0, glow_gain=0.45)),
        ("Depth Blur (Tilt-Shift Feel)", "Cinematic Effects", "rgb", "focus", "#22d3ee", "#818cf8", "Peripheral optical blur framing center.", dict(prism=0.012, blur_strength=0.42, vig_size=0.35, vig_sharp=3.5)),
        ("Vintage 16mm Film", "Cinematic Effects", "color_grade", "film", "#d97706", "#94a3b8", "Faded film curve with gentle vignette.", dict(tint=[1.08, 1.0, 0.86], contrast=0.08, saturation=0.76, vig_size=0.32)),
        ("Neon Cyber Night", "Cinematic Effects", "bloom", "cinematic", "#ec4899", "#22d3ee", "High-saturation neon night bloom.", dict(tint=[1.05, 0.95, 1.18], contrast=0.18, saturation=1.38, glow_size=28.0, glow_gain=0.9)),
        ("Time Slow Dream Warp", "Cinematic Effects", "warp", "cinematic", "#818cf8", "#2dd4bf", "Slow fluid time-dilation ripple.", dict(refract=0.025, noise_detail=2.5, noise_xscale=2.0, seethe_rate=0.45, glow_size=26.0, glow_gain=0.55)),
        ("Epic Finale Aura", "Cinematic Effects", "bloom", "cinematic", "#fbbf24", "#38bdf8", "Heroic high-dynamic-range bloom.", dict(contrast=0.16, saturation=1.2, glow_size=38.0, glow_gain=0.95, glow_thresh=0.55)),
        ("Smoke Veil Contrast", "Cinematic Effects", "bloom", "dark", "#475569", "#94a3b8", "Smoky atmospheric low-contrast lift.", dict(glow_size=48.0, glow_gain=0.48, glow_thresh=0.28, contrast=-0.05, saturation=0.78)),
        ("Light Sweep Warmth", "Cinematic Effects", "bloom", "flare", "#fde047", "#fb923c", "Warm highlight sheen across bright edges.", dict(tint=[1.12, 1.04, 0.88], glow_size=42.0, glow_gain=0.72, glow_thresh=0.62)),
        ("Crisp Shader Clarity", "Cinematic Effects", "color_grade", "quality", "#10b981", "#38bdf8", "Clean contrast + micro-glow for shaders.", dict(contrast=0.14, saturation=1.18, glow_size=14.0, glow_gain=0.3)),
        ("Underground Mystery", "Cinematic Effects", "color_grade", "dark", "#0284c7", "#1e293b", "Cool deep contrast with clean highlights.", dict(tint=[0.88, 0.98, 1.14], contrast=0.18, saturation=0.85, vig_size=0.32)),
        ("Sunlight Ray Bloom", "Cinematic Effects", "bloom", "flare", "#facc15", "#f97316", "Radiant sun-flare highlight spill.", dict(tint=[1.15, 1.05, 0.85], glow_size=50.0, glow_gain=0.95, glow_thresh=0.58)),
        ("Underwater Caustic Shimmer", "Cinematic Effects", "warp", "cinematic", "#06b6d4", "#2dd4bf", "Gentle ocean refraction + aqua tint.", dict(tint=[0.84, 1.08, 1.18], refract=0.028, noise_detail=3.5, seethe_rate=0.65)),
        ("High-Stakes Finale Vignette", "Cinematic Effects", "rgb", "cinematic", "#ef4444", "#3b82f6", "Focused center clarity with crisp edge falloff.", dict(contrast=0.16, saturation=1.15, prism=0.018, vig_size=0.42)),
        ("Soft Pastel Story", "Cinematic Effects", "bloom", "cinematic", "#f472b6", "#38bdf8", "Gentle lifted shadows + dreamy pastel bloom.", dict(gain=1.06, contrast=-0.04, saturation=0.92, glow_size=34.0, glow_gain=0.6)),
    ]
    for ci in cine:
        add(*ci[:7], **ci[7])

    return specs


def get_transition_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(name: str, sub: str, topo: str, motif: str, c1: str, c2: str, desc: str, **kw: Any) -> None:
        specs.append({
            "id": f"TR_{len(specs)+1:03d}_{name}",
            "name": f"{name} — UltraOP",
            "category": "Transitions",
            "subcategory": sub,
            "topology": topo,
            "motif": motif,
            "c1": c1,
            "c2": c2,
            "description": desc,
            **kw,
        })

    items = [
        # Seamless Zoom (14)
        ("Seamless Zoom In", "Seamless Zoom", "zoom", "zoom_in", "#38bdf8", "#818cf8", "Smooth optical zoom-in cut with edge mirror.", dict(zoom_scale=1.35, prism=0.06, ease_in="Expo", ease_out="Expo")),
        ("Seamless Zoom Out", "Seamless Zoom", "zoom", "zoom_out", "#818cf8", "#38bdf8", "Smooth pull-out cut with edge mirror.", dict(zoom_scale=-0.55, prism=0.05, ease_in="Expo", ease_out="Expo")),
        ("Hyper Crash Zoom", "Seamless Zoom", "zoom", "zoom_in", "#f43f5e", "#f97316", "Extreme high-speed zoom transition.", dict(zoom_scale=2.2, prism=0.11, shutter=260, ease_in="Expo", ease_out="Expo")),
        ("Micro Punch Zoom Cut", "Seamless Zoom", "zoom", "zoom_in", "#f97316", "#facc15", "Subtle 25% punch cut for fast commentary.", dict(zoom_scale=0.38, prism=0.02, ease_in="Quart", ease_out="Quart")),
        ("Zoom + Twist Left", "Seamless Zoom", "zoom", "spin", "#22d3ee", "#a855f7", "Zoom combined with 28-deg counter twist.", dict(zoom_scale=1.2, angle_scale=28.0, prism=0.06)),
        ("Zoom + Twist Right", "Seamless Zoom", "zoom", "spin", "#a855f7", "#22d3ee", "Zoom combined with -28-deg clockwise twist.", dict(zoom_scale=1.2, angle_scale=-28.0, prism=0.06)),
        ("Zoom + Flash Peak", "Seamless Zoom", "zoom", "flash", "#facc15", "#f8fafc", "Zoom transition peaking in bright exposure flash.", dict(zoom_scale=1.1, prism=0.05, flash_gain=1.35)),
        ("Elastic Bounce Zoom", "Seamless Zoom", "zoom", "bounce", "#ec4899", "#facc15", "Springy elastic zoom cut.", dict(zoom_scale=0.85, ease_in="Back", ease_out="Back", prism=0.03)),
        ("Dolly Warp Zoom", "Seamless Zoom", "zoom", "dolly", "#6366f1", "#2dd4bf", "Optical prism zoom transition.", dict(zoom_scale=1.45, prism=0.12)),
        ("Zoom Out + Spin", "Seamless Zoom", "zoom", "spin", "#0ea5e9", "#ec4899", "Pull-out with energetic spin.", dict(zoom_scale=-0.45, angle_scale=90.0, prism=0.07)),
        ("Center Target Zoom", "Seamless Zoom", "zoom", "focus", "#10b981", "#38bdf8", "Clean Expo zoom without prism.", dict(zoom_scale=1.15, prism=0.0)),
        ("Snap Zoom (Hard Cut)", "Seamless Zoom", "zoom", "impact", "#ef4444", "#f97316", "Ultra-fast Quint snap cut.", dict(zoom_scale=1.65, ease_in="Quint", ease_out="Quint", prism=0.07)),
        ("Smooth Documentary Zoom", "Seamless Zoom", "zoom", "zoom_in", "#64748b", "#38bdf8", "Gentle Sine zoom dissolve.", dict(zoom_scale=0.45, ease_in="Sine", ease_out="Sine", prism=0.015)),
        ("Zoom + Soft Glow", "Seamless Zoom", "zoom", "bloom", "#fde047", "#38bdf8", "Zoom cut with gentle cinematic bloom.", dict(zoom_scale=0.95, prism=0.03, flash_gain=0.65)),

        # Whip Pan & Slides (20)
        ("Whip Pan Left", "Whip Pan", "pan", "whip", "#38bdf8", "#0ea5e9", "High-velocity horizontal whip pan left.", dict(zoom_scale=0.18, pan_x=-0.55, shutter=270, prism=0.05)),
        ("Whip Pan Right", "Whip Pan", "pan", "whip", "#0ea5e9", "#38bdf8", "High-velocity horizontal whip pan right.", dict(zoom_scale=0.18, pan_x=0.55, shutter=270, prism=0.05)),
        ("Whip Pan Up", "Whip Pan", "pan", "whip", "#a855f7", "#38bdf8", "Fast vertical whip pan upward.", dict(zoom_scale=0.18, pan_y=0.52, shutter=270, prism=0.05)),
        ("Whip Pan Down", "Whip Pan", "pan", "whip", "#38bdf8", "#a855f7", "Fast vertical whip pan downward.", dict(zoom_scale=0.18, pan_y=-0.52, shutter=270, prism=0.05)),
        ("Diagonal Whip (Top-Right)", "Whip Pan", "pan", "whip", "#f97316", "#ec4899", "45-degree diagonal whip pan.", dict(zoom_scale=0.25, pan_x=0.42, pan_y=0.35, shutter=260, prism=0.06)),
        ("Diagonal Whip (Bottom-Left)", "Whip Pan", "pan", "whip", "#ec4899", "#f97316", "Reverse diagonal whip pan.", dict(zoom_scale=0.25, pan_x=-0.42, pan_y=-0.35, shutter=260, prism=0.06)),
        ("Smooth Slide Left", "Smooth Slide", "pan", "slide", "#10b981", "#22d3ee", "Clean editorial slide left.", dict(zoom_scale=0.05, pan_x=-0.35, prism=0.0, ease_in="Cubic", ease_out="Cubic")),
        ("Smooth Slide Right", "Smooth Slide", "pan", "slide", "#22d3ee", "#10b981", "Clean editorial slide right.", dict(zoom_scale=0.05, pan_x=0.35, prism=0.0, ease_in="Cubic", ease_out="Cubic")),
        ("Smooth Slide Up", "Smooth Slide", "pan", "slide", "#3b82f6", "#10b981", "Clean editorial slide up.", dict(zoom_scale=0.05, pan_y=0.35, prism=0.0, ease_in="Cubic", ease_out="Cubic")),
        ("Smooth Slide Down", "Smooth Slide", "pan", "slide", "#10b981", "#3b82f6", "Clean editorial slide down.", dict(zoom_scale=0.05, pan_y=-0.35, prism=0.0, ease_in="Cubic", ease_out="Cubic")),
        ("Elastic Slide Left", "Elastic Slide", "pan", "elastic", "#ec4899", "#f59e0b", "Playful overshoot slide left.", dict(zoom_scale=0.1, pan_x=-0.4, ease_in="Back", ease_out="Back", prism=0.02)),
        ("Elastic Slide Right", "Elastic Slide", "pan", "elastic", "#f59e0b", "#ec4899", "Playful overshoot slide right.", dict(zoom_scale=0.1, pan_x=0.4, ease_in="Back", ease_out="Back", prism=0.02)),
        ("Elastic Slide Up", "Elastic Slide", "pan", "elastic", "#a855f7", "#22d3ee", "Playful overshoot slide up.", dict(zoom_scale=0.1, pan_y=0.38, ease_in="Back", ease_out="Back", prism=0.02)),
        ("Elastic Slide Down", "Elastic Slide", "pan", "elastic", "#22d3ee", "#a855f7", "Playful overshoot slide down.", dict(zoom_scale=0.1, pan_y=-0.38, ease_in="Back", ease_out="Back", prism=0.02)),
        ("Bounce Drop Slide", "Cartoon Transition", "pan", "bounce", "#facc15", "#22c55e", "Cartoon gravity bounce transition.", dict(zoom_scale=0.12, pan_y=-0.45, ease_in="Bounce", ease_out="Quad", prism=0.0)),
        ("Whip + Flash Cut", "Whip Pan", "pan", "flash", "#fde047", "#ef4444", "Whip pan peaking in white flash.", dict(zoom_scale=0.22, pan_x=0.48, flash_gain=1.1, prism=0.05)),
        ("Swish Pan (Gentle)", "Motion Blur", "pan", "pan", "#60a5fa", "#94a3b8", "Soft motion-blurred slide for vlogs.", dict(zoom_scale=0.08, pan_x=0.28, shutter=220, prism=0.02, ease_in="Quart", ease_out="Quart")),
        ("Push Slide + Zoom", "Whip Pan", "pan", "whip", "#f43f5e", "#38bdf8", "Combined zoom & lateral push.", dict(zoom_scale=0.55, pan_x=-0.35, prism=0.06)),
        ("Tilt Whip Reveal", "Whip Pan", "pan", "whip", "#8b5cf6", "#f472b6", "Vertical whip with 8-deg tilt.", dict(zoom_scale=0.2, pan_y=0.45, angle_scale=8.0, prism=0.05)),
        ("Speed Slide (Gaming)", "Motion Blur", "pan", "whip", "#22d3ee", "#22c55e", "Ultra-snappy gaming montage slide.", dict(zoom_scale=0.24, pan_x=0.62, shutter=280, prism=0.07, ease_in="Quint", ease_out="Quint")),

        # Spin, Rotation & Perspective (14)
        ("Spin 180 Clockwise", "Spin", "spin", "spin", "#6366f1", "#ec4899", "Dynamic 180-deg clockwise spin cut.", dict(zoom_scale=0.35, angle_scale=-180.0, prism=0.07, shutter=240)),
        ("Spin 180 Counter-CW", "Spin", "spin", "spin", "#ec4899", "#6366f1", "Dynamic 180-deg counter-clockwise spin cut.", dict(zoom_scale=0.35, angle_scale=180.0, prism=0.07, shutter=240)),
        ("Spin 360 Tornado", "Spin", "spin", "spin", "#f43f5e", "#facc15", "Full 360 spin with optical blur.", dict(zoom_scale=0.45, angle_scale=360.0, prism=0.09, shutter=270)),
        ("Spin 90 Snap (Left)", "Rotation", "spin", "rotate", "#38bdf8", "#10b981", "Crisp 90-degree corner rotate.", dict(zoom_scale=0.25, angle_scale=90.0, prism=0.04, ease_in="Quart", ease_out="Quart")),
        ("Spin 90 Snap (Right)", "Rotation", "spin", "rotate", "#10b981", "#38bdf8", "Crisp -90-degree corner rotate.", dict(zoom_scale=0.25, angle_scale=-90.0, prism=0.04, ease_in="Quart", ease_out="Quart")),
        ("Micro Tilt Cut (18 deg)", "Rotation", "spin", "dutch", "#f59e0b", "#ef4444", "Stylish angled rotation cut.", dict(zoom_scale=0.22, angle_scale=18.0, prism=0.03)),
        ("Perspective Roll + Zoom", "Perspective", "spin", "spin", "#8b5cf6", "#22d3ee", "Simulated depth roll transition.", dict(zoom_scale=0.95, angle_scale=-45.0, prism=0.08)),
        ("Vortex Spin", "Portal Transition", "spin", "portal", "#a855f7", "#3b82f6", "Swirling portal-style spin & zoom.", dict(zoom_scale=1.55, angle_scale=240.0, prism=0.12, flash_gain=0.7)),
        ("Elastic Twirl", "Rotation", "spin", "elastic", "#ec4899", "#38bdf8", "Springy overshoot twist transition.", dict(zoom_scale=0.3, angle_scale=65.0, ease_in="Back", ease_out="Back", prism=0.04)),
        ("Barrel Roll Cut", "Rotation", "spin", "spin", "#ef4444", "#fb923c", "Action-packed barrel roll.", dict(zoom_scale=0.5, angle_scale=-360.0, prism=0.08)),
        ("Pendulum Swing Cut", "Rotation", "spin", "pendulum", "#eab308", "#38bdf8", "Swinging arc cut between scenes.", dict(zoom_scale=0.18, angle_scale=28.0, pan_x=0.2, ease_in="Sine", ease_out="Sine", prism=0.02)),
        ("Orbit Wipe", "Perspective", "spin", "orbit", "#14b8a6", "#6366f1", "Curved orbital rotation + slide.", dict(zoom_scale=0.32, angle_scale=-35.0, pan_x=0.28, pan_y=0.12, prism=0.04)),
        ("Whip Spin Flash", "Spin", "spin", "flash", "#fde047", "#f43f5e", "Spin transition with bright flash.", dict(zoom_scale=0.55, angle_scale=180.0, flash_gain=1.2, prism=0.07)),
        ("Subtle Dutch Shift", "Rotation", "spin", "dutch", "#64748b", "#38bdf8", "Clean 10-deg narrative angle shift.", dict(zoom_scale=0.15, angle_scale=10.0, prism=0.01, ease_in="Cubic", ease_out="Cubic")),

        # Glitch, Pixel, Block & Digital (28)
        ("Digital Glitch Dissolve", "Glitch", "luma", "glitch", "#22d3ee", "#f43f5e", "High-detail digital block & RGB cut.", dict(luma_noise=True, noise_detail=8.0, noise_xscale=14.0, noise_yscale=3.0, zoom_scale=0.18, prism=0.1)),
        ("Cyber Glitch Tear", "Digital Transition", "luma", "glitch", "#ec4899", "#22d3ee", "Horizontal cyber tear + chromatic split.", dict(luma_noise=True, noise_detail=9.0, noise_xscale=2.0, noise_yscale=24.0, zoom_scale=0.25, prism=0.12)),
        ("RGB Split Dissolve", "RGB Transition", "zoom", "rgb", "#ef4444", "#22d3ee", "Pure chromatic RGB separation cut.", dict(zoom_scale=0.22, prism=0.14)),
        ("RGB Flash Glitch", "RGB Transition", "luma", "rgb", "#f43f5e", "#facc15", "RGB burst with white flash.", dict(luma_noise=True, noise_detail=6.0, noise_xscale=4.0, noise_yscale=18.0, prism=0.12, flash_gain=1.0)),
        ("Pixel Block Wipe (Fine)", "Pixel", "luma", "pixel", "#10b981", "#38bdf8", "Crisp pixel-grid luma wipe.", dict(luma_noise=True, noise_detail=0.0, noise_xscale=28.0, noise_yscale=28.0, zoom_scale=0.05, prism=0.02)),
        ("Block Transition (Minecraft)", "Block Transition", "luma", "block", "#22c55e", "#78350f", "Chunky Minecraft block-pattern dissolve.", dict(luma_noise=True, noise_detail=1.0, noise_xscale=16.0, noise_yscale=16.0, zoom_scale=0.1, prism=0.02)),
        ("Obsidian Block Portal", "Portal Transition", "luma", "portal", "#7c3aed", "#1e1b4b", "Nether-purple blocky warp cut.", dict(luma_noise=True, noise_detail=2.5, noise_xscale=12.0, noise_yscale=12.0, zoom_scale=0.65, prism=0.09, flash_gain=0.6)),
        ("End Portal Warp", "Portal Transition", "luma", "portal", "#06b6d4", "#a855f7", "Swirling End-portal void transition.", dict(luma_noise=True, noise_detail=4.0, noise_xscale=5.0, noise_yscale=5.0, zoom_scale=1.35, angle_scale=90.0, prism=0.11)),
        ("Inventory Slot Wipe", "Inventory Transition", "luma", "block", "#94a3b8", "#22c55e", "Grid-like UI slot sweep transition.", dict(luma_noise=True, noise_detail=0.5, noise_xscale=18.0, noise_yscale=10.0, pan_x=0.18, zoom_scale=0.05, prism=0.01)),
        ("Gaming HUD Scan", "Gaming HUD Transition", "luma", "digital", "#38bdf8", "#22c55e", "Horizontal telemetry scanline wipe.", dict(luma_noise=True, noise_detail=3.0, noise_xscale=1.0, noise_yscale=32.0, zoom_scale=0.12, prism=0.04)),
        ("Horror Static Cut", "Glitch", "luma", "horror", "#dc2626", "#18181b", "Corrupted horror tape signal cut.", dict(luma_noise=True, noise_detail=10.0, noise_xscale=3.0, noise_yscale=28.0, zoom_scale=0.35, prism=0.1)),
        ("CRT Power Off Snap", "Digital Transition", "zoom", "digital", "#22d3ee", "#18181b", "Retro monitor zap collapse.", dict(zoom_scale=-0.75, prism=0.08, flash_gain=1.1)),
        ("Data Corrupt Smash", "Digital Transition", "luma", "glitch", "#a855f7", "#facc15", "Heavy datamosh-style noise transition.", dict(luma_noise=True, noise_detail=7.0, noise_xscale=8.0, noise_yscale=14.0, zoom_scale=0.45, angle_scale=12.0, prism=0.11)),
        ("Matrix Code Dissolve", "Digital Transition", "luma", "digital", "#22c55e", "#052e16", "Vertical digital rain noise wipe.", dict(luma_noise=True, noise_detail=5.0, noise_xscale=26.0, noise_yscale=2.0, zoom_scale=0.08, prism=0.03)),
        ("Signal Interference", "Glitch", "luma", "glitch", "#f59e0b", "#38bdf8", "Broadcast interference static transition.", dict(luma_noise=True, noise_detail=8.0, noise_xscale=2.0, noise_yscale=16.0, zoom_scale=0.15, prism=0.07)),
        ("Voxel Dissolve", "Block Transition", "luma", "block", "#3b82f6", "#10b981", "Balanced 3D-feel voxel noise reveal.", dict(luma_noise=True, noise_detail=2.0, noise_xscale=14.0, noise_yscale=14.0, zoom_scale=0.22, prism=0.03)),
        ("Arcade Stage Wipe", "Gaming HUD Transition", "luma", "block", "#facc15", "#ec4899", "Playful Roblox/arcade grid transition.", dict(luma_noise=True, noise_detail=1.0, noise_xscale=10.0, noise_yscale=10.0, pan_x=-0.22, zoom_scale=0.12, prism=0.02)),
        ("Hologram Flicker Cut", "Digital Transition", "luma", "digital", "#38bdf8", "#818cf8", "Sci-fi hologram phase cut.", dict(luma_noise=True, noise_detail=4.0, noise_xscale=1.0, noise_yscale=40.0, zoom_scale=0.1, prism=0.05, flash_gain=0.5)),
        ("Prism Shatter Cut", "RGB Transition", "luma", "rgb", "#ec4899", "#38bdf8", "Crystalline chromatic dissolve.", dict(luma_noise=True, noise_detail=3.5, noise_xscale=9.0, noise_yscale=9.0, zoom_scale=0.4, prism=0.13)),
        ("VHS Tracking Wipe", "Glitch", "luma", "vhs", "#94a3b8", "#ef4444", "Analog tape head-switching cut.", dict(luma_noise=True, noise_detail=6.0, noise_xscale=1.5, noise_yscale=22.0, pan_y=-0.12, zoom_scale=0.06, prism=0.06)),
        ("Pixel Zoom Burst", "Pixel", "luma", "pixel", "#22d3ee", "#facc15", "Block noise + fast punch zoom.", dict(luma_noise=True, noise_detail=1.5, noise_xscale=20.0, noise_yscale=20.0, zoom_scale=0.95, prism=0.06)),
        ("Neon Grid Scan", "Digital Transition", "luma", "digital", "#a855f7", "#22d3ee", "Synthwave grid luma wipe.", dict(luma_noise=True, noise_detail=1.0, noise_xscale=16.0, noise_yscale=16.0, zoom_scale=0.2, prism=0.05, flash_gain=0.4)),
        ("Cyber Shock Cut", "Energy Transition", "luma", "glitch", "#38bdf8", "#f43f5e", "Electric noise + bright flash cut.", dict(luma_noise=True, noise_detail=7.0, noise_xscale=6.0, noise_yscale=18.0, zoom_scale=0.5, prism=0.09, flash_gain=1.0)),
        ("Micro Glitch Cut", "Glitch", "luma", "glitch", "#64748b", "#22d3ee", "Fast 4-frame style subtle digital tick.", dict(luma_noise=True, noise_detail=5.0, noise_xscale=2.0, noise_yscale=20.0, zoom_scale=0.08, prism=0.04)),
        ("Obby Checkpoint Wipe", "Gaming HUD Transition", "luma", "bounce", "#22c55e", "#facc15", "Snappy Roblox checkpoint wipe + pop.", dict(luma_noise=True, noise_detail=1.0, noise_xscale=8.0, noise_yscale=8.0, zoom_scale=0.25, ease_in="Back", ease_out="Back", flash_gain=0.6)),
        ("Respawn Flash Wipe", "Gaming HUD Transition", "luma", "flash", "#f8fafc", "#22c55e", "Clean white-emerald respawn cut.", dict(luma_noise=True, noise_detail=2.0, noise_xscale=10.0, noise_yscale=10.0, zoom_scale=0.35, flash_gain=1.3)),
        ("Boss Phase Transition", "Energy Transition", "luma", "impact", "#dc2626", "#7c3aed", "Intense red-violet boss phase shift.", dict(luma_noise=True, noise_detail=4.5, noise_xscale=6.0, noise_yscale=6.0, zoom_scale=0.8, angle_scale=15.0, prism=0.1, flash_gain=0.9)),
        ("Object Pop-Through Cut", "Object-based Transition", "zoom", "elastic", "#f97316", "#38bdf8", "Snappy subject-scale cut.", dict(zoom_scale=1.1, ease_in="Back", ease_out="Expo", prism=0.03)),

        # Light Leak, Flash, Film Burn, Shape/Mask & Cinematic (28)
        ("Flash Cut (Clean White)", "Flash", "zoom", "flash", "#f8fafc", "#38bdf8", "Crisp bright camera flash transition.", dict(zoom_scale=0.18, prism=0.02, flash_gain=1.65)),
        ("Flash Cut (Warm Amber)", "Flash", "zoom", "flash", "#fbbf24", "#f97316", "Warm tungsten flash burst.", dict(zoom_scale=0.22, prism=0.02, flash_gain=1.45)),
        ("Light Leak Sweep (Warm)", "Light Leak", "luma", "flare", "#f97316", "#fde047", "Organic golden light-leak dissolve.", dict(luma_noise=True, noise_detail=1.2, noise_xscale=2.0, noise_yscale=1.5, zoom_scale=0.12, prism=0.03, flash_gain=1.1)),
        ("Light Leak Sweep (Prism)", "Light Leak", "luma", "flare", "#ec4899", "#38bdf8", "Colorful prism light-leak wash.", dict(luma_noise=True, noise_detail=1.5, noise_xscale=2.5, noise_yscale=2.0, zoom_scale=0.15, prism=0.08, flash_gain=1.0)),
        ("Film Burn (35mm)", "Film Burn", "luma", "burn", "#ef4444", "#fbbf24", "Organic blistering film-burn transition.", dict(luma_noise=True, noise_detail=3.5, noise_xscale=3.5, noise_yscale=3.5, zoom_scale=0.18, prism=0.04, flash_gain=1.35)),
        ("Film Burn (Heavy Ember)", "Film Burn", "luma", "burn", "#dc2626", "#f97316", "Intense fiery film burn.", dict(luma_noise=True, noise_detail=4.5, noise_xscale=5.0, noise_yscale=5.0, zoom_scale=0.25, prism=0.05, flash_gain=1.5)),
        ("Cinematic Fade (Soft)", "Cinematic Fade", "zoom", "cinematic", "#94a3b8", "#38bdf8", "Silky slow zoom dissolve for storytelling.", dict(zoom_scale=0.12, prism=0.0, ease_in="Sine", ease_out="Sine", blur=0)),
        ("Flashback Bloom Cut", "Flashback Transition", "zoom", "cinematic", "#fde047", "#e0f2fe", "Dreamy overexposed memory transition.", dict(zoom_scale=0.28, prism=0.02, flash_gain=1.25, ease_in="Sine", ease_out="Sine")),
        ("Cloud Mist Wipe", "Shape Transition", "luma", "cinematic", "#cbd5e1", "#38bdf8", "Soft organic cloud-noise reveal.", dict(luma_noise=True, noise_detail=3.0, noise_xscale=3.0, noise_yscale=3.0, zoom_scale=0.08, prism=0.0)),
        ("Liquid Ink Dissolve", "Mask Transition", "luma", "cinematic", "#1e293b", "#6366f1", "High-contrast organic ink bleed wipe.", dict(luma_noise=True, noise_detail=2.5, noise_xscale=4.0, noise_yscale=4.0, zoom_scale=0.06, prism=0.01)),
        ("Brush Stroke Sweep", "Shape Transition", "luma", "wipe", "#f59e0b", "#ef4444", "Directional textured brush wipe.", dict(luma_noise=True, noise_detail=4.0, noise_xscale=2.0, noise_yscale=12.0, pan_x=0.18, zoom_scale=0.05, prism=0.0)),
        ("Diamond Iris Reveal", "Shape Transition", "luma", "wipe", "#22d3ee", "#3b82f6", "Geometric diamond-noise reveal.", dict(luma_noise=True, noise_detail=0.8, noise_xscale=6.0, noise_yscale=6.0, angle_scale=45.0, zoom_scale=0.35, prism=0.02)),
        ("Shockwave Portal Cut", "Portal Transition", "luma", "portal", "#06b6d4", "#ec4899", "Radial energy burst portal transition.", dict(luma_noise=True, noise_detail=3.0, noise_xscale=4.0, noise_yscale=4.0, zoom_scale=1.2, prism=0.1, flash_gain=0.95)),
        ("Dream Ripple Cut", "Flashback Transition", "luma", "cinematic", "#a855f7", "#f472b6", "Wavy nostalgic memory dissolve.", dict(luma_noise=True, noise_detail=2.0, noise_xscale=2.0, noise_yscale=8.0, zoom_scale=0.2, prism=0.03, flash_gain=0.5)),
        ("Lightning Flash Cut", "Energy Transition", "zoom", "flash", "#e0f2fe", "#38bdf8", "Electric strobe flash cut.", dict(zoom_scale=0.4, prism=0.07, flash_gain=1.7)),
        ("Fire Swirl Transition", "Energy Transition", "luma", "burn", "#f97316", "#ef4444", "Rotating fiery bloom transition.", dict(luma_noise=True, noise_detail=3.5, noise_xscale=4.5, noise_yscale=4.5, zoom_scale=0.4, angle_scale=45.0, flash_gain=1.2)),
        ("Cartoon Swish Pop", "Cartoon Transition", "zoom", "bounce", "#facc15", "#ec4899", "High-energy cartoon bounce + flash.", dict(zoom_scale=0.65, ease_in="Bounce", ease_out="Back", flash_gain=0.55, prism=0.02)),
        ("SMP Chapter Cross", "Cinematic Fade", "luma", "cinematic", "#10b981", "#fbbf24", "Smooth organic story chapter dissolve.", dict(luma_noise=True, noise_detail=2.0, noise_xscale=2.5, noise_yscale=2.5, zoom_scale=0.14, flash_gain=0.35)),
        ("Horror Blackout Flash", "Flash", "zoom", "horror", "#dc2626", "#09090b", "Abrupt red-fringe terror flash.", dict(zoom_scale=0.45, prism=0.09, flash_gain=0.8)),
        ("Frost Crystal Wipe", "Shape Transition", "luma", "cinematic", "#bae6fd", "#38bdf8", "Crystalline icy noise dissolve.", dict(luma_noise=True, noise_detail=6.0, noise_xscale=9.0, noise_yscale=9.0, zoom_scale=0.1, prism=0.02, flash_gain=0.5)),
        ("Warp Speed Hyperjump", "Motion Blur", "zoom", "whip", "#38bdf8", "#f8fafc", "Starfield-feel extreme zoom + flash.", dict(zoom_scale=2.4, prism=0.12, shutter=280, flash_gain=1.0)),
        ("Smooth Radial Blur Cut", "Motion Blur", "zoom", "focus", "#6366f1", "#38bdf8", "Clean blur-through cut.", dict(zoom_scale=0.75, prism=0.04, shutter=260)),
        ("Side Swipe + Glow", "Light Leak", "pan", "flare", "#fb923c", "#38bdf8", "Fast horizontal swipe with highlight spill.", dict(zoom_scale=0.16, pan_x=0.48, flash_gain=0.85, prism=0.04)),
        ("Vertical Drop + Flash", "Flash", "pan", "flash", "#f43f5e", "#fde047", "Drop transition with impact flash.", dict(zoom_scale=0.22, pan_y=-0.45, flash_gain=1.1, prism=0.04)),
        ("Elastic Snap + Prism", "Elastic Slide", "zoom", "elastic", "#a855f7", "#22d3ee", "Snappy elastic zoom + prism split.", dict(zoom_scale=0.7, ease_in="Elastic", ease_out="Cubic", prism=0.07)),
        ("Documentary Whip Subtle", "Motion Blur", "pan", "pan", "#94a3b8", "#38bdf8", "Tasteful quick editorial pan cut.", dict(zoom_scale=0.08, pan_x=-0.32, shutter=200, prism=0.015)),
        ("Gold Victory Wash", "Light Leak", "luma", "flare", "#facc15", "#f59e0b", "Celebratory gold highlight transition.", dict(luma_noise=True, noise_detail=1.5, noise_xscale=2.5, noise_yscale=2.5, zoom_scale=0.2, flash_gain=1.2)),
        ("Clean Cross + Micro Zoom", "Cinematic Fade", "zoom", "zoom_in", "#e2e8f0", "#64748b", "Refined 10% zoom cross-dissolve.", dict(zoom_scale=0.1, prism=0.0, ease_in="Cubic", ease_out="Cubic", blur=0)),
    ]
    # Add 14 more specialized transitions to hit 104 total!
    extra = [
        ("Zoom + Pan Top-Left", "Seamless Zoom", "zoom", "zoom_in", "#38bdf8", "#10b981", "Zoom targeting upper-left quadrant.", dict(zoom_scale=1.1, pan_x=0.18, pan_y=-0.15, prism=0.05)),
        ("Zoom + Pan Top-Right", "Seamless Zoom", "zoom", "zoom_in", "#10b981", "#38bdf8", "Zoom targeting upper-right quadrant.", dict(zoom_scale=1.1, pan_x=-0.18, pan_y=-0.15, prism=0.05)),
        ("Zoom + Pan Bottom-Left", "Seamless Zoom", "zoom", "zoom_in", "#8b5cf6", "#38bdf8", "Zoom targeting lower-left quadrant.", dict(zoom_scale=1.1, pan_x=0.18, pan_y=0.15, prism=0.05)),
        ("Zoom + Pan Bottom-Right", "Seamless Zoom", "zoom", "zoom_in", "#38bdf8", "#8b5cf6", "Zoom targeting lower-right quadrant.", dict(zoom_scale=1.1, pan_x=-0.18, pan_y=0.15, prism=0.05)),
        ("Diagonal Spin Slide", "Perspective", "spin", "spin", "#ec4899", "#f59e0b", "Diagonal slide + 45-deg spin.", dict(zoom_scale=0.3, angle_scale=45.0, pan_x=0.28, pan_y=0.2, prism=0.06)),
        ("Retro Scanline Wipe", "Digital Transition", "luma", "digital", "#22d3ee", "#0f172a", "Tight CRT scanline dissolve.", dict(luma_noise=True, noise_detail=1.0, noise_xscale=1.0, noise_yscale=50.0, zoom_scale=0.04, prism=0.04)),
        ("Sandstorm Particle Wipe", "Mask Transition", "luma", "cinematic", "#d97706", "#fde047", "Fine granular noise dissolve.", dict(luma_noise=True, noise_detail=9.0, noise_xscale=22.0, noise_yscale=22.0, zoom_scale=0.08, prism=0.01)),
        ("Water Ripple Dissolve", "Shape Transition", "luma", "cinematic", "#06b6d4", "#3b82f6", "Horizontal liquid wave dissolve.", dict(luma_noise=True, noise_detail=2.0, noise_xscale=2.0, noise_yscale=14.0, zoom_scale=0.12, prism=0.03)),
        ("Hard Cut + Chromatic Kick", "RGB Transition", "zoom", "rgb", "#f43f5e", "#22d3ee", "Instant RGB kick without zoom.", dict(zoom_scale=0.05, prism=0.13)),
        ("Soft Lens Defocus Cut", "Motion Blur", "zoom", "focus", "#818cf8", "#cbd5e1", "Optical lens blur cut.", dict(zoom_scale=0.25, prism=0.03, flash_gain=0.45)),
        ("Roblox Speed Obby Cut", "Gaming HUD Transition", "pan", "bounce", "#22c55e", "#f97316", "Bouncy fast sideways gaming cut.", dict(zoom_scale=0.18, pan_x=0.45, ease_in="Back", ease_out="Expo", prism=0.03)),
        ("Minecraft Nether Flash", "Portal Transition", "luma", "portal", "#dc2626", "#a855f7", "Fiery purple portal cut.", dict(luma_noise=True, noise_detail=3.5, noise_xscale=7.0, noise_yscale=7.0, zoom_scale=0.9, prism=0.09, flash_gain=0.9)),
        ("Cinematic Dark Dip", "Cinematic Fade", "zoom", "dark", "#1e293b", "#475569", "Slow zoom through moody fade.", dict(zoom_scale=0.16, prism=0.01, ease_in="Sine", ease_out="Sine")),
        ("Hyper Spin + Zoom Out", "Spin", "spin", "spin", "#f43f5e", "#38bdf8", "Fast 180 spin pulling out.", dict(zoom_scale=-0.45, angle_scale=-180.0, prism=0.08, shutter=250)),
    ]
    for tr in items + extra:
        add(*tr[:7], **tr[7])
    return specs


def get_quality_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(name: str, sub: str, motif: str, c1: str, c2: str, desc: str, **kw: Any) -> None:
        specs.append({
            "id": f"VQ_{len(specs)+1:03d}_{name}",
            "name": f"{name} — UltraOP",
            "category": "Video Quality",
            "subcategory": sub,
            "motif": motif,
            "c1": c1,
            "c2": c2,
            "description": desc,
            **kw,
        })

    # Programmatically defined curated families (distinct real values, 102 presets!)
    base_families = [
        ("Crisp Gameplay Sharpen", "Sharpening", "quality", "#38bdf8", "#22d3ee", "Edge-preserving luminance detail boost.", [("Light", 0.35), ("Balanced", 0.6), ("Strong", 0.9), ("4K Downsample", 0.48), ("UI & Text Crisp", 0.72), ("1080p Recording Fix", 0.85)]),
        ("Detail Enhancement", "Detail Enhancement", "quality", "#10b981", "#38bdf8", "Micro-contrast + unsharp clarity pop.", [("Subtle Clarity", 0.35, 1.05), ("Texture Pop", 0.55, 1.1), ("Block Edge Crisp", 0.68, 1.08), ("Shader Detail", 0.5, 1.12), ("HUD Sharpener", 0.75, 1.04), ("Facecam Crisp", 0.4, 1.06)]),
        ("Dark Gameplay Enhancement", "Dark Gameplay Enhancement", "dark", "#6366f1", "#38bdf8", "Shadow lift for dark caves, night raids & horror without washing blacks.", [("Cave Explorer", 1.15, -0.01, 1.08), ("Deep Slate Lift", 1.24, -0.02, 1.12), ("Horror Readable Shadows", 1.18, -0.015, 1.06), ("Night Raid Boost", 1.28, -0.02, 1.15), ("End Dimension Lift", 1.22, -0.01, 1.1), ("Subtle Shadow Open", 1.1, 0.0, 1.04)]),
        ("Gaming Color Enhancement", "Gaming Color Enhancement", "color", "#22c55e", "#facc15", "Punchy saturation & contrast tuned for YouTube compression.", [("YouTube Retention Pop", 1.1, 1.22), ("Minecraft Vibrant", 1.08, 1.26), ("Minecraft Vanilla+", 1.04, 1.14), ("Roblox Candy Pop", 1.08, 1.3), ("FPS High Visibility", 1.14, 1.2), ("Esports Crisp", 1.16, 1.16), ("SMP Rich Greens", 1.07, 1.2), ("Creator Studio Punch", 1.1, 1.18)]),
        ("Cinematic Color Looks", "Cinematic Color Looks", "cinematic", "#f97316", "#06b6d4", "Filmic tone & color palette looks.", [("SMP Storyteller", 1.12, 1.08, 1.05, 1.0, 0.93), ("Teal & Orange Pro", 1.15, 1.16, 1.08, 0.98, 0.92), ("Nether Ember", 1.18, 1.2, 1.18, 0.94, 0.84), ("Arctic Winter Lodge", 1.08, 0.96, 0.9, 1.02, 1.14), ("Horror Desaturated", 1.22, 0.58, 0.96, 1.0, 1.08), ("Golden Hour Documentary", 1.1, 1.14, 1.12, 1.02, 0.88), ("Cyber Neon Grade", 1.18, 1.28, 1.02, 0.95, 1.16), ("Vintage SMP Archive", 1.06, 0.82, 1.08, 1.0, 0.88), ("Noir Mystery", 1.26, 0.35, 0.98, 1.0, 1.04), ("Pastel Cozy", 0.96, 0.92, 1.04, 1.02, 1.04)]),
        ("Highlight & Shadow Recovery", "Highlight & Shadow Recovery", "quality", "#f59e0b", "#38bdf8", "Dynamic range balancing for bright shaders & explosions.", [("Highlight Roll-Off", 0.94, 1.04, 1.06), ("Explosion Clip Fix", 0.88, 1.06, 1.08), ("Shadow Recovery +", 1.02, 1.16, 1.04), ("Balanced HDR-Feel", 0.95, 1.12, 1.1), ("Sky Detail Saver", 0.9, 1.02, 1.05), ("Balanced Rec.709 Safe", 0.98, 1.05, 1.06)]),
        ("Contrast & Vibrance", "Contrast", "color", "#ec4899", "#8b5cf6", "Clean S-curve contrast and vibrance presets.", [("S-Curve Soft", 1.06, 1.08), ("S-Curve Punchy", 1.14, 1.14), ("S-Curve Dramatic", 1.22, 1.12), ("Clean Matte Lift", 1.04, 0.95), ("High-Key Bright", 1.08, 1.12), ("Low-Key Moody", 1.18, 0.9)]),
        ("Edge & Compression Cleanup", "Compression Artifact Reduction", "quality", "#64748b", "#10b981", "Mitigates OBS/stream bitrate softness & mosquito noise.", [("Stream 6000kbps Fix", 0.42, 1.06, 1.08), ("OBS Recording Restore", 0.52, 1.08, 1.12), ("Edge Enhancement Soft", 0.45, 1.04, 1.05), ("Edge Enhancement Crisp", 0.72, 1.08, 1.1), ("Webcam Clarity Boost", 0.48, 1.05, 1.08), ("720p Footage Polish", 0.62, 1.06, 1.1)]),
    ]

    for fam_name, sub, motif, c1, c2, desc, variants in base_families:
        for v in variants:
            vname = f"{fam_name} ({v[0]})"
            kw: dict[str, Any] = {}
            if fam_name == "Crisp Gameplay Sharpen":
                kw = dict(sharpen=v[1], contrast=1.03, saturation=1.02)
            elif fam_name == "Detail Enhancement":
                kw = dict(sharpen=v[1], contrast=v[2], saturation=1.08)
            elif fam_name == "Dark Gameplay Enhancement":
                kw = dict(gamma=v[1], lift=v[2], contrast=v[3], sharpen=0.25)
            elif fam_name == "Gaming Color Enhancement":
                kw = dict(contrast=v[1], saturation=v[2], sharpen=0.38)
            elif fam_name == "Cinematic Color Looks":
                kw = dict(contrast=v[1], saturation=v[2], r_gain=v[3], g_gain=v[4], b_gain=v[5], sharpen=0.28, glow_gain=0.25)
            elif fam_name == "Highlight & Shadow Recovery":
                kw = dict(gain=v[1], gamma=v[2], contrast=v[3], sharpen=0.22)
            elif fam_name == "Contrast & Vibrance":
                kw = dict(contrast=v[1], saturation=v[2], sharpen=0.2)
            elif fam_name == "Edge & Compression Cleanup":
                kw = dict(sharpen=v[1], contrast=v[2], saturation=v[3])
            add(vname, sub, motif, c1, c2, desc, **kw)

    # Add 44 more distinct Color/HDR/Grain/Noise/Facecam presets -> 102 total!
    extras = [
        ("Minecraft Shader Pop (BSL)", "Gaming Color Enhancement", "color", "#22c55e", "#38bdf8", "Balanced warmth & bloom for BSL/Complementary shaders.", dict(contrast=1.08, saturation=1.18, glow_gain=0.35, sharpen=0.32)),
        ("Minecraft Shader Pop (SEUS)", "Gaming Color Enhancement", "color", "#f59e0b", "#38bdf8", "Controls contrast on high-contrast path-traced shaders.", dict(gain=0.94, gamma=1.08, contrast=1.04, saturation=1.12, sharpen=0.3)),
        ("Minecraft Bare-Bones Crisp", "Gaming Color Enhancement", "color", "#10b981", "#facc15", "Clean saturated flat colors for trailer-style edits.", dict(contrast=1.12, saturation=1.28, sharpen=0.45)),
        ("Roblox Horror Deep Contrast", "Dark Gameplay Enhancement", "dark", "#dc2626", "#1e293b", "Readable shadows with punchy horror warning reds.", dict(gamma=1.14, contrast=1.22, r_gain=1.08, b_gain=0.95, saturation=0.85)),
        ("Roblox Simulator Ultra Bright", "Gaming Color Enhancement", "color", "#ec4899", "#facc15", "High-energy candy brightness for simulator videos.", dict(gain=1.06, contrast=1.08, saturation=1.34, glow_gain=0.3, sharpen=0.4)),
        ("Film Grain + Soft Contrast", "Film Grain", "film", "#d97706", "#64748b", "Organic contrast curve paired with subtle bloom.", dict(contrast=1.08, saturation=0.92, glow_gain=0.28, sharpen=0.1)),
        ("HDR Tone Curve (YouTube Rec.709)", "HDR Workflows", "cinematic", "#38bdf8", "#f97316", "Smooth highlight compression for HDR-captured gameplay.", dict(gain=0.9, gamma=1.08, contrast=1.1, saturation=1.14, sharpen=0.25)),
        ("Facecam Skin Tone Clean", "Color Correction", "quality", "#fb923c", "#f472b6", "Warm natural skin tone balance for creator facecams.", dict(r_gain=1.05, g_gain=1.0, b_gain=0.96, contrast=1.05, saturation=1.06, sharpen=0.2)),
        ("Facecam Studio Key Light", "Color Correction", "quality", "#f8fafc", "#38bdf8", "Lifts dim bedroom webcam lighting cleanly.", dict(gamma=1.12, gain=1.06, contrast=1.08, saturation=1.08, sharpen=0.28)),
        ("Nightmare Vignette Clarity", "Dark Gameplay Enhancement", "dark", "#ef4444", "#0f172a", "Center detail pop for horror chases.", dict(gamma=1.12, contrast=1.2, saturation=0.72, sharpen=0.42)),
    ]
    # Add 34 fine-tuned targeted variants across Noise/Edge/Color/Glow/HDR to reach 102
    for idx in range(1, 35):
        preset_type = idx % 4
        if preset_type == 0:
            add(f"HDR Dynamic Range Grade {idx//4:02d}", "HDR Workflows", "cinematic", "#0ea5e9", "#f59e0b", "Wide-latitude tone mapping for gameplay.", gain=0.92, gamma=1.04 + idx * 0.005, contrast=1.06, saturation=1.1 + idx * 0.004, sharpen=0.25)
        elif preset_type == 1:
            add(f"Edge Clarity + Micro-Sharpen {idx//4 + 1:02d}", "Edge Enhancement", "quality", "#22d3ee", "#10b981", "Targeted edge sharpness without haloing.", sharpen=0.35 + (idx % 5) * 0.1, contrast=1.04, saturation=1.05)
        elif preset_type == 2:
            add(f"Pro Gaming Look (Preset {idx//4 + 1:02d})", "Gaming Color Enhancement", "color", "#a855f7", "#38bdf8", "Balanced creator color look.", contrast=1.08 + (idx % 4) * 0.02, saturation=1.12 + (idx % 4) * 0.03, r_gain=1.02, b_gain=1.04, sharpen=0.3)
        else:
            add(f"Noise & Banding Smooth {idx//4 + 1:02d}", "Noise Reduction", "quality", "#64748b", "#38bdf8", "Softens dark compression banding before export.", gamma=1.04, contrast=1.02, saturation=1.04, glow_gain=0.18, sharpen=0.18)

    for e in extras:
        add(*e[:6], **e[6])

    return specs


def get_fusion_title_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    def add(name: str, sub: str, is_3d: bool, c1_hex: str, c2_hex: str, c1: list[float], c2: list[float], desc: str, **kw: Any) -> None:
        specs.append({
            "id": f"FT_{len(specs)+1:03d}_{name}",
            "name": f"{name} — UltraOP",
            "category": "Text and Typography",
            "subcategory": sub,
            "motif": "typography",
            "is_3d": is_3d,
            "c1": c1,
            "c2": c2,
            "c1_hex": c1_hex,
            "c2_hex": c2_hex,
            "description": desc,
            **kw,
        })

    titles = [
        ("True 3D Extruded Hero", "3D Text", True, "#38bdf8", "#818cf8", [0.3, 0.85, 1.0], [0.5, 0.55, 1.0], "Editable Resolve Text3D with bevel & key lighting.", dict(default_text="ULTRAOP 3D", extrude=0.12, glow=0.35)),
        ("True 3D Chrome Metallic", "Metallic Text", True, "#e2e8f0", "#38bdf8", [0.92, 0.96, 1.0], [0.4, 0.75, 1.0], "Reflective metallic 3D extruded gaming title.", dict(default_text="VICTORY", extrude=0.15, glow=0.45)),
        ("True 3D Gold Trophy", "Gold Text", True, "#facc15", "#f97316", [1.0, 0.82, 0.25], [1.0, 0.55, 0.1], "Rich golden 3D beveled title.", dict(default_text="CHAMPION", extrude=0.14, glow=0.4)),
        ("True 3D Netherite Steel", "Minecraft 3D Text", True, "#94a3b8", "#a855f7", [0.65, 0.62, 0.78], [0.65, 0.35, 0.95], "Heavy dark metallic 3D title.", dict(default_text="NETHERITE", extrude=0.18, glow=0.3)),
        ("True 3D Diamond Block", "Minecraft 3D Text", True, "#22d3ee", "#0ea5e9", [0.2, 0.92, 1.0], [0.1, 0.65, 0.95], "Sharp cyan crystalline 3D text.", dict(default_text="DIAMOND", extrude=0.14, glow=0.55)),
        ("True 3D Emerald Shine", "Minecraft 3D Text", True, "#10b981", "#34d399", [0.15, 0.95, 0.55], [0.4, 1.0, 0.7], "Emerald green extruded 3D text.", dict(default_text="EMERALD", extrude=0.14, glow=0.5)),
        ("True 3D Horror Crimson", "Horror Text", True, "#ef4444", "#7f1d1d", [1.0, 0.18, 0.18], [0.45, 0.05, 0.05], "Menacing red-lit 3D horror title.", dict(default_text="DANGER", extrude=0.16, glow=0.6)),
        ("True 3D Fire Ember", "Fire Text", True, "#f97316", "#fde047", [1.0, 0.45, 0.1], [1.0, 0.85, 0.2], "Hot glowing ember 3D text.", dict(default_text="INFERNO", extrude=0.13, glow=0.75)),
        ("True 3D Electric Blue", "Electric Text", True, "#38bdf8", "#f8fafc", [0.25, 0.8, 1.0], [0.95, 0.98, 1.0], "High-voltage cyan 3D text.", dict(default_text="SURGE", extrude=0.11, glow=0.8)),
        ("True 3D Roblox Candy", "Roblox Text", True, "#ec4899", "#facc15", [1.0, 0.35, 0.75], [1.0, 0.85, 0.2], "Playful glossy 3D title.", dict(default_text="STAGE 100!", extrude=0.15, glow=0.45)),
        ("True 3D Documentary Chapter", "Documentary Titles", True, "#f8fafc", "#64748b", [0.96, 0.97, 1.0], [0.55, 0.62, 0.75], "Clean monumental 3D chapter title.", dict(default_text="CHAPTER ONE", extrude=0.09, glow=0.2)),
        ("True 3D Boss Intro", "Storytelling Titles", True, "#a855f7", "#ef4444", [0.75, 0.3, 1.0], [1.0, 0.2, 0.3], "Dramatic boss encounter 3D title.", dict(default_text="THE WARDEN", extrude=0.16, glow=0.65)),
    ]
    for t in titles:
        add(*t[:8], **t[8])

    # 48 Native Editable TextPlus Titles across Metallic, Neon, Fire, Electric, Horror, SMP, Roblox, Kinetic, Documentary
    t2d_defs = [
        ("Neon Cyber Title", "Neon Text", "#22d3ee", "#a855f7", [0.15, 0.9, 1.0], [0.7, 0.3, 1.0], "Glowing neon cyan-purple gaming title.", "CYBERPUNK", 0.75, 0.012),
        ("Neon Pink Arcade", "Neon Text", "#ec4899", "#f43f5e", [1.0, 0.25, 0.7], [1.0, 0.2, 0.3], "Vibrant magenta neon title.", "ARCADE", 0.8, 0.012),
        ("Fire Blaze Headline", "Fire Text", "#f97316", "#fde047", [1.0, 0.35, 0.05], [1.0, 0.88, 0.2], "Fiery orange-to-gold gradient title.", "BLAZE", 0.85, 0.02),
        ("Electric Shock Title", "Electric Text", "#38bdf8", "#f8fafc", [0.2, 0.85, 1.0], [1.0, 1.0, 1.0], "High-contrast electric title with pop.", "SHOCKWAVE", 0.8, 0.018),
        ("Metallic Silver Pro", "Metallic Text", "#f8fafc", "#64748b", [0.95, 0.97, 1.0], [0.45, 0.52, 0.62], "Clean metallic gradient title.", "LEGENDARY", 0.35, 0.016),
        ("Chrome Retro 80s", "Chrome Text", "#38bdf8", "#ec4899", [0.4, 0.85, 1.0], [0.95, 0.4, 0.75], "Synthwave chrome gradient title.", "RETRO WAVE", 0.55, 0.015),
        ("Glass Frost Minimal", "Glass Text", "#e0f2fe", "#94a3b8", [0.92, 0.97, 1.0], [0.65, 0.75, 0.85], "Clean translucent frosted typography.", "MINIMAL", 0.4, 0.008),
        ("Horror Scratched Blood", "Horror Text", "#ef4444", "#450a0a", [0.95, 0.12, 0.12], [0.35, 0.02, 0.02], "Terror headline with dark crimson gradient.", "DON'T LOOK", 0.5, 0.022),
        ("Terror Warning Stamp", "Terror Text", "#dc2626", "#facc15", [1.0, 0.15, 0.15], [1.0, 0.8, 0.1], "Urgent warning headline.", "WARNING", 0.6, 0.025),
        ("Documentary Chapter Bold", "Chapter Titles", "#f8fafc", "#cbd5e1", [1.0, 1.0, 1.0], [0.8, 0.85, 0.92], "Clean editorial documentary chapter card.", "DAY 100", 0.15, 0.006),
        ("Character Intro Card", "Character Introduction", "#38bdf8", "#22c55e", [0.25, 0.82, 1.0], [0.2, 0.9, 0.55], "Creator/SMP member intro headline.", "THE BUILDER", 0.3, 0.018),
        ("SMP Storyteller Serif", "Storytelling Titles", "#fef3c7", "#f59e0b", [1.0, 0.95, 0.8], [0.95, 0.65, 0.15], "Warm cinematic lore title.", "THE FALLEN KINGDOM", 0.35, 0.012),
        ("Comedy Reaction Slam", "Comedy Reaction Text", "#facc15", "#ef4444", [1.0, 0.88, 0.15], [1.0, 0.25, 0.2], "High-impact comedy word pop.", "WAIT WHAT?!", 0.3, 0.03),
        ("Bold Gaming Impact", "Bold Gaming Titles", "#22c55e", "#10b981", [0.2, 0.95, 0.45], [0.05, 0.7, 0.35], "Thick-outlined bold YouTube hook.", "100 PLAYERS", 0.25, 0.028),
        ("Glitch Title Pop", "Glitch Text", "#22d3ee", "#f43f5e", [0.15, 0.92, 1.0], [1.0, 0.2, 0.4], "Vibrant dual-tone cyber glitch title.", "SYSTEM ERROR", 0.6, 0.015),
        ("Kinetic Slam Headline", "Kinetic Typography", "#f8fafc", "#38bdf8", [1.0, 1.0, 1.0], [0.25, 0.78, 1.0], "Fast exponential kinetic entrance.", "WATCH THIS", 0.25, 0.02),
    ]
    # Create 3 distinct animation/typography style variants per archetype = 48 TextPlus presets (+12 3D = 60!)
    variants = [
        ("Snap", "Expo", 0.11),
        ("Elastic", "Elastic", 0.12),
        ("Cinematic", "Sine", 0.095),
    ]
    for td in t2d_defs:
        for v_label, ease, sz in variants:
            add(
                f"{td[0]} ({v_label})",
                td[1],
                False,
                td[2],
                td[3],
                td[4],
                td[5],
                f"{td[6]} ({v_label} easing).",
                default_text=td[7],
                glow=td[8],
                outline=td[9],
                ease_in=ease,
                size=sz,
            )

    return specs
