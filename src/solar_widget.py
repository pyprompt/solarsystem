"""Today's planet positions as a Home Screen widget, from the date alone: no network.

The orbital elements are JPL's "Approximate Positions of the Planets"
(https://ssd.jpl.nasa.gov/planets/approx_pos.html, Table 1, 1800 to 2050).
The longitudes ignore inclination and the slow drift of the orbits: well
under a degree. The map spaces the orbits evenly; at true distances the inner
four planets would sit on the Sun.
"""
import math
from datetime import datetime, timezone

from views import Alignment, Circle, Color, Percent, SizeContainer, View, ZStack

J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)

# Mean longitude L0 (°), its rate (° per century), longitude of perihelion (°),
# eccentricity, and the dot's colour and size in points.
PLANETS = {
    "Mercury": (252.25032350, 149472.67411175, 77.45779628, 0.20563593, "#B8B8B8", 4),
    "Venus": (181.97909950, 58517.81538729, 131.60246718, 0.00677672, "#F5D49A", 5),
    "Earth": (100.46457166, 35999.37244981, 102.93768193, 0.01671123, "#4FA3FF", 5),
    "Mars": (-4.55343205, 19140.30268499, -23.94362959, 0.09339410, "#FF6B4A", 4),
    "Jupiter": (34.39644051, 3034.74612775, 14.72847983, 0.04838624, "#E8B583", 7),
    "Saturn": (49.95424423, 1222.49362201, 92.59887831, 0.05386179, "#F2DC9B", 6),
    "Uranus": (313.23810451, 428.48202785, 170.95427630, 0.04725744, "#9FE3E8", 5),
    "Neptune": (-55.12002969, 218.45945325, 44.96476227, 0.00859048, "#2F4BFF", 5),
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


def widget() -> View:
    """A square orbit map: the Sun, eight evenly spaced rings and today's planets."""
    now = datetime.now(timezone.utc)
    rings = [22 + i * (96 - 22) / (len(PLANETS) - 1) for i in range(len(PLANETS))]  # Diameters, % of the map.
    layers = [Circle(fill="#FFD60A").size(Percent(9), Percent(9))]
    layers += [Circle(fill=Color.CLEAR, stroke="#FFFFFF40").size(Percent(ring), Percent(ring)) for ring in rings]
    for ring, (name, (*_, colour, dot)) in zip(rings, PLANETS.items()):
        angle = math.radians(longitude(name, now))
        # Counterclockwise from the right, as seen from the ecliptic's north.
        x, y = ring / 2 * math.cos(angle), -ring / 2 * math.sin(angle)
        layers.append(Circle(fill=colour).size(dot, dot).transform(x=Percent(x), y=Percent(y)))
    # Square, at the leading edge: medium keeps the small size's map.
    return SizeContainer(ZStack(*layers)).size(aspect_ratio=1).align(Alignment.LEADING)

