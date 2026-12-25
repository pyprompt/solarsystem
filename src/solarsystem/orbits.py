"""What moves the planets: an `Orbit` component and the `OrbitSystem` that reads it.

`scenes` is an entity-component-system (ECS), as RealityKit is underneath:

- An *entity* is a thing in the scene: a planet's model, here.
- A *component* is data attached to an entity. It does nothing by itself.
- A *system* runs every frame, asks the scene for the entities that have a
  certain component, and changes them.

So a planet doesn't move itself. It only carries an `Orbit` that says how it
should move, and one `OrbitSystem` moves every entity that has one. A moon
would need no new code: give its entity an `Orbit` too.
"""

from math import cos, radians, sin, tau

from scenes import Component, SceneContext, System, Vector3


class Orbit(Component):
    """A circle around the parent's origin, and where on it the entity is."""

    def __init__(self, radius: float, longitude: float, period: float) -> None:
        """longitude: Where it starts, in degrees. period: Seconds for one round."""
        self.radius = radius
        self.angle = radians(longitude)
        self.speed = tau / period  # Radians per second.


def position(orbit: Orbit) -> Vector3:
    """Where the orbit puts its entity, in its parent's space.

    Scenes are Y-up, so the orbits lie flat in the X-Z plane. Seen from above
    with +X to the right, -Z points up the screen: the minus sign makes the
    angle grow counterclockwise, as longitudes do and as the widget draws them.
    """
    return Vector3(orbit.radius * cos(orbit.angle), 0, -orbit.radius * sin(orbit.angle))


class OrbitSystem(System):
    """Moves every entity that has an `Orbit` along it, every frame."""

    def update(self, context: SceneContext) -> None:
        for entity in context.query(Orbit):
            orbit = entity.components[Orbit]
            # By the time since the last frame, not by a fixed step: the
            # planets keep their speed whatever the frame rate is.
            orbit.angle = (orbit.angle + orbit.speed * context.delta_time) % tau
            entity.transform.translation = position(orbit)
