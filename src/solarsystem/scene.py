"""Builds the 3D scene: loads the models and gives each planet its orbit.

The models and their layout are data, not code: `assets/SolarSystem.usda` is a
small text file that places the Sun, the planets and the sky, and refers to
one binary `.usd` file for each. Python adds behaviour and an optional
camera for the windowed overview.
"""

from math import cos, radians, sin
from pathlib import Path

from scenes import Entity, Scene, Vector3
from scenes.components import BackdropComponent, PerspectiveCameraComponent

from solarsystem.orbits import Orbit, OrbitSystem, position
from solarsystem.planets import PLANETS, longitude, now

ASSETS = Path(__file__).resolve().parents[1] / "assets"
USD_SCENE = ASSETS / "SolarSystem.usda"
# Where the camera starts: 38 m from the Sun, 20° above the orbits.
OVERVIEW = Vector3(0, 38 * sin(radians(20)), 38 * cos(radians(20)))


def build_scene() -> tuple[Scene, Entity]:
    """The scene, and the entity holding everything in it.

    The second is what AR moves and shrinks: moving one parent entity moves
    the Sun, the planets and their orbits together.
    """
    # Loading a USD file gives one entity with the file's prims as its
    # descendants, each under the name it has in the file.
    solar_system = Entity(name="SolarSystem", path=str(USD_SCENE))
    scene = Scene(solar_system)
    mark_sky_as_backdrop(scene)
    start_orbits(scene)
    return scene, solar_system


def make_overview_camera() -> Entity:
    """Start 20° above the orbital plane, with the whole system in view."""
    camera = Entity(name="OverviewCamera")
    camera.components.set(PerspectiveCameraComponent())
    reset_overview_camera(camera)
    return camera


def reset_overview_camera(camera: Entity) -> None:
    """Restore the same framing used when the window opens."""
    camera.transform.translation = OVERVIEW
    camera.look_at(Vector3.zero())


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
