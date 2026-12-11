"""SQLite layout for the workspace metadata directory."""

SCHEMA = """
CREATE TABLE IF NOT EXISTS map_sources_v1 (
    workspace TEXT NOT NULL,
    document TEXT NOT NULL,
    revision INTEGER NOT NULL,
    source_version TEXT NOT NULL,
    publication TEXT NOT NULL,
    filename_key TEXT NOT NULL,
    digest TEXT,
    content_digest TEXT,
    summary TEXT,
    PRIMARY KEY (workspace, document)
);
CREATE INDEX IF NOT EXISTS map_filenames_v1
    ON map_sources_v1 (workspace, filename_key, document) WHERE summary IS NOT NULL;
CREATE TABLE IF NOT EXISTS map_nodes_v1 (
    workspace TEXT NOT NULL,
    document TEXT NOT NULL,
    kind TEXT NOT NULL,
    node TEXT NOT NULL,
    parent TEXT,
    terms TEXT NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (workspace, document, kind, node),
    FOREIGN KEY (workspace, document) REFERENCES map_sources_v1 (workspace, document)
);
CREATE INDEX IF NOT EXISTS map_node_discovery_v1 ON map_nodes_v1 (workspace, kind, document, node);
CREATE TABLE IF NOT EXISTS map_links_v1 (
    workspace TEXT NOT NULL,
    link TEXT NOT NULL,
    src_doc TEXT NOT NULL,
    src_kind TEXT NOT NULL,
    src_node TEXT NOT NULL,
    dst_doc TEXT NOT NULL,
    dst_kind TEXT NOT NULL,
    dst_node TEXT NOT NULL,
    verified INTEGER NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (workspace, link),
    FOREIGN KEY (workspace, src_doc, src_kind, src_node)
        REFERENCES map_nodes_v1 (workspace, document, kind, node) ON DELETE CASCADE,
    FOREIGN KEY (workspace, dst_doc, dst_kind, dst_node)
        REFERENCES map_nodes_v1 (workspace, document, kind, node) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS map_outgoing_v1 ON map_links_v1 (workspace, src_doc, src_kind, src_node, link);
CREATE INDEX IF NOT EXISTS map_incoming_v1 ON map_links_v1 (workspace, dst_doc, dst_kind, dst_node, link);
CREATE TABLE IF NOT EXISTS map_snapshots_v1 (
    workspace TEXT NOT NULL,
    document TEXT NOT NULL,
    source_version TEXT NOT NULL,
    publication TEXT NOT NULL,
    digest TEXT NOT NULL,
    summary TEXT NOT NULL,
    document_json TEXT NOT NULL,
    PRIMARY KEY (workspace, document, source_version, publication, digest)
);
"""
