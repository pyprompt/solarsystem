from views import Immersive, Window

from solarsystem.ar_toolbar import with_ar_toolbar
from solarsystem.solar_scene import scene

Window(with_ar_toolbar(scene), presentation=Immersive()).show()
