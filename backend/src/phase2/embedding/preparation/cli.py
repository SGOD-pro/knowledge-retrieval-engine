"""Validate and atomically write an offline embedding manifest."""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile

from phase2.contracts import EmbeddingManifest
from phase2.embedding.preparation.builder import (
    DEFAULT_BUDGET,
    encode_manifest,
    load_embedding_inputs,
)
from pydantic import TypeAdapter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chunked_json", type=Path)
    parser.add_argument("--max-input-tokens", type=int, default=DEFAULT_BUDGET)
    args = parser.parse_args()
    manifest = load_embedding_inputs(args.chunked_json, max_input_tokens=args.max_input_tokens)
    TypeAdapter(EmbeddingManifest).validate_python(manifest, strict=True)
    destination = args.chunked_json.with_name("embedding_inputs.json")
    with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(encode_manifest(manifest))
            output.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
