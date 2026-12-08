"""Compatibility entry point for phase1.repair.vision.eligibility."""

import sys

from phase1.repair.vision import eligibility as _implementation

sys.modules[__name__] = _implementation
