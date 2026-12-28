"""The immersive scene on Vision Pro: the volume becomes the room around you.

`Volume()` and `Immersive()` say how a window shows, and a scene is only ever in
one place: the window that shows it last has it. So nothing is copied here. The
Immersive button shows the same scene in a second window, in the room, where
it has its full size: 17 m across, under the starfield. The volume closes, and
opens again when the room closes.
"""

from scenes import Entity, Scene, Vector3
from views import Button, Immersive, Percent, SizeContainer, Volume, Window

# Where the Sun goes. The room's coordinates start on the floor below you, -Z
# the way you face: 4.5 m ahead, and low enough to look down on the orbits.
SUN_IN_ROOM = Vector3(0, 0.6, -4.5)

# In metres. The scene shrinks to the volume's smallest side, so it's a cube.
VOLUME_SIZE = Vector3(1.4, 1.4, 1.4)
# A volume centers its scene, 50% above its base. This moves the flat solar system
# down to 10%: just above the base, and clear of the button from far away too.
DOWN_TO_BASE = Percent(40)


class ImmersiveMode:
    """Moves the solar system between its volume and the room."""

    def __init__(self, scene: Scene, solar_system: Entity) -> None:
        self.solar_system = solar_system
        button = Button("Immersive", action=self.enter)
        # The view moves, not the scene, which keeps its place in the room.
        lowered = SizeContainer(scene.transform(y=DOWN_TO_BASE))
        self.volume = Window(lowered.toolbar(button), presentation=Volume(VOLUME_SIZE))
        # `on_close` runs however the room closes: by its button, or by the Digital Crown.
        self.room = Window(scene, presentation=Immersive(), on_close=self.leave)
        # Beside a scene, other views become a panel in front of you, above eye level.
        self.room.add(Button("Exit", action=self.room.close))

    def show(self) -> None:
        self.volume.show()

    def enter(self) -> None:
        self.solar_system.transform.translation = SUN_IN_ROOM
        self.room.show()
        self.volume.close()

    def leave(self) -> None:
        """Back into the volume, which shrinks the scene to fit by itself."""
        self.solar_system.transform.translation = Vector3.zero()
        self.volume.show()
