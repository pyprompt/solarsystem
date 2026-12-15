from views import Window

# Debug (pyprompt/PyPrompt#478): the simplest AR scene instead of the solar system.
from solarsystem.ar_debug import content

Window(content, title="AR debug").show()
print("[ar] showed the window")
