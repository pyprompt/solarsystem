# Solar System

A PyPrompt demo to read as much as to run: the Sun and eight textured planets in 3D, each starting where it is today and orbiting from there.

- **iPhone, iPad and Mac**: drag to look around. Tap a planet to fly to it and look around it; Overview takes you back, and the info button opens a sheet with facts about the planet.
- **Apple TV**: left and right on the remote fly from planet to planet, and down goes back to the overview. A press opens the facts about the planet.
- **Vision Pro**: the solar system stands in a volume. Its Immersive button puts you inside it, at full size under the stars, and the Digital Crown brings the volume back.
- **iPhone and iPad**: the AR button in the toolbar puts the solar system in your room, without its starry sky. The round button at the bottom resets its position: it brings it back in front of the camera.
- **Apple Watch**: the planets move around the Sun on a flat map, as there are no 3D scenes on the watch.
- **Home Screen**: a widget with today's planet positions, on the same map and from the same data as the 3D scene.

The sizes, distances and speeds are made up so everything fits in one view. The angles are real.

## Run it

Open the project in PyPrompt 2.6 or later and press **Run**. The models and textures are included, so it needs no network.

For the widget, run the project once, then long-press the Home Screen, add the PyPrompt widget and choose Solar System.

## Project map

| File | What it holds |
| --- | --- |
| [`pyproject.toml`](pyproject.toml) | The app's name, icon and platforms, and which module is the widget. |
| [`src/solarsystem/__main__.py`](src/solarsystem/__main__.py) | Where Run starts: builds the scene, or the map on Apple Watch, and shows the window. |
| [`src/solarsystem/planets.py`](src/solarsystem/planets.py) | The planets' data and today's positions. Shared with the widget. |
| [`src/solarsystem/orbit_map.py`](src/solarsystem/orbit_map.py) | The flat map and its night sky. Shared by the widget and Apple Watch. |
| [`src/solarsystem/watch.py`](src/solarsystem/watch.py) | The map on Apple Watch, and what moves its planets. |
| [`src/solarsystem/scene.py`](src/solarsystem/scene.py) | Loads the models, marks the sky, gives each planet an orbit. |
| [`src/solarsystem/orbits.py`](src/solarsystem/orbits.py) | The `Orbit` component and the `OrbitSystem` that moves the planets. |
| [`src/solarsystem/close_up.py`](src/solarsystem/close_up.py) | Pick a planet: the camera flies to it and stays with it, and back. |
| [`src/solarsystem/remote.py`](src/solarsystem/remote.py) | The Apple TV remote: from planet to planet with left and right. |
| [`src/solarsystem/details.py`](src/solarsystem/details.py) | The sheet with a planet's details. |
| [`src/solarsystem/facts.py`](src/solarsystem/facts.py) | The facts in that sheet, from NASA. |
| [`src/solarsystem/ar.py`](src/solarsystem/ar.py) | Into AR and back: size and place. |
| [`src/solarsystem/immersive.py`](src/solarsystem/immersive.py) | The volume on Vision Pro, and into the immersive scene and back. |
| [`src/solarsystem/toolbar.py`](src/solarsystem/toolbar.py) | The AR button in the toolbar and the Reset position button over the scene. |
| [`src/solar_widget.py`](src/solar_widget.py) | The Home Screen widget: the map, the date and a legend for each size. |
| [`src/assets/SolarSystem.usda`](src/assets/SolarSystem.usda) | The 3D layout, as text: sky, Sun and planets. |

Each file starts with a comment on what it's for. A good reading order is the one below.

## How it works

### 1. Startup

Run executes `solarsystem/__main__.py`. It builds the scene, adds the AR controls where AR works, and shows a window. On Vision Pro [`immersive.py`](src/solarsystem/immersive.py) shows it in a volume, and on Apple Watch the flat map from [`watch.py`](src/solarsystem/watch.py) comes instead.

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

A `Scene` is both a 3D world and a view, so it goes straight into a `Window`.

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

Flying to a planet uses the same idea. `scene.camera_control` turns the camera around the middle of the scene, so [`close_up.py`](src/solarsystem/close_up.py) doesn't move the camera along with the planet: a `FocusSystem` moves the whole solar system, so that the planet stays in the middle. The camera only comes nearer, and a drag turns it around the planet.

### 4. One table, two pictures

The widget and the 3D scene share [`planets.py`](src/solarsystem/planets.py): the planets' names, colours and orbits, and `longitude()`, which works out a planet's angle around the Sun for a date from JPL's [approximate orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html). So a planet is at the same angle in both, counted counterclockwise from the right, seen from above.

