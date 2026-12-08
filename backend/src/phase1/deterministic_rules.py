"""Compatibility entry point for phase1.repair.deterministic.rules."""

import sys

from phase1.repair.deterministic import rules as _implementation

sys.modules[__name__] = _implementation
