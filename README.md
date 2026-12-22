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

## TestFlight

`.github/workflows/testflight.yml` builds this demo as its own iOS app with `pyprompt build` and uploads it to internal TestFlight. It needs only an App Store Connect team key as three environment secrets; each run makes and removes its own signing certificate and profile through the API.
