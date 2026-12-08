"""Compatibility entry point for phase1.repair.structure.figures."""

import sys

from phase1.repair.structure import figures as _implementation

sys.modules[__name__] = _implementation