```mermaid
flowchart TD
    A["planets.py"] --> B["PLANETS"]
    A --> C["longitude(planet, date)"]
    B --> D["orbit_map.py"]
    C --> D
    B --> E["scene.py"]
    C --> E
    D --> F["Flat map: x, y"]
    E --> G["3D orbit: x, z"]
```

`planets.py` imports only the standard library. That's a rule, not an accident: the widget runs in a process without `scenes`, so nothing it imports may import `scenes`.

### 5. The AR controls

[`toolbar.py`](src/solarsystem/toolbar.py) declares the controls once, around the scene: the AR button with `toolbar`, and an empty stack at the bottom with `overlay`. Then it changes them in place: the round Reset position button is put into that stack when AR turns on and taken out when it turns off. [`ar.py`](src/solarsystem/ar.py) does the moving.

```mermaid
flowchart TD
    A["3D overview"] -- "AR button" --> B["enter()"]
    B --> C["Remove overview camera; move and shrink model in room scene"]
    C --> E["room.ar = True"]
    E --> F["Show the room scene"]
    F -- "Reset position" --> D["place_in_front()"]
    D --> K["Sun to the marker on the phone"]
    K --> F
    F -- "AR button" --> G["exit()"]
    G --> I["room.ar = False"]
    I --> H["Move full-size model back to overview"]
    H --> J["Reset and restore overview camera"]
    J --> A
```

- **`scene.ar = True`** draws the scene over the camera's picture, in the room's coordinates (1 unit is 1 m), and hides backdrops: the sky makes way for the room.
- **Size and place.** The model is 17 m across. In AR it's shrunk to 5% (about 83 cm) and put 1 m in front of the camera, 25 cm lower.
- **In front of the camera.** The room's coordinates start where the device is when AR starts, so a fixed place ahead of the origin puts the solar system in front of you at first. For Reset position, an empty entity rides on the phone with `AnchorComponent.head()`, and a child of it marks a spot 1 m ahead and 25 cm lower. Reset moves the solar system to where that marker is now (`bounds().center`, its place in the scene). The solar system itself is never anchored to the phone, or it would be carried around with it.
- **Overview camera.** The regular 3D window starts with a camera looking down on the orbits from 20° above their plane. AR uses a separate scene and the device camera. Exiting AR resets the overview camera to its starting angle and distance before showing it again.

### 6. Into the scene on Vision Pro

A window's `presentation` says how it stands on Vision Pro: `Volume()` is a 3D window, `Immersive()` is the space around you. [`immersive.py`](src/solarsystem/immersive.py) has one of each, with the same scene.

```mermaid
flowchart TD
    A["Volume, 1.4 m wide"] -- "Immersive button" --> B["enter()"]
    B --> C["Sun ahead of you, full size, orbits below your eyes"]
    C -- "Digital Crown" --> D["on_close: leave()"]
    D --> E["Back at the origin"]
    E --> A
```

- **One scene, two windows.** A scene is only ever in one place: the window that shows it last has it. Nothing is loaded twice.
- **Size.** A volume shrinks its scene to fit, and centers it; `transform(y=...)` moves the view down, so the flat orbits stand just above the base. The immersive scene keeps its size, so the planets have their full size there.
- **`on_close`** runs however the immersive scene closes, so the Digital Crown brings the volume back without a button in the room.

### 7. The widget

`[tool.pyprompt] widget = "solar_widget"` names the module. PyPrompt copies the project to the widget, which imports the module in its own small Python and calls `widget()` about every 30 minutes.

```mermaid
sequenceDiagram
    participant H as Home Screen
    participant W as PyPrompt widget
    participant M as solar_widget.py
    participant P as planets.py
    H->>W: time to refresh
    W->>M: widget()
    M->>P: longitude(planet, now)
    P-->>M: degrees
    M-->>W: a views view
    W-->>H: drawn once
```

[`orbit_map.py`](src/solarsystem/orbit_map.py) draws a glowing Sun, eight evenly spaced orbits and each planet where it is now, on a night sky, for the widget and Apple Watch, with a few dozen `views` shapes and no images, to keep the widget's memory low. Jupiter and Saturn are the largest dots, and Saturn wears its ring.

`widget(size)` gets the widget's size: small shows the map alone, medium, large and, on iPad and Mac, extra large add the date and a legend.

## Things to try

- Change a `period` in [`planets.py`](src/solarsystem/planets.py) and run again.
- Give the Sun a spin: write a `Spin` component and a system for it, next to `Orbit`.
- Change `AR_SCALE` or `AHEAD` in [`ar.py`](src/solarsystem/ar.py) for a solar system that fills the room.

## Credits

The planet textures are from [Solar System Scope](https://www.solarsystemscope.com/textures/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
