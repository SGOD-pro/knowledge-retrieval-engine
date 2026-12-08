"""Compatibility entry point for phase1.repair.provider_responses."""

import sys

from phase1.repair import provider_responses as _implementation

sys.modules[__name__] = _implementation
