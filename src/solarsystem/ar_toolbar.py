"""Add an AR mode control to the scene on supported iOS devices."""

import sys

from scenes import Scene
from views import Button, Image, View


def with_ar_toolbar(scene: Scene) -> View:
    if sys.platform != "ios" or not scene.ar_available():
        return scene

    def toggle_ar() -> None:
        scene.ar = not scene.ar

    return scene.toolbar(Button(Image.system("arkit"), action=toggle_ar))
