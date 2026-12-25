"""Today's planet positions as a flat map, drawn with shapes alone.

The Home Screen widget and the Apple Watch show it, as neither has `scenes`.
The planets and the maths come from `solarsystem.planets`, which the 3D scene
uses too, so all show the same sky.

The map spaces the orbits evenly; at true distances the inner four planets
would sit on the Sun. Planet sizes are relative, not to scale.
"""
import math

from views import Circle, Color, Percent, Rectangle, SizeContainer, Transform, View, ZStack

from solarsystem.planets import PLANETS, longitude, now

# A few faint stars: x and y in % of the sky, diameter in points, white's alpha.
STARS = (
    (8, 12, 1.5, "99"), (23, 78, 1, "66"), (37, 6, 1, "80"), (52, 92, 1.5, "70"), (64, 18, 1, "60"),
    (78, 64, 1, "80"), (91, 8, 1.5, "90"), (86, 88, 1, "60"), (12, 52, 1, "50"), (45, 40, 1, "40"),
    (70, 40, 1.5, "55"), (95, 46, 1, "70"), (30, 30, 1, "50"), (5, 90, 1.5, "70"),
)
# The orbits' diameters in % of the map, from the Sun outwards.
RINGS = [22 + i * (96 - 22) / (len(PLANETS) - 1) for i in range(len(PLANETS))]
SKY = "#060818"
NEBULA = "#2B3A8C"


def sky(scale: float) -> View:
    """A deep night sky with a soft glow at the top and a few stars, to put behind the map."""
    layers = [
        Rectangle(SKY, corner_radius=0),
        # A band just above the top edge: only its blurred shadow shows, lighter at the top.
        Rectangle(NEBULA, corner_radius=0).size(Percent(120), Percent(40))
            .transform(y=Percent(-68))
            .shadow(radius=50 * scale, color=NEBULA),
    ]
    for x, y, dot, alpha in STARS:
        layers.append(Circle(fill=f"#FFFFFF{alpha}").size(dot * scale, dot * scale)
                      .transform(x=Percent(x - 50), y=Percent(y - 50)))
    return SizeContainer(ZStack(*layers))


def place(ring: float, angle: float) -> tuple[Percent, Percent]:
    """Where `angle`, in degrees, is on a ring, from the map's middle.

    Counterclockwise from the right, as seen from the ecliptic's north. A
    view's y grows downwards, hence the minus.
    """
    radius, turn = ring / 2, math.radians(angle)
    return Percent(radius * math.cos(turn)), Percent(-radius * math.sin(turn))


def planet_dots(scale: float) -> list[Transform]:
    """The planets where they are today, from the Sun outwards; moving one sets its `x` and `y`."""
    today = now()
    dots = []
    for ring, planet in zip(RINGS, PLANETS):
        dot = Circle(fill=planet.colour).size(Percent(planet.dot), Percent(planet.dot))
        if planet.name == "Saturn":  # From the north, its rings circle it.
            dot = ZStack(
                Circle(fill=Color.CLEAR, stroke="#E9D9A8B0", line_width=1.2 * scale)
                    .size(Percent(planet.dot * 1.9), Percent(planet.dot * 1.9)),
                dot,
            )
        x, y = place(ring, longitude(planet, today))
        dots.append(dot.transform(x=x, y=y))
    return dots


def orbit_map(scale: float, dots: list[Transform] | None = None) -> View:
    """A square map: the glowing Sun, eight evenly spaced rings and the planets, today's without `dots`."""
    return SizeContainer(ZStack(
        Circle(fill="#FF9F0A30").size(Percent(17), Percent(17)).shadow(radius=8 * scale, color="#FF9F0A60"),
        Circle(fill="#FFD60A").size(Percent(9), Percent(9)).shadow(radius=4 * scale, color="#FFB300"),
        *[Circle(fill=Color.CLEAR, stroke="#FFFFFF24").size(Percent(ring), Percent(ring)) for ring in RINGS],
        *(dots or planet_dots(scale)),
    )).size(aspect_ratio=1)
