"""Qualify the Workspace Knowledge Map with local artifacts and cached vectors."""

import argparse
import json
import math
import resource
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter

from docx import Document
from openpyxl import Workbook

from main import _publish_artifacts
from phase1.datasets import extract_dataset
from phase1.extraction.office import _extract_docx
from phase1.publication import publication_version
from phase2.datasets import DatasetRegistry, JsonlDatasetProvider, index_registered_dataset_lexical
from phase2.embedding.cache import EmbeddingCache
from phase2.embedding.preparation.builder import encode_manifest, load_embedding_inputs
from phase2.indexing.lexical_service import index_document_lexical
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.service import index_document
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map.builder import build_dataset_map, build_document_map
from phase2.knowledge_map.contracts import VerifiedRelationship
from phase2.knowledge_map.store import KnowledgeMapStore

_REPO = Path(__file__).resolve().parents[2]
_CORPUS = _REPO / "backend" / "output"
_TABLES = _REPO / "data" / "non_pdf_formats"
_TABULAR = {".csv", ".xls", ".xlsx"}
_ARCHIVE_WS = "qualification"
_FRESH_WS = "fresh-mixed-workspace"
_SECRET = "internal_station_owner"
_WORKBOOK_REFERENCE = "See coastal-readings.xlsx, sheet Readings, for the corresponding samples."


def _ms(start):
    return (perf_counter() - start) * 1000


def _round(value):
    return round(value, 3)


def _percentile(values, fraction):
    return _round(sorted(values)[math.ceil(len(values) * fraction) - 1])


def _dataset_setup(source, *, workspace_id, registration, root, lexical, schema_authorized, header_policy="auto"):
    artifact = extract_dataset(
        source, root, workspace_id=workspace_id, document_id=source.stem,
        schema_authorized=schema_authorized, header_policy=header_policy,
    )
    current = registration.register(
        artifact.directory, workspace_id=workspace_id, document_id=artifact.manifest.document_id,
        source_version=artifact.manifest.source_version,
    )
    result = index_registered_dataset_lexical(current, store=lexical, registry=registration)
    return current.dataset_id, result, (artifact.directory / "dataset.json").stat().st_size


def _canonical_docx(source, directory, *, nested, updated=False):
    doc = Document()
    doc.add_paragraph("This field note describes observations collected independently.")
    if nested:
        doc.add_heading("Coastal sampling", level=1)
        doc.add_heading("Salinity transect", level=2)
        doc.add_paragraph("Bottle samples were labeled in order along the coast.")
        if not updated:
            doc.add_paragraph(_WORKBOOK_REFERENCE)
        doc.add_heading("Updated method" if updated else "Instrument checks", level=3)
        doc.add_paragraph("Each probe was checked at the start and end of the survey.")
    else:
        doc.add_paragraph("The community orchestra meets every Thursday to practice.")
    source.parent.mkdir(parents=True, exist_ok=True)
    doc.save(source)

    raw = source.read_bytes()
    content, native, blocks = _extract_docx(raw)
    version = sha256(raw).hexdigest()
    _publish_artifacts(directory, content, {
        "publication_schema": 2,
        "filename": source.name,
        "document_id": source.stem,
        "source_version": version,
        "published_version": publication_version(source.stem, version, content, blocks, {}),
        "native_structure": native,
        "blocks": list(blocks),
    })
    manifest = load_embedding_inputs(directory / "chunked.json")
    (directory / "embedding_inputs.json").write_bytes(encode_manifest(manifest))


def _fresh_sources(root):
    xlsx = root / "inputs" / "coastal-readings.xlsx"
    xlsx.parent.mkdir()
    workbook = Workbook()
    primary = workbook.active
    primary.title = "Readings"
    primary.append(["station", "salinity", _SECRET])
    primary.append(["west", 17.2, "private-value"])
    workbook.create_sheet("Notes").append(["quality", "flagged"])
    workbook.save(xlsx)
    csv = root / "inputs" / "surveys.csv"
    csv.write_text("station,depth\nwest,10.25\neast,21.75\n", encoding="utf-8")
    docs = []
    for name, nested in [("field-methods", True), ("orchestra-note", False)]:
        doc_dir = root / "fresh" / name
        _canonical_docx(root / "inputs" / f"{name}.docx", doc_dir, nested=nested)
        docs.append(doc_dir)
    return docs, xlsx, csv


