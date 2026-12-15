from scenes import Entity
from scenes.components import BackdropComponent
from views import Button, Image, Volume, Window

from solarsystem.solar_scene import scene

# Debug (pyprompt/PyPrompt#478): AR and the backdrops (the sky sphere) on and off.
# The box test is in solarsystem.ar_debug, unused.


def backdrops(entities: list[Entity]) -> list[Entity]:
    """The entities with a BackdropComponent, not looking inside one."""
    found = []
    for entity in entities:
        if BackdropComponent in entity.components:
            found.append(entity)
        else:
            found += backdrops(entity.children)
    return found


def toggle_ar() -> None:
    scene.ar = not scene.ar
    print(f"[ar] scene.ar = {scene.ar}")


backdrops_on = True


def toggle_backdrops() -> None:
    global backdrops_on
    backdrops_on = not backdrops_on
    found = backdrops(scene.entities)
    for entity in found:
        entity.is_enabled = backdrops_on
    print(f"[ar] backdrops {'on' if backdrops_on else 'off'}: {len(found)} changed, scene.ar = {scene.ar}")


content = scene.toolbar(
    Button(Image.system("arkit"), action=toggle_ar),
    Button(Image.system("sparkles"), action=toggle_backdrops),
)
Window(content, presentation=Volume()).show()
