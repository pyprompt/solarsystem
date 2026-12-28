"""Augmented reality: the solar system in your room, on iPhone and iPad.

Turning on `scene.ar` is most of it. The scene then draws over the camera's
picture, in the room's coordinates: 1 unit is 1 metre, and the scene stays
put as you walk around it. It also hides backdrops, so the starfield makes
way for the room. This module handles the rest:

The room and the overview use separate scene views so the AR tracking camera
cannot carry its framing back into the regular window. Only the solar system
moves between scenes; its planets keep orbiting.

1. Camera. The overview camera is removed before AR starts, and is reset and
   added back to the overview scene after AR stops.
2. Size. The model is 17 m across, far too large for a room. In AR it's
   shrunk to 5%, about 83 cm across.
3. Place. An empty entity rides on the phone, with a marker 1 m in front of
   it. Reset position moves the solar system to where that marker is now.
"""

from scenes import Entity, Scene, Vector3
from scenes.components import AnchorComponent

from solarsystem.scene import reset_overview_camera

# 5% of the model's size: Neptune's orbit, 16.6 m across, becomes 83 cm, and
# the Sun a 7 cm ball.
AR_SCALE = 0.05
# Where the Sun goes: 1 m in front of the phone and 25 cm lower, so the whole
# system is in view and seen from a little above.
AHEAD = Vector3(0, -0.25, -1.0)


class ARPlacement:
    """Moves the solar system in and out of AR, and to the phone on Reset."""

    def __init__(self, scene: Scene, content: Entity, overview_camera: Entity) -> None:
        self.scene = scene
        self.room = Scene(camera_control=None)
        self.content = content
        self.overview_camera = overview_camera
        # Follows the phone: `AnchorComponent.head()` keeps it on the device.
        self.phone = Entity(name="Phone")
        self.phone.components.set(AnchorComponent.head())
        # The spot in front of the phone where Reset puts the Sun.
        self.marker = Entity(name="InFront")
        self.marker.transform.translation = AHEAD
        self.phone.add(self.marker)

    @property
    def is_on(self) -> bool:
        return self.room.ar

    @property
    def active_scene(self) -> Scene:
        return self.room if self.is_on else self.scene

    def enter(self) -> None:
        """Shows the solar system in the room, in front of where AR starts."""
        if self.is_on:
            return
        self.scene.remove(self.overview_camera)
        self.scene.remove(self.content)
        # The room's coordinates start where the phone is when AR starts,
        # -Z the way it faces, so AHEAD is in front of it.
        transform = self.content.transform
        transform.translation = AHEAD
        transform.scale = Vector3(AR_SCALE, AR_SCALE, AR_SCALE)
        self.room.add(self.content)
        self.room.add(self.phone)
        self.room.ar = True

    def exit(self) -> None:
        """Restore the full-size solar system and the default overview framing."""
        if not self.is_on:
            return
        self.room.ar = False
        self.room.remove(self.phone)
        self.room.remove(self.content)
        transform = self.content.transform
        transform.translation = Vector3.zero()
        transform.scale = Vector3.one()
        reset_overview_camera(self.overview_camera)
        self.scene.add(self.content)
        self.scene.add(self.overview_camera)

    def place_in_front(self) -> None:
        """Reset position: the Sun goes where the marker in front of the phone is now."""
        # An entity that draws nothing has a point for bounds: its own place,
        # in the scene's space.
        self.content.transform.translation = self.marker.bounds().center
