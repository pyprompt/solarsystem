"""Load the composed USDA scene and animate its planet entities with scenes ECS."""

from math import atan2, cos, hypot, sin, tau
from pathlib import Path

from scenes import Component, Entity, Scene, SceneContext, System, Vector3
from scenes.components import BackdropComponent

ASSETS = Path(__file__).resolve().parents[1] / "assets"
USD_SCENE = ASSETS / "SolarSystem.usda"
# Seconds per orbit, shortened for the demo. The Sun stays at the origin.
PERIODS = {
    "Mercury": 6,
    "Venus": 9,
    "Earth": 13,
    "Mars": 17,
    "Jupiter": 24,
    "Saturn": 31,
    "Uranus": 39,
    "Neptune": 48,
}


class Orbit(Component):
    def __init__(self, planet: Entity, period: float) -> None:
        # Use the initial position authored in the USDA layout.
        position = planet.transform.translation
        self.radius = hypot(position.x, position.z)
        self.angle = atan2(position.z, position.x)
        self.speed = tau / period


class OrbitSystem(System):
    def update(self, context: SceneContext) -> None:
        for planet in context.query(Orbit):
            orbit = planet.components[Orbit]
            orbit.angle = (orbit.angle + orbit.speed * context.delta_time) % tau
            planet.transform.translation = Vector3(
                orbit.radius * cos(orbit.angle), 0, orbit.radius * sin(orbit.angle)
            )


root = Entity(name="SolarSystem", path=str(USD_SCENE))
system = Scene(root)
for name, period in PERIODS.items():
    planet = system.find(name)
    if planet is None:
        raise ValueError(f"{name} is missing from {USD_SCENE.name}")
    planet.components.set(Orbit(planet, period))

async def add_sky_on_appear() -> None:
    if system.find("SkySphere") is not None:
        return
    sky = await Entity.load(str(ASSETS / "SkySphere.usda"))
    sky.name = "SkySphere"
    # Debug (#239): the sky is the scene's surroundings, hidden where it's fitted.
    sky.components.set(BackdropComponent())
    if system.find("SkySphere") is None:
        system.add(sky)
    debug_sky("after on_appear added it")


def debug_sky(when: str) -> None:
    """Prints where the sky stands, for #239."""
    sky = system.find("SkySphere")
    print(f"[sky] {when}: {sky}, enabled: {sky and sky.is_enabled}, "
          f"backdrop: {sky is not None and BackdropComponent in sky.components}")


OrbitSystem.register()
# Give the default camera the planet-only scene to frame on first display.
content = system.on_appear(add_sky_on_appear).background("black")


class SkyDebugSystem(System):
    """Prints the sky's state every 2 seconds, for #239."""

    def __init__(self) -> None:
        self.elapsed = 0.0

    def update(self, context: SceneContext) -> None:
        self.elapsed += context.delta_time
        if self.elapsed >= 2:
            self.elapsed = 0
            debug_sky("every 2 s")


SkyDebugSystem.register()
