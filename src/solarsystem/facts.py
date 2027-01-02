"""What there is to know about each planet: the table behind the info button.

The numbers are from NASA's Planetary Fact Sheet
(https://nssdc.gsfc.nasa.gov/planetary/factsheet/), with days and years turned
into the unit that's easiest to picture. New moons are still being found, so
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
        "A day here, from one noon to the next, lasts two of its years.",
        "4,879 km", "57.9 million km", "176 Earth days", "88 Earth days", "None", "167 °C",
    ),
    "Venus": Facts(
        "It spins backwards, so the Sun rises in the west.",
        "12,104 km", "108.2 million km", "117 Earth days", "225 Earth days", "None", "464 °C",
    ),
    "Earth": Facts(
        "The only place we know of where anything lives.",
        "12,756 km", "149.6 million km", "24 hours", "365.2 days", "1", "15 °C",
    ),
    "Mars": Facts(
        "Its volcano Olympus Mons is more than twice as high as Mount Everest.",
        "6,792 km", "228 million km", "24.7 hours", "687 Earth days", "2", "-65 °C",
    ),
    "Jupiter": Facts(
        "Its Great Red Spot is a storm wider than the Earth.",
        "142,984 km", "778.5 million km", "9.9 hours", "11.9 Earth years", "115", "-110 °C",
    ),
    "Saturn": Facts(
        "It's less dense than water: in a big enough bath, it would float.",
        "120,536 km", "1,432 million km", "10.7 hours", "29.4 Earth years", "293", "-140 °C",
    ),
    "Uranus": Facts(
        "It lies on its side, and rolls around the Sun like a ball.",
        "51,118 km", "2,867 million km", "17.2 hours", "83.7 Earth years", "29", "-195 °C",
    ),
    "Neptune": Facts(
        "It was found with mathematics: its pull on Uranus gave it away.",
        "49,528 km", "4,515 million km", "16.1 hours", "163.7 Earth years", "16", "-200 °C",
    ),
}
