"""The planets, and where each one is today. Shared by the 3D scene and the widget.

Both pictures of the solar system start from this one table, so the Home
Screen widget and the 3D scene show every planet at the same angle.

This module imports only the standard library, on purpose: the widget runs in
a small process of its own that has `views` but not `scenes`. Anything the
widget imports has to stay free of `scenes`, or the widget would fail to load.

The orbital elements are JPL's "Approximate Positions of the Planets"
(https://ssd.jpl.nasa.gov/planets/approx_pos.html, Table 1, 1800 to 2050).
The longitudes ignore inclination and the slow drift of the orbits: well
under a degree.
"""

import math
from dataclasses import dataclass
from datetime import datetime, timezone

# The moment JPL's elements are measured from: noon on 1 January 2000.
J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)


@dataclass(frozen=True)
class Planet:
    name: str
    # JPL's elements: where the planet was at J2000, how fast it goes round,
    # where its orbit comes closest to the Sun, and how stretched the orbit is.
    mean_longitude: float  # Degrees at J2000.
    rate: float  # Degrees per century.
    perihelion: float  # Longitude of perihelion, degrees.
    eccentricity: float
    # How the widget draws it: a dot of this colour, this wide in % of the map.
    colour: str
    dot: float
    # How the 3D scene moves it: metres from the Sun, and seconds per orbit.
    # Both are made up for the demo: at true distances the inner planets would
    # sit inside the Sun's model, and Neptune would take 165 years to go round.
    # The radii match the rings in `assets/OrbitGuides.usd`.
    orbit_radius: float
    period: float


# From the Sun outwards: the order the widget's rings and legend use.
PLANETS = (
    Planet("Mercury", 252.25032350, 149472.67411175, 77.45779628, 0.20563593, "#B8B8B8", 2.6, 1.2, 24),
    Planet("Venus", 181.97909950, 58517.81538729, 131.60246718, 0.00677672, "#F5D49A", 3.6, 1.8, 36),
    Planet("Earth", 100.46457166, 35999.37244981, 102.93768193, 0.01671123, "#4FA3FF", 3.8, 2.4, 52),
    Planet("Mars", -4.55343205, 19140.30268499, -23.94362959, 0.09339410, "#FF6B4A", 3.0, 3.0, 68),
    Planet("Jupiter", 34.39644051, 3034.74612775, 14.72847983, 0.04838624, "#E8B583", 7.0, 4.0, 96),
    Planet("Saturn", 49.95424423, 1222.49362201, 92.59887831, 0.05386179, "#F2DC9B", 6.0, 5.5, 124),
    Planet("Uranus", 313.23810451, 428.48202785, 170.95427630, 0.04725744, "#9FE3E8", 4.6, 7.0, 156),
    Planet("Neptune", -55.12002969, 218.45945325, 44.96476227, 0.00859048, "#5B7BFF", 4.4, 8.3, 192),
)


def now() -> datetime:
    """The moment both pictures are drawn for."""
    return datetime.now(timezone.utc)


def longitude(planet: Planet, when: datetime) -> float:
    """The planet's heliocentric ecliptic longitude in degrees, 0 to 360.

    That is its angle around the Sun, seen from above the Sun's north pole
    and counted counterclockwise: the one number that places it on its orbit.
    """
    e = planet.eccentricity
    centuries = (when - J2000).total_seconds() / 86400 / 36525
    # Where it would be on a circle, at steady speed...
    mean_anomaly = math.radians((planet.mean_longitude + planet.rate * centuries - planet.perihelion) % 360)
    # ...corrected for the ellipse, where it speeds up near the Sun.
    eccentric = mean_anomaly + e * math.sin(mean_anomaly)
    for _ in range(8):  # Kepler's equation, by Newton's method.
        eccentric -= (eccentric - e * math.sin(eccentric) - mean_anomaly) / (1 - e * math.cos(eccentric))
    true_anomaly = 2 * math.atan2(
        math.sqrt(1 + e) * math.sin(eccentric / 2), math.sqrt(1 - e) * math.cos(eccentric / 2)
    )
    return (math.degrees(true_anomaly) + planet.perihelion) % 360
