"""Today's planet positions as a Home Screen widget, from the date alone: no network.

PyPrompt finds this module by `[tool.pyprompt] widget` in pyproject.toml and
calls its `widget()` about every 30 minutes, in a small process of its own:
it has `views` and the standard library, but no `scenes`.

Everything is drawn with a few dozen shapes and texts, no images: a widget
has little memory.
"""
from datetime import datetime

from views import Alignment, Circle, Color, Font, HStack, Spacer, Text, VStack, View
from widgets import WidgetSize

from solarsystem.orbit_map import orbit_map, sky
from solarsystem.planets import PLANETS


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


def widget(size: WidgetSize) -> View:
    """The orbit map; wider sizes add the date and a legend."""
    if size == WidgetSize.MEDIUM:
        content = HStack(
            orbit_map(1),
            VStack(heading(Font.CAPTION), Spacer(), legend(2, Font.CAPTION2), alignment=Alignment.LEADING),
            spacing=14,
        )
        scale = 1
    elif size == WidgetSize.LARGE:
        content = VStack(
            heading(Font.HEADLINE),
            orbit_map(2),
            legend(4, Font.CAPTION),
            alignment=Alignment.LEADING,
            spacing=8,
        )
        scale = 2
    elif size == WidgetSize.EXTRA_LARGE:
        content = HStack(
            orbit_map(2),
            VStack(heading(Font.TITLE3), Spacer(), legend(2, Font.SUBHEADLINE), alignment=Alignment.LEADING),
            spacing=28,
        )
        scale = 2
    else:
        content = orbit_map(1)
        scale = 1
    # The sky reaches past the widget's margins to its edges; the widget clips it.
    return content.align(Alignment.TOP_LEADING).background(sky(scale).padding(-40))
