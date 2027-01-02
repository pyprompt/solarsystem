"""Where Run starts: builds the scene and shows it in a window."""

import platform

from views import Window

if platform.system() == "watchOS":
    # No `scenes` there: today's planets on the widget's flat map.
    from solarsystem.watch import content

    Window(content).show()
else:
    from solarsystem.ar import ARPlacement
    from solarsystem.close_up import CloseUp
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
        close_up = CloseUp(scene, solar_system, overview_camera)
        content = close_up.view()
        if platform.system() == "tvOS":
            from solarsystem.remote import Remote

            content = Remote(close_up).view()
        elif ar_supported():
            placement = ARPlacement(scene, solar_system, overview_camera)
            content = with_ar_controls(placement, content, before_ar=close_up.reset)
        Window(content).show()
