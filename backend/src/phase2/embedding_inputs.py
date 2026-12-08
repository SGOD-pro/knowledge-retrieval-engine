"""Compatibility entry point for phase2.embedding.preparation.builder."""

import sys

from phase2.embedding.preparation import builder as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
