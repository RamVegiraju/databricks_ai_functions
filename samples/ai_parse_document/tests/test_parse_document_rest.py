"""Tests for the local AI Parse Document REST workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from databricks.sdk.errors import NotFound

from parse_document_rest import (
    AI_PARSE_DOCUMENT_PATH,
    build_volume_path,
    ensure_storage,
    parse_document,
)


class FakeApiClient:
    """Record an API request and return a representative response."""

    def __init__(self) -> None:
        self.request: dict[str, Any] = {}

    def do(self, **kwargs: Any) -> dict[str, Any]:
        """Record keyword arguments passed to the API client."""
        self.request = kwargs
        return {"document": {"pages": [], "elements": []}, "error_status": []}


class FakeWorkspaceClient:
    """Provide the portion of WorkspaceClient used by parse_document."""

    def __init__(self) -> None:
        self.api_client = FakeApiClient()


class FakeSchemas:
    """Simulate missing schemas and record creation."""

    def __init__(self, exists: bool) -> None:
        self.exists = exists
        self.created = False

    def get(self, full_name: str) -> None:
        """Return when the schema exists and raise otherwise."""
        if not self.exists:
            raise NotFound(f"Schema {full_name} does not exist")

    def create(self, *, name: str, catalog_name: str) -> None:
        """Record schema creation."""
        self.created = bool(name and catalog_name)


class FakeVolumes:
    """Simulate missing Volumes and record creation."""

    def __init__(self, exists: bool) -> None:
        self.exists = exists
        self.created = False

    def read(self, full_name: str) -> None:
        """Return when the Volume exists and raise otherwise."""
        if not self.exists:
            raise NotFound(f"Volume {full_name} does not exist")

    def create(self, **kwargs: Any) -> None:
        """Record Volume creation."""
        self.created = bool(kwargs)


class FakeStorageClient:
    """Provide the SDK services used by ensure_storage."""

    def __init__(self, schema_exists: bool, volume_exists: bool) -> None:
        self.schemas = FakeSchemas(schema_exists)
        self.volumes = FakeVolumes(volume_exists)


@pytest.mark.parametrize("remote_name", ["", "../fw9.pdf", "folder/fw9.pdf"])
def test_build_volume_path_rejects_invalid_remote_names(remote_name: str) -> None:
    """Reject empty file names and names containing directories."""
    with pytest.raises(ValueError, match="--remote-name"):
        build_volume_path("main", "demo", "documents", remote_name)


@pytest.mark.parametrize("catalog", ["", "catalog/name", "catalog.name"])
def test_build_volume_path_rejects_ambiguous_catalog_names(catalog: str) -> None:
    """Reject catalog names that cannot be safely composed into a Volume path."""
    with pytest.raises(ValueError, match="--catalog"):
        build_volume_path(catalog, "demo", "documents", "fw9.pdf")


def test_parse_document_sends_document_path_and_options() -> None:
    """Send the documented endpoint, UC path, version, and page range."""
    client = FakeWorkspaceClient()
    volume_path = "/Volumes/main/demo/documents/fw9.pdf"

    result = parse_document(client, volume_path, "1-2")  # type: ignore[arg-type]

    assert result["error_status"] == []
    assert client.api_client.request == {
        "method": "POST",
        "path": AI_PARSE_DOCUMENT_PATH,
        "body": {
            "content": volume_path,
            "options": {"version": "2.0", "page_range": "1-2"},
        },
    }


def test_build_volume_path_composes_workspace_parameters() -> None:
    """Compose catalog, schema, Volume, and file parameters into the API path."""
    assert build_volume_path("main", "demo", "documents", "fw9.pdf") == str(
        Path("/Volumes/main/demo/documents/fw9.pdf")
    )


def test_ensure_storage_creates_missing_schema_and_volume_when_requested() -> None:
    """Create both storage objects only when the caller explicitly requests it."""
    client = FakeStorageClient(schema_exists=False, volume_exists=False)

    ensure_storage(client, "main", "demo", "documents", True)  # type: ignore[arg-type]

    assert client.schemas.created is True
    assert client.volumes.created is True


def test_ensure_storage_explains_how_to_handle_missing_schema() -> None:
    """Give an actionable error when required storage is absent."""
    client = FakeStorageClient(schema_exists=False, volume_exists=False)

    with pytest.raises(RuntimeError, match="add --create-storage"):
        ensure_storage(client, "main", "demo", "documents", False)  # type: ignore[arg-type]
