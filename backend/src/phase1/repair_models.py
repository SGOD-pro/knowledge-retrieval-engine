"""Compatibility entry point for phase1.repair.contracts."""

import sys

from phase1.repair import contracts as _implementation

sys.modules[__name__] = _implementation
