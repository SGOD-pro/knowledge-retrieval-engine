"""Compatibility entry point for the Phase 2 chunking script."""

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase2.chunking.service import (
    ContextAwareChunker,
    chunk_document_dir,
    chunk_output_directory,
    main,
)

__all__ = ["ContextAwareChunker", "chunk_document_dir", "chunk_output_directory", "main"]

if __name__ == "__main__":
    main()
