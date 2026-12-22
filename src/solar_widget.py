"""Today's planet positions as a Home Screen widget, from the date alone: no network.

PyPrompt finds this module by `[tool.pyprompt] widget` in pyproject.toml and
calls its `widget()` about every 30 minutes, in a small process of its own:
it has `views` and the standard library, but no `scenes`. The planets and the
maths come from `solarsystem.planets`, which the 3D scene uses too, so both
show the same sky.

The map spaces the orbits evenly; at true distances the inner four planets
would sit on the Sun. Planet sizes are relative, not to scale.

Everything is drawn with a few dozen shapes and texts, no images: a widget
has little memory.
"""
import math
from datetime import datetime

from views import Alignment, Circle, Color, Font, HStack, Percent, Rectangle, SizeContainer, Spacer, Text, VStack, View, ZStack

from solarsystem.planets import PLANETS, longitude, now

# A few faint stars: x and y in % of the sky, diameter in points, white's alpha.
STARS = (
    (8, 12, 1.5, "99"), (23, 78, 1, "66"), (37, 6, 1, "80"), (52, 92, 1.5, "70"), (64, 18, 1, "60"),
    (78, 64, 1, "80"), (91, 8, 1.5, "90"), (86, 88, 1, "60"), (12, 52, 1, "50"), (45, 40, 1, "40"),
    (70, 40, 1.5, "55"), (95, 46, 1, "70"), (30, 30, 1, "50"), (5, 90, 1.5, "70"),
)
SKY = "#060818"
NEBULA = "#2B3A8C"


def sky(scale: float) -> View:
    """A deep night sky with a soft glow at the top and a few stars, to put behind the widget."""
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


def orbit_map(scale: float) -> View:
    """A square map: the glowing Sun, eight evenly spaced rings and today's planets."""
    today = now()
    rings = [22 + i * (96 - 22) / (len(PLANETS) - 1) for i in range(len(PLANETS))]  # Diameters, % of the map.
    layers = [
        Circle(fill="#FF9F0A30").size(Percent(17), Percent(17)).shadow(radius=8 * scale, color="#FF9F0A60"),
        Circle(fill="#FFD60A").size(Percent(9), Percent(9)).shadow(radius=4 * scale, color="#FFB300"),
    ]
    layers += [Circle(fill=Color.CLEAR, stroke="#FFFFFF24").size(Percent(ring), Percent(ring)) for ring in rings]
    for ring, planet in zip(rings, PLANETS):
        angle = math.radians(longitude(planet, today))
        # Counterclockwise from the right, as seen from the ecliptic's north.
        # A view's y grows downwards, hence the minus.
        x, y = ring / 2 * math.cos(angle), -ring / 2 * math.sin(angle)
        dot = Circle(fill=planet.colour).size(Percent(planet.dot), Percent(planet.dot))
        if planet.name == "Saturn":  # From the north, its rings circle it.
            dot = ZStack(
                Circle(fill=Color.CLEAR, stroke="#E9D9A8B0", line_width=1.2 * scale)
                    .size(Percent(planet.dot * 1.9), Percent(planet.dot * 1.9)),
                dot,
            )
        layers.append(dot.transform(x=Percent(x), y=Percent(y)))
    return SizeContainer(ZStack(*layers)).size(aspect_ratio=1)


def legend(columns: int, font: Font) -> View:
    """The planets' names with their colours, in columns from the Sun outwards."""
    rows = len(PLANETS) // columns
    return HStack(
        *[
            VStack(
                *[
                    HStack(
                        Circle(fill=planet.colour).size(7, 7),
                        Text(planet.name).font(font).foreground("#FFFFFFD0"),
                        spacing=5,
                    )
                    for planet in PLANETS[column * rows:(column + 1) * rows]
                ],
                alignment=Alignment.LEADING,
                spacing=3,
            )
            for column in range(columns)
        ],
        alignment=Alignment.TOP,
        spacing=12,
    )


def heading(font: Font) -> View:
    """Today's date, over what the map shows."""
    today = datetime.now()
    return VStack(
        Text(f"{today.strftime('%A')}, {today.day} {today.strftime('%B')}").font(font).bold().foreground(Color.WHITE),
        Text("The planets today, from above").font(Font.CAPTION2).foreground("#FFFFFF99"),
        alignment=Alignment.LEADING,
        spacing=1,
    )


def widget(size=None) -> View:
    """The orbit map; wider sizes add the date and a legend. `size` is a
    `widgets.WidgetSize` from PyPrompt 2.5.2; 2.5.1 passes none, in small and medium."""
    if size == "medium":
        content = HStack(
            orbit_map(1),
            VStack(heading(Font.CAPTION), Spacer(), legend(2, Font.CAPTION2), alignment=Alignment.LEADING),
            spacing=14,
        )
        scale = 1
    elif size == "large":
        content = VStack(
            heading(Font.HEADLINE),
            orbit_map(2),
            legend(4, Font.CAPTION),
            alignment=Alignment.LEADING,
            spacing=8,
        )
        scale = 2
    elif size == "extra_large":
        content = HStack(
            orbit_map(2),
            VStack(heading(Font.TITLE3), Spacer(), legend(2, Font.SUBHEADLINE), alignment=Alignment.LEADING),
            spacing=28,
        )
        scale = 2
    else:
        # Small, and medium before 2.5.2: the map at the leading edge.
        content = orbit_map(1)
        scale = 1
    # The sky reaches past the widget's margins to its edges; the widget clips it.
    return content.align(Alignment.TOP_LEADING).background(sky(scale).padding(-40))
