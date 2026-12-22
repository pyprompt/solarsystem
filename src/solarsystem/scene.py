"""Builds the 3D scene: loads the models and gives each planet its orbit.

The models and their layout are data, not code: `assets/SolarSystem.usda` is a
small text file that places the Sun, the planets and the sky, and refers to
one binary `.usd` file for each. Python only adds behaviour on top.

There is no camera in the file or here, on purpose. A scene without one is
framed by its view: the view measures the content, leaving the sky out, and
puts its own camera far enough back to show all of it, level with the Sun.
A scene camera would look better placed, but a scene that has one keeps
drawing from it in AR, and the planets stay glued to the screen.
"""

import platform
from math import radians
from pathlib import Path

from scenes import Entity, Quaternion, Scene, Vector3
from scenes.components import BackdropComponent

from solarsystem.orbits import Orbit, OrbitSystem, position
from solarsystem.planets import PLANETS, longitude, now

ASSETS = Path(__file__).resolve().parents[1] / "assets"
USD_SCENE = ASSETS / "SolarSystem.usda"
# How far the solar system is tipped towards the viewer, far side up.
OVERVIEW_TILT = radians(35)


def build_scene() -> tuple[Scene, Entity]:
    """The scene, and the entity holding everything in it.

    The second is what AR moves and shrinks: moving one parent entity moves
    the Sun, the planets and their orbits together.
    """
    # Loading a USD file gives one entity with the file's prims as its
    # descendants, each under the name it has in the file.
    solar_system = Entity(name="SolarSystem", path=str(USD_SCENE))
    # Before the scene first shows: its view frames the content once, as it is then.
    solar_system.transform.rotation = overview_rotation()
    scene = Scene(solar_system)
    mark_sky_as_backdrop(scene)
    start_orbits(scene)
    return scene, solar_system


def overview_rotation() -> Quaternion:
    """How the solar system is turned outside AR, so the orbits show as ovals.

    The view's own camera looks at the content from the side, where flat
    orbits are a line. With no camera to raise, the content is tipped instead:
    35° towards the viewer, the same picture as looking down from 35° up.

    Not on Vision Pro: there you look down at the volume yourself, and a
    tipped solar system would only look crooked.
    """
    if platform.system() == "visionOS":
        return Quaternion.identity()
    return Quaternion.from_axis_angle(Vector3.right(), OVERVIEW_TILT)


def require_entity(scene: Scene, name: str) -> Entity:
    """A typo in a name should fail here, by name, not later as a `None`."""
    entity = scene.find(name)
    if entity is None:
        raise ValueError(f"{name} is missing from {USD_SCENE.name}")
    return entity


def mark_sky_as_backdrop(scene: Scene) -> None:
    """Tells the scene the starfield is its surroundings, not its content.

    The sky is a sphere 80 m in radius around everything. A backdrop is left
    out when the scene measures itself to frame or fit its content, and the
    scene hides it by itself where it would be in the way: in AR, where it
    would cover the camera's picture of the room.
    """
    require_entity(scene, "SkySphere").components.set(BackdropComponent())


def start_orbits(scene: Scene) -> None:
    """Puts each planet where it is today, and sets it moving from there."""
    today = now()
    for planet in PLANETS:
        entity = require_entity(scene, planet.name)
        orbit = Orbit(planet.orbit_radius, longitude(planet, today), planet.period)
        entity.components.set(orbit)
        # Now, rather than on the first frame: no jump from the file's layout.
        entity.transform.translation = position(orbit)
    # A system belongs to no scene: once registered, it runs for every scene
    # that's showing, on whatever entities its query finds there.
    OrbitSystem.register()
