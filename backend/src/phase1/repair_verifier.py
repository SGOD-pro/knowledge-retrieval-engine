"""Compatibility entry point for phase1.repair.verification."""

import sys

from phase1.repair import verification as _implementation

sys.modules[__name__] = _implementation
