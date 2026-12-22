"""Today's planet positions as a Home Screen widget, from the date alone: no network.

The orbital elements are JPL's "Approximate Positions of the Planets"
(https://ssd.jpl.nasa.gov/planets/approx_pos.html, Table 1, 1800 to 2050).
The longitudes ignore inclination and the slow drift of the orbits: well
under a degree. The map spaces the orbits evenly; at true distances the inner
four planets would sit on the Sun. Planet sizes are relative, not to scale.

Everything is drawn with a few dozen shapes and texts, no images: a widget
has little memory.
"""
import math
from datetime import datetime, timezone

from views import Alignment, Circle, Color, Font, HStack, Percent, Rectangle, SizeContainer, Spacer, Text, VStack, View, ZStack

J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)

# Mean longitude L0 (°), its rate (° per century), longitude of perihelion (°),
# eccentricity, and the dot's colour and diameter in % of the map.
PLANETS = {
    "Mercury": (252.25032350, 149472.67411175, 77.45779628, 0.20563593, "#B8B8B8", 2.6),
    "Venus": (181.97909950, 58517.81538729, 131.60246718, 0.00677672, "#F5D49A", 3.6),
    "Earth": (100.46457166, 35999.37244981, 102.93768193, 0.01671123, "#4FA3FF", 3.8),
    "Mars": (-4.55343205, 19140.30268499, -23.94362959, 0.09339410, "#FF6B4A", 3.0),
    "Jupiter": (34.39644051, 3034.74612775, 14.72847983, 0.04838624, "#E8B583", 7.0),
    "Saturn": (49.95424423, 1222.49362201, 92.59887831, 0.05386179, "#F2DC9B", 6.0),
    "Uranus": (313.23810451, 428.48202785, 170.95427630, 0.04725744, "#9FE3E8", 4.6),
    "Neptune": (-55.12002969, 218.45945325, 44.96476227, 0.00859048, "#5B7BFF", 4.4),
}


def longitude(name: str, when: datetime) -> float:
    """The planet's heliocentric ecliptic longitude in degrees, 0 to 360."""
    l0, rate, perihelion, e, _, _ = PLANETS[name]
    centuries = (when - J2000).total_seconds() / 86400 / 36525
    mean_anomaly = math.radians((l0 + rate * centuries - perihelion) % 360)
    eccentric = mean_anomaly + e * math.sin(mean_anomaly)
    for _ in range(8):  # Kepler's equation, by Newton's method.
        eccentric -= (eccentric - e * math.sin(eccentric) - mean_anomaly) / (1 - e * math.cos(eccentric))
    true_anomaly = 2 * math.atan2(
        math.sqrt(1 + e) * math.sin(eccentric / 2), math.sqrt(1 - e) * math.cos(eccentric / 2)
    )
    return (math.degrees(true_anomaly) + perihelion) % 360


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
    now = datetime.now(timezone.utc)
    rings = [22 + i * (96 - 22) / (len(PLANETS) - 1) for i in range(len(PLANETS))]  # Diameters, % of the map.
    layers = [
        Circle(fill="#FF9F0A30").size(Percent(17), Percent(17)).shadow(radius=8 * scale, color="#FF9F0A60"),
        Circle(fill="#FFD60A").size(Percent(9), Percent(9)).shadow(radius=4 * scale, color="#FFB300"),
    ]
    layers += [Circle(fill=Color.CLEAR, stroke="#FFFFFF24").size(Percent(ring), Percent(ring)) for ring in rings]
    for ring, (name, (*_, colour, dot)) in zip(rings, PLANETS.items()):
        angle = math.radians(longitude(name, now))
        # Counterclockwise from the right, as seen from the ecliptic's north.
        x, y = ring / 2 * math.cos(angle), -ring / 2 * math.sin(angle)
        planet = Circle(fill=colour).size(Percent(dot), Percent(dot))
        if name == "Saturn":  # From the north, its rings circle it.
            planet = ZStack(
                Circle(fill=Color.CLEAR, stroke="#E9D9A8B0", line_width=1.2 * scale)
                    .size(Percent(dot * 1.9), Percent(dot * 1.9)),
                planet,
            )
        layers.append(planet.transform(x=Percent(x), y=Percent(y)))
    return SizeContainer(ZStack(*layers)).size(aspect_ratio=1)


def legend(columns: int, font: Font) -> View:
    """The planets' names with their colours, in columns from the Sun outwards."""
    names = list(PLANETS)
    rows = len(names) // columns
    return HStack(
        *[
            VStack(
                *[
                    HStack(
                        Circle(fill=PLANETS[name][4]).size(7, 7),
                        Text(name).font(font).foreground("#FFFFFFD0"),
                        spacing=5,
                    )
                    for name in names[column * rows:(column + 1) * rows]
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
