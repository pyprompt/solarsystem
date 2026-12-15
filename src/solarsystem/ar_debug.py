"""Debug (pyprompt/PyPrompt#478): the simplest AR scene, a red box on a grey plane, with AR on and off."""

import sys

from scenes import Entity, Scene, SceneContext, System, Vector2, Vector3
from views import Button, Text

print(f"[ar] platform: {sys.platform}, Scene.ar_available(): {Scene.ar_available()}")

# 20 cm red box on a 1 m grey plane, both at the stage's origin.
box = Entity.box(Vector3(0.2, 0.2, 0.2), color="red")
box.name = "Box"
box.transform.translation = Vector3(0, 0.1, 0)
plane = Entity.plane(Vector2(1, 1), color="gray")
plane.name = "Plane"
# AR's origin is where the phone was when the camera started: the stage
# sits 1 m in front of it and 0.5 m down, so it's in view, not around the phone.
stage = Entity(name="Stage")
stage.transform.translation = Vector3(0, -0.5, -1)
stage.add(plane)
stage.add(box)
print("[ar] made the box and the plane")

scene = Scene(stage, ar=True)
print(f"[ar] made the scene: scene.ar = {scene.ar}")

status = Text("")


def update_status(when: str) -> None:
    status.text = (
        f"ar_available(): {Scene.ar_available()}   scene.ar: {scene.ar}   "
        f"platform: {sys.platform}"
    )
    print(f"[ar] {when}: scene.ar = {scene.ar}, ar_available() = {Scene.ar_available()}")


def set_ar(on: bool) -> None:
    print(f"[ar] tapped AR {'on' if on else 'off'}")
    scene.ar = on
    update_status(f"after setting scene.ar = {on}")


ar_on = Button("AR on", action=lambda: set_ar(True))
ar_off = Button("AR off", action=lambda: set_ar(False))


class Heartbeat(System):
    """Prints every 5 s while the scene renders, with the box's place, in the stage."""

    def __init__(self) -> None:
        self.elapsed = 0.0

    def update(self, context: SceneContext) -> None:
        self.elapsed += context.delta_time
        if self.elapsed >= 5:
            self.elapsed = 0
            print(f"[ar] still rendering: scene.ar = {scene.ar}, box at {box.transform.translation}")


Heartbeat.register()
update_status("before showing")
# The scene alone fills the window, as the solar system does; the status is drawn over it.
content = scene.overlay(
    status.padding().background("white").foreground("black").padding(), alignment="bottom"
).toolbar(ar_on, ar_off)
