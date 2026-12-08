"""Compatibility entry point for phase1.repair.structure.layout."""

import sys

from phase1.repair.structure import layout as _implementation

sys.modules[__name__] = _implementation
