# Solar System

Press **Run** in PyPrompt to see the Sun and eight textured planets. The planets move in circular orbits; their sizes, distances, and periods are exaggerated for the demo. Drag to change the viewing angle on devices that support camera gestures.

- `src/assets/SolarSystem.usda` composes the full scene: eight orbit guides, rings around Jupiter, Saturn, Uranus, and Neptune, and references to the textured `.usd` globes.
- `src/solarsystem/solar_scene.py` loads that scene once with `Entity(path=...)` and attaches an `Orbit` component to each named planet. `OrbitSystem` updates their positions each frame; the ring bands move with their planets.
- `src/solarsystem/__main__.py` shows the scene in a window.

The assets are included, so running the demo does not need internet access. To rebuild them after editing `build_assets.py`, run this in PyPrompt:

```python
from solarsystem.build_assets import build

build()
```

The builder uses `usdkit` and downloads any missing textures from [Solar System Scope](https://www.solarsystemscope.com/textures/). The textures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
