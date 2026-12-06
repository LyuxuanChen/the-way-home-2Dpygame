"""Launch The Way Home: animated prologue through all built chapters. See README.md."""

import os
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

from game.app import main

if __name__ == "__main__":
    main()
