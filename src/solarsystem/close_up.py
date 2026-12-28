"""Tap a planet: the camera flies to it, and stays with it on its orbit.

It works like `orbits.py`: a `Flight` component on the camera says where the
camera is going, and the `FlightSystem` moves it there, every frame. An
animation to a fixed place wouldn't do, as the planet moves on meanwhile.

While the camera is with a planet, the scene's `camera_control` is off, so a
drag doesn't pull it away. The Overview button brings both back.

Only on iPhone, iPad and Mac, and not in AR: there and on Vision Pro you are
the camera yourself.
"""

from collections.abc import Callable
from math import cos, pi

from scenes import CameraControl, Component, Entity, Scene, SceneContext, System, Vector3
from scenes.components import CollisionComponent, ShapeResource, TapComponent
from views import Alignment, Button, Edges, View, VStack

from solarsystem.planets import PLANETS
from solarsystem.scene import OVERVIEW, require_entity, reset_overview_camera

FLIGHT_TIME = 1.6  # Seconds.
# How far the camera stays from a planet, for each metre of the planet's size.
DISTANCE = 4.0
# A planet takes taps in a ball at least this big, in metres: the smallest
# ones are hard to hit with a finger, seen from 38 m away.
TAP_RADIUS = 0.6


class Flight(Component):
    """On the camera: where it's going, where it started, and how far it is."""

    def __init__(self, camera: Entity, aim: Vector3, planet: Entity | None, on_arrival: Callable[[], None]) -> None:
        """aim: The point it looks at now. planet: None for the way back to the overview."""
        self.start = camera.transform.translation.copy()
        self.start_aim = aim
        self.aim = aim
        self.planet = planet
        self.size = planet.bounds().radius if planet else 0
        self.on_arrival = on_arrival
        self.progress = 0.0

    def destination(self) -> tuple[Vector3, Vector3]:
        """Where the camera should be at this moment, and what it should look at."""
        if self.planet is None:
            return OVERVIEW, Vector3.zero()
        centre = self.planet.transform.translation.copy()
        # From beside the orbit and a little above. It turns with the planet,
        # so the planet always shows the same side of its sky.
        outward = centre.normalized()
        ahead = Vector3.up().cross(outward)
        direction = (ahead + outward * 0.6 + Vector3.up() * 0.4).normalized()
        return centre + direction * (self.size * DISTANCE), centre


class FlightSystem(System):
    """Moves a camera that has a `Flight`, and then keeps it with its planet."""

    def update(self, context: SceneContext) -> None:
        for camera in context.query(Flight):
            flight = camera.components[Flight]
            was_on_its_way = flight.progress < 1
            flight.progress = min(flight.progress + context.delta_time / FLIGHT_TIME, 1)
            # Also from 0 to 1, but slow at both ends.
            part = (1 - cos(flight.progress * pi)) / 2
            place, aim = flight.destination()
            flight.aim = flight.start_aim + (aim - flight.start_aim) * part
            camera.transform.translation = flight.start + (place - flight.start) * part
            camera.look_at(flight.aim)
            if was_on_its_way and flight.progress == 1:
                flight.on_arrival()


class CloseUp:
    """Flies the overview camera to the planet you tap, and back."""

    def __init__(self, scene: Scene, camera: Entity) -> None:
        self.scene = scene
        self.camera = camera
        # Over the scene: empty until there's an overview to go back to.
        self.controls = VStack()
        self.overview_button = Button("Overview", action=self.show_overview).padding(40, Edges.BOTTOM)
        self.visited: Entity | None = None
        for planet in PLANETS:
            self.take_taps(require_entity(scene, planet.name))
        FlightSystem.register()

    def view(self) -> View:
        return self.scene.overlay(self.controls, alignment=Alignment.BOTTOM)

    def take_taps(self, planet: Entity) -> None:
        size = planet.bounds().extents
        # The smallest side: a ring makes the box wider than the planet.
        radius = max(min(size.x, size.y, size.z) / 2, TAP_RADIUS)
        planet.components.set(CollisionComponent(ShapeResource.sphere(radius)))
        planet.components.set(TapComponent(self.fly_to))

    def visit(self, planet: Entity | None) -> None:
        """The planet being visited takes no taps: seen from so near, its ball hides the others."""
        if self.visited is not None:
            self.take_taps(self.visited)
        if planet is not None:
            planet.components.remove(TapComponent)
            planet.components.remove(CollisionComponent)
        self.visited = planet

    def fly_to(self, planet: Entity) -> None:
        """What a tap on a planet does."""
        # In AR the planets are in another scene, without this camera.
        if self.scene.find(planet.name) is None:
            return
        self.visit(planet)
        self.scene.camera_control = None
        self.start_flight(planet, on_arrival=lambda: None)
        # Changed in place, as a stack's `content` can't be replaced.
        self.controls.content.clear()
        self.controls.content.append(self.overview_button)

    def show_overview(self) -> None:
        self.controls.content.clear()
        self.visit(None)
        self.start_flight(None, on_arrival=self.reset)

    def reset(self) -> None:
        """The overview at once, with the drag back on."""
        self.controls.content.clear()
        self.visit(None)
        self.camera.components.remove(Flight)
        reset_overview_camera(self.camera)
        self.scene.camera_control = CameraControl.ORBIT

    def start_flight(self, planet: Entity | None, on_arrival: Callable[[], None]) -> None:
        flight = self.camera.components.get(Flight)
        # Orbiting, the camera looks at the Sun.
        aim = flight.aim if flight else Vector3.zero()
        self.camera.components.set(Flight(self.camera, aim, planet, on_arrival))