def _register_projection(store, projection, totals, timings):
    started = perf_counter()
    store.register(projection)
    timings.append(_ms(started))
    totals["sources"] += 1
    totals["sections"] += len(projection.sections)
    totals["evidence"] += len(projection.evidence)
    totals["sheets"] += len(projection.sheets)
    totals["edges"] += len(projection.edges)
    for edge in projection.edges:
        totals[f"{edge.strength}_edges"] += 1
    totals[f"dense_{projection.dense.status.lower()}"] += 1
    totals[f"bm25_{projection.bm25.status.lower()}"] += 1
    totals["projection_json_bytes"] += len(projection.model_dump_json().encode("utf-8"))


def _measure_lookups(store, workspace, probes):
    delays = []
    scope = {}
    wide = len(store.list_sources(workspace, limit=50).items)
    for term in probes:
        page = store.find_sections(workspace, term, limit=50)
        scope[term] = {
            "sections": len(page.items),
            "candidate_sources": len({item.document_id for item in page.items}),
            "workspace_sources": wide,
        }
    for n in range(150):
        start = perf_counter()
        store.find_sections(workspace, probes[n % len(probes)], limit=50)
        delays.append(_ms(start))
    return {"samples": len(delays), "p50_ms": _percentile(delays, .5), "p95_ms": _percentile(delays, .95),
            "examples": scope}


