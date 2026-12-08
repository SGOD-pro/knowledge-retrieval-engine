"""Compatibility entry point for phase1.repair.vision.rendering."""

import sys

from phase1.repair.vision import rendering as _implementation

sys.modules[__name__] = _implementation
