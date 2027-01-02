"""The sheet with a planet's details, which the info button opens.

There's one sheet for all planets. Its views are declared once, with no text
in them, and `show` fills in the planet's: the same idea as in `toolbar.py`.
"""

import platform

from views import Form, HStack, Section, Spacer, Text, Window

from solarsystem.facts import FACTS


class DetailsSheet:
    """One sentence and a few facts about a planet."""

    def __init__(self) -> None:
        self.story = Text("")
        self.diameter = Text("")
        self.distance = Text("")
        self.day = Text("")
        self.year = Text("")
        self.moons = Text("")
        self.temperature = Text("")
        content = Form(
            Section(self.story),
            Section(
                HStack("Diameter", Spacer(), self.diameter),
                HStack("Distance from the Sun", Spacer(), self.distance),
                HStack("Length of a day", Spacer(), self.day),
                HStack("Length of a year", Spacer(), self.year),
                HStack("Moons", Spacer(), self.moons),
                HStack("Average temperature", Spacer(), self.temperature),
            ),
        )
        # It brings its own way to close: a button on iPhone and iPad, the
        # window's on a Mac, and Back on the Apple TV remote.
        self.window = Window(content, sheet=True, on_close=self.closed)
        self.is_open = False

    def show(self, planet: str) -> None:
        facts = FACTS[planet]
        self.window.title = planet
        self.story.text = facts.story
        self.diameter.text = facts.diameter
        self.distance.text = facts.distance
        self.day.text = facts.day
        self.year.text = facts.year
        self.moons.text = facts.moons
        self.temperature.text = facts.temperature
        # A second press while it's open would show a second sheet. On a Mac it's
        # a window, which `show` brings to the front.
        if not self.is_open or platform.system() == "Darwin":
            self.is_open = True
            self.window.show()

    def closed(self) -> None:
        self.is_open = False
