"""Compatibility entry point for phase1.audit.pages."""

import sys

from phase1.audit import pages as _implementation

sys.modules[__name__] = _implementation
