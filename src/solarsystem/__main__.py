"""Where Run starts: builds the scene and shows it in a window."""

import platform

from views import Volume, Window

if platform.system() == "watchOS":
    # No `scenes` there: today's planets on the widget's flat map.
    from solarsystem.watch import content

    Window(content).show()
else:
    from solarsystem.ar import ARPlacement
    from solarsystem.scene import build_scene
    from solarsystem.toolbar import ar_supported, with_ar_controls

    scene, solar_system = build_scene()

    # A `Scene` is a view as well as a 3D world, so it goes straight into a window.
    content = scene
    if ar_supported():
        content = with_ar_controls(scene, ARPlacement(scene, solar_system))

    # On Vision Pro, `Volume()` makes it a 3D window the solar system stands in.
    # Everywhere else it's a plain window, whose view frames the scene by itself.
    Window(content, presentation=Volume()).show()
