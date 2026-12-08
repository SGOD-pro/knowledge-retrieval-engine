"""Compatibility entry point for phase1.repair.structure.positioned_tables."""

import sys

from phase1.repair.structure import positioned_tables as _implementation

sys.modules[__name__] = _implementation
