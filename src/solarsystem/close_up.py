"""Pick a planet: the camera flies to it, and stays with it on its orbit.

The scene's `camera_control` lets a drag turn the camera around the middle of
the scene, where the Sun is. So the camera doesn't follow a planet: the whole
solar system moves instead, and keeps the planet in the middle. The camera only
comes nearer, and a drag turns it around the planet as it did around the Sun.

It works like `orbits.py`: a `Focus` component on the solar system says what's
in the middle, and the `FocusSystem` keeps it there, every frame.

A tap picks a planet on iPhone, iPad and Mac. The Apple TV remote has nothing
to tap with, but it moves between buttons, so there each planet has one.

Not in AR or on Vision Pro: there you are the camera yourself.
"""

import platform
from math import cos, pi

from scenes import CameraControl, Component, Entity, Scene, SceneContext, Vector3
from scenes.components import CollisionComponent, ShapeResource, TapComponent
from views import Alignment, Button, Edges, HStack, Image, View, VStack

from solarsystem.details import DetailsSheet
from solarsystem.orbits import OrbitSystem
from solarsystem.planets import PLANETS
from solarsystem.scene import OVERVIEW, require_entity, reset_overview_camera

FLIGHT_TIME = 1.6  # Seconds.
# How far the camera stays from a planet, for each metre of the planet's size.
DISTANCE = 4.0
# A planet takes taps in a ball at least this big, in metres: the smallest
# ones are hard to hit with a finger from the overview.
TAP_RADIUS = 0.6
HAS_REMOTE = platform.system() == "tvOS"


class Focus(Component):
    """On the solar system: what's in the middle, and how far the flight there is."""

    def __init__(self, scene: Scene, camera: Entity, start: Vector3, planet: Entity | None) -> None:
        """start: Where the solar system is now. planet: None for the overview, with the Sun in the middle."""
        self.scene = scene
        self.camera = camera
        self.start = start
        self.planet = planet
        # The camera keeps its direction, and only its distance changes.
        place = camera.transform.translation.copy()
        self.direction = place.normalized()
        self.start_distance = place.length()
        self.distance = planet.bounds().radius * DISTANCE if planet else OVERVIEW.length()
        self.progress = 0.0


class FocusSystem(OrbitSystem):
    """Moves the planets, and then the solar system, so that the one in focus stays in the middle.

    One system for both, as systems run in no set order: moved before its
    planet, the solar system would be a frame behind, and the planet would shake.
    """

    def update(self, context: SceneContext) -> None:
        super().update(context)
        for solar_system in context.query(Focus):
            focus = solar_system.components[Focus]
            in_flight = focus.progress < 1
            focus.progress = min(focus.progress + context.delta_time / FLIGHT_TIME, 1)
            # Also from 0 to 1, but slow at both ends.
            part = (1 - cos(focus.progress * pi)) / 2
            place = -focus.planet.transform.translation if focus.planet else Vector3.zero()
            solar_system.transform.translation = focus.start + (place - focus.start) * part
            if in_flight:
                distance = focus.start_distance + (focus.distance - focus.start_distance) * part
                focus.camera.transform.translation = focus.direction * distance
                focus.camera.look_at(Vector3.zero())
                if focus.progress == 1:
                    focus.scene.camera_control = CameraControl.ORBIT


class CloseUp:
    """Flies the overview camera to the planet you pick, and back."""

    def __init__(self, scene: Scene, solar_system: Entity, camera: Entity) -> None:
        self.scene = scene
        self.solar_system = solar_system
        self.camera = camera
        self.details = DetailsSheet()
        self.visited: Entity | None = None
        self.planet_controls = HStack(
            Button("Overview", action=self.show_overview),
            Button(Image.system("info.circle"), action=self.show_details),
        )
        # Over the scene: empty until there's an overview to go back to.
        self.controls = VStack()
        self.planet_buttons = HStack()
        for planet in PLANETS:
            entity = require_entity(scene, planet.name)
            if HAS_REMOTE:
                # `planet=entity` keeps this turn's planet: the loop's variable moves on.
                self.planet_buttons.content.append(
                    Button(planet.name, action=lambda planet=entity: self.fly_to(planet))
                )
            else:
                self.take_taps(entity)
        OrbitSystem.unregister()
        FocusSystem.register()

    def view(self) -> View:
        bottom = self.controls
        if HAS_REMOTE:
            # One row: the remote goes up only to a button right above.
            bottom = HStack(self.planet_buttons, self.controls)
        return self.scene.overlay(bottom.padding(40, Edges.BOTTOM), alignment=Alignment.BOTTOM)

    def fly_to(self, planet: Entity) -> None:
        """What a tap on a planet does, or its button."""
        # In AR the planets are in another scene, without this camera.
        if self.scene.find(planet.name) is None:
            return
        self.focus(planet)
        # Changed in place, as a stack's `content` can't be replaced.
        self.controls.content.clear()
        self.controls.content.append(self.planet_controls)

    def show_overview(self) -> None:
        self.focus(None)
        self.controls.content.clear()

    def show_details(self) -> None:
        if self.visited is not None:
            self.details.show(self.visited.name)

    def reset(self) -> None:
        """The overview at once, as it was when the window opened."""
        self.show_overview()
        self.solar_system.components.remove(Focus)
        self.solar_system.transform.translation = Vector3.zero()
        reset_overview_camera(self.camera)
        self.scene.camera_control = CameraControl.ORBIT

    def focus(self, planet: Entity | None) -> None:
        # Off for the flight: a drag would pull the camera away.
        self.scene.camera_control = None
        start = self.solar_system.transform.translation.copy()
        self.solar_system.components.set(Focus(self.scene, self.camera, start, planet))
        if not HAS_REMOTE:
            # The visited planet takes no taps: from so near, its ball hides the others.
            if self.visited is not None:
                self.take_taps(self.visited)
            if planet is not None:
                planet.components.remove(TapComponent)
                planet.components.remove(CollisionComponent)
        self.visited = planet

    def take_taps(self, planet: Entity) -> None:
        size = planet.bounds().extents
        # The smallest side: a ring makes the box wider than the planet.
        radius = max(min(size.x, size.y, size.z) / 2, TAP_RADIUS)
        planet.components.set(CollisionComponent(ShapeResource.sphere(radius)))
        planet.components.set(TapComponent(self.fly_to))
