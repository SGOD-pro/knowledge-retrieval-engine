"""Compatibility entry point for phase2.embedding.preparation.serializers.evidence."""

import sys

from phase2.embedding.preparation.serializers import evidence as _implementation

sys.modules[__name__] = _implementation
