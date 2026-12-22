"""Augmented reality: the solar system in your room, on iPhone and iPad.

Turning on `scene.ar` is most of it. The scene then draws over the camera's
picture, in the room's coordinates: 1 unit is 1 metre, and the scene stays
put as you walk around it. It also hides backdrops, so the starfield makes
way for the room. Two things are left for this module:

1. Size. The model is 17 m across, far too large for a room. In AR it's
   shrunk to 5%, about 83 cm across.
2. Place. An empty entity rides on the phone, with a marker 1 m in front of
   it. Reset position moves the solar system to where that marker is now.

AR only works because the scene has no camera of its own: see `scene.py`.
"""

from math import radians

from scenes import Entity, Quaternion, Scene, Vector3
from scenes.components import AnchorComponent

from solarsystem.scene import overview_rotation

# 5% of the model's size: Neptune's orbit, 16.6 m across, becomes 83 cm, and
# the Sun a 7 cm ball.
AR_SCALE = 0.05
# Where the Sun goes: 1 m in front of the phone and 25 cm lower, so the whole
# system is in view and seen from a little above.
AHEAD = Vector3(0, -0.25, -1.0)
# Tipped 20° towards the viewer, so the orbits read as circles.
AR_TILT = radians(20)


class ARPlacement:
    """Moves the solar system in and out of AR, and to the phone on Reset."""

    def __init__(self, scene: Scene, content: Entity) -> None:
        self.scene = scene
        self.content = content
        # Follows the phone: `AnchorComponent.head()` keeps it on the device.
        self.phone = Entity(name="Phone")
        self.phone.components.set(AnchorComponent.head())
        # The spot in front of the phone where Reset puts the Sun.
        self.marker = Entity(name="InFront")
        self.marker.transform.translation = AHEAD
        self.phone.add(self.marker)

    @property
    def is_on(self) -> bool:
        return self.scene.ar

    def enter(self) -> None:
        """Shows the solar system in the room, in front of where AR starts."""
        if self.is_on:
            return
        # The room's coordinates start where the phone is when AR starts,
        # -Z the way it faces, so AHEAD is in front of it.
        transform = self.content.transform
        transform.translation = AHEAD
        transform.rotation = Quaternion.from_axis_angle(Vector3.right(), AR_TILT)
        transform.scale = Vector3(AR_SCALE, AR_SCALE, AR_SCALE)
        self.scene.add(self.phone)
        # Last, so the view switches to the camera with everything in place.
        self.scene.ar = True

    def exit(self) -> None:
        """Back to the overview, as it was before AR."""
        if not self.is_on:
            return
        self.scene.remove(self.phone)
        transform = self.content.transform
        transform.translation = Vector3.zero()
        transform.rotation = overview_rotation()
        transform.scale = Vector3.one()
        self.scene.ar = False

    def place_in_front(self) -> None:
        """Reset position: the Sun goes where the marker in front of the phone is now."""
        # An entity that draws nothing has a point for bounds: its own place,
        # in the scene's space.
        self.content.transform.translation = self.marker.bounds().center
