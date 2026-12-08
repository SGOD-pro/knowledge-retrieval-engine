"""Compatibility entry point for phase1.repair.structure.prose."""

import sys

from phase1.repair.structure import prose as _implementation

sys.modules[__name__] = _implementation
