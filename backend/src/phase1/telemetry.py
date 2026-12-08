"""Compatibility entry point for phase1.audit.telemetry."""

import sys

from phase1.audit import telemetry as _implementation

sys.modules[__name__] = _implementation
