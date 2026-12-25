"""Where Run starts: builds the scene and shows it in a window."""

import platform

from views import Window

if platform.system() == "watchOS":
    # No `scenes` there: today's planets on the widget's flat map.
    from solarsystem.watch import content

    Window(content).show()
else:
    from solarsystem.ar import ARPlacement
    from solarsystem.scene import build_scene
    from solarsystem.toolbar import ar_supported, with_ar_controls

    scene, solar_system = build_scene()

    if platform.system() == "visionOS":
        # A volume the solar system stands in, and a button into the room.
        from solarsystem.immersive import ImmersiveMode

        ImmersiveMode(scene, solar_system).show()
    else:
        # A `Scene` is a view as well as a 3D world, so it goes straight into a
        # window, whose view frames the scene by itself.
        content = scene
        if ar_supported():
            content = with_ar_controls(scene, ARPlacement(scene, solar_system))
        Window(content).show()
