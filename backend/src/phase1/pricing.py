"""Compatibility entry point for phase1.audit.pricing."""

import sys

from phase1.audit import pricing as _implementation

sys.modules[__name__] = _implementation
