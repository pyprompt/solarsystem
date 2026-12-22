# Solar System

A PyPrompt demo to read as much as to run: the Sun and eight textured planets in 3D, each starting where it is today and orbiting from there.

- **Everywhere**: drag to look around. On Vision Pro the solar system stands in a volume.
- **iPhone and iPad**: the AR button in the toolbar puts the solar system in your room, without its starry sky. The round button at the bottom resets its position: it brings it back in front of the camera.

The sizes, distances and speeds are made up so everything fits in one view. The angles are real.

## Run it

Open the project in PyPrompt 2.5.1 or later and press **Run**. The models and textures are included, so it needs no network.

## Project map

| File | What it holds |
| --- | --- |
| [`pyproject.toml`](pyproject.toml) | The app's name, icon and platforms. |
| [`src/solarsystem/__main__.py`](src/solarsystem/__main__.py) | Where Run starts: builds the scene, shows the window. |
| [`src/solarsystem/planets.py`](src/solarsystem/planets.py) | The planets' data and today's positions. |
| [`src/solarsystem/scene.py`](src/solarsystem/scene.py) | Loads the models, marks the sky, gives each planet an orbit. |
| [`src/solarsystem/orbits.py`](src/solarsystem/orbits.py) | The `Orbit` component and the `OrbitSystem` that moves the planets. |
| [`src/solarsystem/ar.py`](src/solarsystem/ar.py) | Into AR and back: size and place. |
| [`src/solarsystem/toolbar.py`](src/solarsystem/toolbar.py) | The AR button in the toolbar and the Reset position button over the scene. |
| [`src/assets/SolarSystem.usda`](src/assets/SolarSystem.usda) | The 3D layout, as text: sky, Sun and planets. |

Each file starts with a comment on what it's for. A good reading order is the one below.

## How it works

### 1. Startup

Run executes `solarsystem/__main__.py`. It builds the scene, adds the AR controls where AR works, and shows a window.

```mermaid
flowchart TD
    A["Run"] --> B["__main__.py"]
    B --> C["build_scene()"]
    C --> D{"iPhone or iPad with AR?"}
    D -- "yes" --> E["Add AR controls"]
    D -- "no" --> F["Scene as it is"]
    E --> G["Window.show()"]
    F --> G
```

A `Scene` is both a 3D world and a view, so it goes straight into a `Window`. `Volume()` makes that a 3D window on Vision Pro and changes nothing elsewhere.

### 2. Building the scene

The models are data. [`SolarSystem.usda`](src/assets/SolarSystem.usda) is a text file that places the sky, the Sun and the planets, and points at one `.usd` file for each. [`scene.py`](src/solarsystem/scene.py) loads it as one entity and adds behaviour by name.

```mermaid
flowchart TD
    A["SolarSystem.usda"] --> B["Entity: SolarSystem"]
    B --> C["Scene"]
    C --> D["SkySphere gets BackdropComponent"]
    C --> E["Each planet gets Orbit"]
    P["planets.py: today's longitude"] --> E
    E --> F["OrbitSystem.register()"]
```

- The sky is marked as a **backdrop**: surroundings, not content. The view leaves it out when it measures the content to frame it, so its camera starts inside the sky, and the scene hides it in AR.
- Each planet gets an **`Orbit`** with its radius, its speed, and today's angle from [`planets.py`](src/solarsystem/planets.py).

### 3. Every frame

`scenes` is an entity-component-system. Entities are things, components are data on them, and systems are code that runs each frame. A planet doesn't move itself: it carries an `Orbit`, and one `OrbitSystem` moves everything that has one.

```mermaid
sequenceDiagram
    participant S as Scene
    participant O as OrbitSystem
    participant P as Planet entity
    loop every frame
        S->>O: update(context)
        O->>S: query(Orbit)
        S-->>O: planets
        O->>P: advance angle by time
        O->>P: set translation
    end
```

The angle advances by `context.delta_time`, the seconds since the last frame, so the speed doesn't depend on the frame rate. See [`orbits.py`](src/solarsystem/orbits.py).

### 4. Where the planets are today

[`planets.py`](src/solarsystem/planets.py) holds the planets' names and orbits, and `longitude()`, which works out a planet's angle around the Sun for a date from JPL's [approximate orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html). The angle counts counterclockwise, seen from above.

### 5. The AR controls

[`toolbar.py`](src/solarsystem/toolbar.py) declares the controls once, around the scene: the AR button with `toolbar`, and an empty stack at the bottom with `overlay`. Then it changes them in place: the round Reset position button is put into that stack when AR turns on and taken out when it turns off. [`ar.py`](src/solarsystem/ar.py) does the moving.

```mermaid
flowchart TD
    A["3D overview"] -- "AR button" --> B["enter()"]
    B --> C["Shrink, place ahead of room origin"]
    C --> E["scene.ar = True"]
    E --> F["In the room"]
    F -- "Reset position" --> D["place_in_front()"]
    D --> K["Sun to the marker on the phone"]
    K --> F
    F -- "AR button" --> G["exit()"]
    G --> H["Full size, at the origin"]
    H --> I["scene.ar = False"]
    I --> A
```

- **`scene.ar = True`** draws the scene over the camera's picture, in the room's coordinates (1 unit is 1 m), and hides backdrops: the sky makes way for the room.
- **Size and place.** The model is 17 m across. In AR it's shrunk to 5% (about 83 cm) and put 1 m in front of the camera, 25 cm lower.
- **In front of the camera.** The room's coordinates start where the device is when AR starts, so a fixed place ahead of the origin puts the solar system in front of you at first. For Reset position, an empty entity rides on the phone with `AnchorComponent.head()`, and a child of it marks a spot 1 m ahead and 25 cm lower. Reset moves the solar system to where that marker is now (`bounds().center`, its place in the scene). The solar system itself is never anchored to the phone, or it would be carried around with it.
- **No scene camera.** The scene has no camera of its own, in the USD file or in Python. A scene that has one keeps drawing from it in AR, and the planets stick to the screen; taking it out or disabling it while AR is on doesn't help. So outside AR the view frames the scene with its own camera, level with the Sun; drag to look down on the orbits.

## Things to try

- Change a `period` in [`planets.py`](src/solarsystem/planets.py) and run again.
- Give the Sun a spin: write a `Spin` component and a system for it, next to `Orbit`.
- Change `AR_SCALE` or `AHEAD` in [`ar.py`](src/solarsystem/ar.py) for a solar system that fills the room.

## Credits

The planet textures are from [Solar System Scope](https://www.solarsystemscope.com/textures/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
