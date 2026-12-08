"""Compatibility entry point for phase1.repair.structure.fragments."""

import sys

from phase1.repair.structure import fragments as _implementation

sys.modules[__name__] = _implementation
