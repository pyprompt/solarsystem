"""What there is to know about each planet: the table behind the info button.

The numbers are from NASA's Planetary Fact Sheet
(https://nssdc.gsfc.nasa.gov/planetary/factsheet/), with days and years turned
into the unit that's easiest to picture. A year is once around the Sun, which
the sheet calls the sidereal orbit period. New moons are still being found, so
their numbers are from NASA's pages about each planet's moons
(https://science.nasa.gov/solar-system/moons/), as of August 2026.

The facts are text, ready to show: nothing calculates with them. The numbers
that place the planets are in `planets.py`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Facts:
    story: str  # One sentence that's fun to know.
    diameter: str  # At the equator.
    distance: str  # From the Sun, on average.
    day: str  # From one noon to the next.
    year: str  # Once around the Sun.
    moons: str
    temperature: str  # On average. The giants have no ground: where the air presses as on Earth.


FACTS = {
    "Mercury": Facts(
        story="A day here, from one noon to the next, lasts two of its years.",
        diameter="4,879 km", distance="57.9 million km",
        day="176 Earth days", year="88 Earth days",
        moons="None", temperature="167 °C",
    ),
    "Venus": Facts(
        story="It spins backwards, so the Sun rises in the west.",
        diameter="12,104 km", distance="108.2 million km",
        day="117 Earth days", year="225 Earth days",
        moons="None", temperature="464 °C",
    ),
    "Earth": Facts(
        story="The only place we know of where anything lives.",
        diameter="12,756 km", distance="149.6 million km",
        day="24 hours", year="365.3 days",
        moons="1", temperature="15 °C",
    ),
    "Mars": Facts(
        story="Its volcano Olympus Mons is more than twice as high as Mount Everest.",
        diameter="6,792 km", distance="228 million km",
        day="24.7 hours", year="687 Earth days",
        moons="2", temperature="-65 °C",
    ),
    "Jupiter": Facts(
        story="Its Great Red Spot is a storm wider than the Earth.",
        diameter="142,984 km", distance="778.5 million km",
        day="9.9 hours", year="11.9 Earth years",
        moons="115", temperature="-110 °C",
    ),
    "Saturn": Facts(
        story="It's less dense than water: in a big enough bath, it would float.",
        diameter="120,536 km", distance="1,432 million km",
        day="10.7 hours", year="29.4 Earth years",
        moons="293", temperature="-140 °C",
    ),
    "Uranus": Facts(
        story="It lies on its side, and rolls around the Sun like a ball.",
        diameter="51,118 km", distance="2,867 million km",
        day="17.2 hours", year="84 Earth years",
        moons="29", temperature="-195 °C",
    ),
    "Neptune": Facts(
        story="It was found with mathematics: its pull on Uranus gave it away.",
        diameter="49,528 km", distance="4,515 million km",
        day="16.1 hours", year="164.8 Earth years",
        moons="16", temperature="-200 °C",
    ),
}
