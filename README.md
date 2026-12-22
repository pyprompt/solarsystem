# Solar System

Press **Run** in PyPrompt to see the Sun and eight textured planets. The planets move in circular orbits; their sizes, distances, and periods are exaggerated for the demo. Drag to change the viewing angle on devices that support camera gestures.

- `src/assets/SolarSystem.usda` holds the overview camera, initial planet positions, and references to the binary `.usd` assets. The starfield and orbit guides live in `SkySphere.usd` and `OrbitGuides.usd`; Jupiter, Saturn, Uranus, and Neptune each carry their own rings and ring materials.
- `src/solarsystem/solar_scene.py` loads the scene once, marks the sky sphere as the backdrop, and attaches an `Orbit` component to each planet. `OrbitSystem` updates their positions each frame; the ring bands move with their planets.
- `src/solarsystem/__main__.py` shows the scene in a window.

The assets are included, so running the demo does not need internet access. To rebuild them after editing `build_assets.py`, run this in PyPrompt:

```python
from solarsystem.build_assets import build

build()
```

The builder uses `usdkit` and downloads any missing textures from [Solar System Scope](https://www.solarsystemscope.com/textures/). The textures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Widget

Today's planet positions on the Home Screen, seen from above: a glowing Sun, eight orbits and each planet where it is now, on a night sky. Jupiter and Saturn are the largest dots, and Saturn wears its ring. Medium and larger widgets add the date and a legend of the planets' colours.

1. Run the project once.
2. Leave PyPrompt, long-press the Home Screen, add the PyPrompt widget and choose Solar System.

`src/solar_widget.py` works the positions out from the date alone, with JPL's [approximate orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html), so it needs no network. The orbits are evenly spaced and the planet sizes only relative, not to scale. It draws with a few dozen `views` shapes and texts, no images, to keep the widget's memory low.

`widget(size)` gets the widget's size from PyPrompt 2.5.2, which also offers large and, on iPad and Mac, extra large widgets. PyPrompt 2.5.1 calls `widget()` without one and offers small and medium; there medium shows the small map.

## TestFlight

`.github/workflows/testflight.yml` builds this demo as its own iOS app with `pyprompt build` and uploads it to internal TestFlight. It needs only an App Store Connect team key as three environment secrets; it makes its own signing certificate through the API, keeps it encrypted on the `signing` branch and makes a profile per run.
