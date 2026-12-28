"""The AR controls: a switch in the toolbar, and Reset position over the scene.

It shows the two ways `views` works. The controls are *declared* once, as a
tree of views around the scene. After that the views are *changed* in place:
the Reset button is put into and taken out of a stack, and the screen follows.
"""

import platform
from collections.abc import Callable

from scenes import Scene
from views import Alignment, Button, Edges, Font, Image, VStack, View, ZStack

from solarsystem.ar import ARPlacement


def ar_supported() -> bool:
    """Whether to offer AR: on an iPhone or iPad that can track the room.

    `platform.system()` tells the devices apart: "iOS" or "iPadOS" there,
    "Darwin" on a Mac, "visionOS" on Vision Pro. A Vision Pro needs no AR
    switch, it shows the scene in the room already. `Scene.ar_available()`
    then asks the device itself, without asking for the camera yet.
    """
    return platform.system() in ("iOS", "iPadOS") and Scene.ar_available()


def with_ar_controls(placement: ARPlacement, overview: View, before_ar: Callable[[], None]) -> View:
    """The overview or the room, an AR switch, and a Reset button while AR is on."""

    viewport = ZStack(overview)

    def toggle_ar() -> None:
        if placement.is_on:
            placement.exit()
            bottom.content.clear()
            ar_button.label = Image.system("arkit")
        else:
            before_ar()
            placement.enter()
            bottom.content.append(reset_button)
            ar_button.label = Image.system("arkit.badge.xmark")
        viewport.content[0] = placement.room if placement.is_on else overview

    ar_button = Button(Image.system("arkit"), action=toggle_ar)
    # A button outside a toolbar is a glass capsule around its label. The
    # extra padding above and below makes the capsule as tall as it is wide.
    reset_button = Button(
        Image.system("scope")
            .font(Font.TITLE2)
            .padding(6, Edges.VERTICAL),
        action=placement.place_in_front,
    ).padding(40, Edges.BOTTOM)  # Clear of the Home indicator: the scene reaches the screen's edge.
    # What goes over a view is fixed once `overlay` is applied, but a stack's
    # `content` is not: an empty stack shows nothing until the button is put in.
    bottom = VStack()

    # Each modifier returns a new view around the one before: the last goes in the window.
    return (
        viewport
            .overlay(bottom, alignment=Alignment.BOTTOM)
            .toolbar(ar_button)
    )
