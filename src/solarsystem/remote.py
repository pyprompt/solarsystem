"""The Apple TV remote: left and right go from planet to planet, down goes back.

It has nothing to tap with, so it takes the keys `inputs` gives a script: a
press of an arrow or a swipe is an arrow key, and Select is Return. Back needs
no code, as the system closes the sheet and then the project with it.
"""

import inputs
from inputs import Key
from views import Alignment, Color, Edges, Font, HStack, Text, View

from solarsystem.close_up import CloseUp
from solarsystem.planets import PLANETS
from solarsystem.scene import require_entity


class Remote:
    """Takes the close-up from planet to planet, and says at the bottom where it is."""

    def __init__(self, close_up: CloseUp) -> None:
        self.close_up = close_up
        self.planets = [require_entity(close_up.scene, planet.name) for planet in PLANETS]
        # The planet in view, as its place in `planets`. None is the overview.
        self.place: int | None = None
        self.caption = HStack(spacing=24)
        self.show_caption()
        inputs.on_key_down(Key.LEFT, lambda: self.step(-1))
        inputs.on_key_down(Key.RIGHT, lambda: self.step(1))
        inputs.on_key_down(Key.DOWN, lambda: self.go_to(None))
        inputs.on_key_down(Key.RETURN, close_up.show_details)

    def view(self) -> View:
        return self.close_up.scene.overlay(self.caption.padding(40, Edges.BOTTOM), alignment=Alignment.BOTTOM)

    def step(self, by: int) -> None:
        """To the next planet or the one before, and from the last on to the first."""
        if self.place is None:
            self.go_to(0 if by > 0 else len(self.planets) - 1)
        else:
            self.go_to((self.place + by) % len(self.planets))

    def go_to(self, place: int | None) -> None:
        # The keys also come while the sheet is open, and would change the planet behind it.
        if self.close_up.details.is_open or place == self.place:
            return
        self.place = place
        if place is None:
            self.close_up.show_overview()
        else:
            self.close_up.fly_to(self.planets[place])
        self.show_caption()

    def show_caption(self) -> None:
        if self.place is None:
            name, hint = "Solar System", "Left or right to visit the planets"
        else:
            name, hint = self.planets[self.place].name, "Press for details · Down for the overview"
        self.caption.content.clear()
        # White on any TV: in the light appearance, text is black, and so is space.
        self.caption.content.append(Text(name).font(Font.TITLE2).foreground(Color.WHITE))
        self.caption.content.append(Text(hint).foreground("#FFFFFFB0"))