def qualify(root):
    root.mkdir(parents=True, exist_ok=False)
    dense = QdrantDenseIndexStore()
    lexical = BM25LexicalIndexStore()
    registry = DatasetRegistry(root / "datasets.sqlite")
    provider = JsonlDatasetProvider(registry)
    store = KnowledgeMapStore(root / "knowledge-map.sqlite", registry=registry)
    archive, fresh = Counter(), Counter()
    writes, build_times = [], []
    try:
        cache = EmbeddingCache.load(_CORPUS / "titan_v2_verified_cache.json")
        for doc_dir in sorted(_CORPUS.iterdir()):
            canonical = doc_dir / "chunked.json"
            if not canonical.is_file() or not json.loads(canonical.read_bytes())["filename"].endswith(".pdf"):
                continue
            dense_result = index_document(doc_dir, workspace_id=_ARCHIVE_WS, cache=cache, store=dense)
            lexical_result = index_document_lexical(doc_dir, workspace_id=_ARCHIVE_WS, store=lexical)
            started = perf_counter()
            projection = build_document_map(
                doc_dir, workspace_id=_ARCHIVE_WS, dense_result=dense_result, dense_store=dense,
                lexical_result=lexical_result, lexical_store=lexical,
            )
            build_times.append(_ms(started))
            archive["upstream_metadata_bytes"] += canonical.stat().st_size
            archive["cached_dense_records"] += dense_result.indexed_count
            archive["bm25_records"] += lexical_result.indexed_count
            _register_projection(store, projection, archive, writes)

        fresh_docs, xlsx, csv = _fresh_sources(root)
        datasets = [
            (source, _ARCHIVE_WS, archive, True, "auto")
            for source in sorted(_TABLES.iterdir()) if source.suffix in _TABULAR
        ]
        datasets.extend([
            (xlsx, _FRESH_WS, fresh, False, "first_row"),
            (csv, _FRESH_WS, fresh, True, "first_row"),
        ])
        for source, workspace, totals, authorized, policy in datasets:
            dataset_id, lexical_result, metadata_bytes = _dataset_setup(
                source, workspace_id=workspace, registration=registry, root=root / "artifacts",
                lexical=lexical, schema_authorized=authorized, header_policy=policy,
            )
            started = perf_counter()
            projection = build_dataset_map(
                registry, provider, workspace_id=workspace, dataset_id=dataset_id,
                lexical_result=lexical_result, lexical_store=lexical,
            )
            build_times.append(_ms(started))
            totals["upstream_metadata_bytes"] += metadata_bytes
            totals["bm25_records"] += lexical_result.indexed_count
            assert _SECRET not in projection.model_dump_json()
            _register_projection(store, projection, totals, writes)

        for doc_dir in fresh_docs:
            lexical_result = index_document_lexical(doc_dir, workspace_id=_FRESH_WS, store=lexical)
            started = perf_counter()
            projection = build_document_map(
                doc_dir, workspace_id=_FRESH_WS, lexical_result=lexical_result, lexical_store=lexical,
            )
            build_times.append(_ms(started))
            fresh["upstream_metadata_bytes"] += (doc_dir / "chunked.json").stat().st_size
            fresh["bm25_records"] += lexical_result.indexed_count
            _register_projection(store, projection, fresh, writes)

        assert len(store.list_sources(_ARCHIVE_WS, limit=50).items) == 20
        assert len(store.list_sources(_FRESH_WS, limit=50).items) == 4
        assert not store.list_sources("unrelated-workspace", limit=50).items
        first_page = store.list_sources(_FRESH_WS, limit=2)
        second_page = store.list_sources(_FRESH_WS, limit=2, after=first_page.next_after)
        assert len({source.document_id for source in (*first_page.items, *second_page.items)}) == 4
        assert store.resolve_sheet(_FRESH_WS, xlsx.stem, "Readings").node.source_sheet == 1
        try:
            store.resolve_sheet(_FRESH_WS, xlsx.stem, None)
        except ValueError as exc:
            assert "Ambiguous" in str(exc)
        else:
            raise AssertionError("Multi-sheet workbook resolved without an explicit sheet")
        assert not store.find_columns(_FRESH_WS, _SECRET).items
        assert {item.document_id for item in store.find_columns(_FRESH_WS, "station").items} == {csv.stem}
        workbook_caps = store.capabilities(_FRESH_WS, xlsx.stem, lexical_store=lexical, registry=registry)
        assert workbook_caps.dataset.capabilities.record_streaming
        assert workbook_caps.bm25.generation and workbook_caps.dense.status == "UNAVAILABLE"
        workbook = store.resolve_sheet(_FRESH_WS, xlsx.stem, "Readings")
        origin = next(hit for hit in store.find_sections(_FRESH_WS, "Salinity transect").items
                      if hit.node.title == "Salinity transect")
        def verified_links():
            return [edge for edge in store.relationships(_FRESH_WS, workbook.reference).items
                    if isinstance(edge.relationship, VerifiedRelationship)]

        assert not verified_links()
        verified_source, _, _ = _extract_docx((root / "inputs" / "field-methods.docx").read_bytes())
        assert _WORKBOOK_REFERENCE in verified_source
        verification = root / "verified-reference.json"
        verification.write_text(json.dumps({
            "source": origin.reference.model_dump(mode="json"),
            "target": workbook.reference.model_dump(mode="json"),
            "source_quote": _WORKBOOK_REFERENCE,
        }) + "\n", encoding="utf-8")
        store.add_verified_relationship(_FRESH_WS, VerifiedRelationship(
            source=origin.reference,
            target=workbook.reference,
            verification_ref="sha256:" + sha256(verification.read_bytes()).hexdigest(),
        ))
        assert len(verified_links()) == 1
        fresh["verified_cross_reference_checks"] = 1
        measurements = {
            "corpus": dict(archive),
            "fresh": dict(fresh),
            "construction_ms": _round(sum(build_times)),
            "initial_publication_ms": _round(sum(writes)),
            "corpus_lookup": _measure_lookups(
                store, _ARCHIVE_WS, ("Position-wise Feed-Forward Networks", "Comprehensive Income", "absent-term")
            ),
            "fresh_lookup": _measure_lookups(store, _FRESH_WS, ("Salinity transect", "absent-term")),
        }

        changed = root / "fresh-updated" / "field-methods"
        _canonical_docx(root / "inputs-updated" / "field-methods.docx", changed, nested=True, updated=True)
        started = perf_counter()
        projection = build_document_map(changed, workspace_id=_FRESH_WS)
        measurements["replacement_build_ms"] = _round(_ms(started))
        started = perf_counter()
        store.register(projection)
        measurements["replacement_publication_ms"] = _round(_ms(started))
        assert not store.find_sections(_FRESH_WS, "Instrument checks").items
        assert store.find_sections(_FRESH_WS, "Updated method").items
        assert store.get_source(_FRESH_WS, projection.document_id).bm25.status == "UNAVAILABLE"
        assert store.resolve_evidence(_FRESH_WS, origin.reference) is None
        assert not verified_links()
    finally:
        store.close()
        registry.close()
        dense.close()

    recovered_registry = DatasetRegistry(root / "datasets.sqlite")
    reopened = KnowledgeMapStore(root / "knowledge-map.sqlite", registry=recovered_registry)
    try:
        assert len(reopened.list_sources(_ARCHIVE_WS, limit=50).items) == 20
        assert reopened.find_sections(_FRESH_WS, "Updated method").items
        assert reopened.resolve_sheet(_FRESH_WS, xlsx.stem, "Readings") is not None
    finally:
        reopened.close()
        recovered_registry.close()
    measurements["sqlite_bytes"] = (root / "knowledge-map.sqlite").stat().st_size
    measurements["peak_rss_mib"] = _round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    return measurements


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("output_dir", type=Path, help="New directory for disposable indexes and measurements")
    args = arg.parse_args()
    report = json.dumps(qualify(args.output_dir), indent=2) + "\n"
    (args.output_dir / "measurements.json").write_text(report, encoding="utf-8")
    print(report, end="")
