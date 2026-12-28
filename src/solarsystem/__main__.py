"""Where Run starts: builds the scene and shows it in a window."""

import platform

from views import Window

if platform.system() == "watchOS":
    # No `scenes` there: today's planets on the widget's flat map.
    from solarsystem.watch import content

    Window(content).show()
else:
    from solarsystem.ar import ARPlacement
    from solarsystem.scene import build_scene, make_overview_camera
    from solarsystem.toolbar import ar_supported, with_ar_controls

    scene, solar_system = build_scene()

    if platform.system() == "visionOS":
        # A volume the solar system stands in, and a button into the room.
        from solarsystem.immersive import ImmersiveMode

        ImmersiveMode(scene, solar_system).show()
    else:
        overview_camera = make_overview_camera()
        scene.add(overview_camera)
        content = scene
        if ar_supported():
            content = with_ar_controls(ARPlacement(scene, solar_system, overview_camera))
        Window(content).show()
