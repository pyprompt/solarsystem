"""The watch's window: the widget's flat map, with planets that move as in the 3D scene."""

import asyncio
import time

from views import Alignment

from solarsystem.orbit_map import RINGS, orbit_map, place, planet_dots, sky
from solarsystem.planets import PLANETS, longitude, now

dots = planet_dots(1)


async def move_planets() -> None:
    """From today's positions, at the 3D scene's made-up speeds."""
    today, start = now(), time.monotonic()
    while True:
        # By the time gone by, not by a fixed step: a slow frame doesn't slow the planets.
        elapsed = time.monotonic() - start
        for ring, planet, dot in zip(RINGS, PLANETS, dots):
            dot.x, dot.y = place(ring, longitude(planet, today) + 360 * elapsed / planet.period)
        await asyncio.sleep(1 / 20)  # Smooth enough, and easy on the battery.


# The padding makes the square map low enough to fit under the clock. The
# background comes last, so that it fills the window.
content = (orbit_map(1, dots).padding(10, "horizontal").align(Alignment.CENTER)
           .on_appear(move_planets).background(sky(1).padding(-40)))
