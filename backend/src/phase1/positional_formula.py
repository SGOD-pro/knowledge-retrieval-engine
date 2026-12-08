"""Compatibility entry point for phase1.repair.structure.formulas."""

import sys

from phase1.repair.structure import formulas as _implementation

sys.modules[__name__] = _implementation
