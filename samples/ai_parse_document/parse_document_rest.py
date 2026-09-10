"""Download a PDF and parse it through the Databricks AI Functions REST API."""

from __future__ import annotations

import argparse
import json
import shutil
import urllib.request
from pathlib import Path
from typing import Any

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound
from databricks.sdk.service.catalog import VolumeType

DEFAULT_PDF_URL = "https://www.irs.gov/pub/irs-pdf/fw9.pdf"
AI_PARSE_DOCUMENT_PATH = "/api/2.0/ai-functions/ai-parse-document"


def download_pdf(url: str, destination: Path) -> None:
    """Download a PDF to the local filesystem.

    Args:
        url: Public HTTPS URL for the PDF.
        destination: Local path where the PDF will be saved.

    Raises:
        ValueError: If the URL is not HTTPS or the response is not a PDF.
    """
    if not url.startswith("https://"):
        raise ValueError("The PDF URL must use HTTPS.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Databricks AI Functions REST sample"},
    )
    with (
        urllib.request.urlopen(request, timeout=60) as response,
        destination.open("wb") as output_file,
    ):
        shutil.copyfileobj(response, output_file)

    with destination.open("rb") as downloaded_file:
        if downloaded_file.read(5) != b"%PDF-":
            destination.unlink()
            raise ValueError(f"Downloaded content is not a PDF: {url}")


def validate_uc_name(value: str, argument: str) -> None:
    """Validate a Unity Catalog name used by this sample.

    Args:
        value: Catalog, schema, or Volume name.
        argument: Command-line argument shown in validation errors.

    Raises:
        ValueError: If the name cannot be safely composed into a Volume path.
    """
    if not value or "/" in value or "." in value:
        raise ValueError(f"{argument} must be a non-empty Unity Catalog name without '/' or '.'.")


def build_volume_path(catalog: str, schema: str, volume: str, remote_name: str) -> str:
    """Build a fully qualified Unity Catalog Volume file path.

    Args:
        catalog: Unity Catalog catalog name.
        schema: Unity Catalog schema name.
        volume: Unity Catalog Volume name.
        remote_name: File name for the uploaded PDF.

    Returns:
        Absolute ``/Volumes`` path accepted by AI Parse Document.

    Raises:
        ValueError: If a name is empty or the remote name contains directories.
    """
    validate_uc_name(catalog, "--catalog")
    validate_uc_name(schema, "--schema")
    validate_uc_name(volume, "--volume")
    if not remote_name or Path(remote_name).name != remote_name:
        raise ValueError("--remote-name must be a file name without directories.")
    return f"/Volumes/{catalog}/{schema}/{volume}/{remote_name}"


def ensure_storage(
    client: WorkspaceClient,
    catalog: str,
    schema: str,
    volume: str,
    create_storage: bool,
) -> None:
    """Verify the target schema and Volume, creating them when requested.

    Args:
        client: Authenticated Databricks workspace client.
        catalog: Existing Unity Catalog catalog name.
        schema: Schema to verify or create.
        volume: Managed Volume to verify or create.
        create_storage: Whether missing storage should be created.

    Raises:
        RuntimeError: If storage is missing and creation was not requested.
    """
    schema_full_name = f"{catalog}.{schema}"
    volume_full_name = f"{schema_full_name}.{volume}"

    try:
        client.schemas.get(schema_full_name)
    except NotFound as error:
        if not create_storage:
            raise RuntimeError(
                f"Schema {schema_full_name} does not exist or is not visible. "
                "Create it first or add --create-storage."
            ) from error
        print(f"Creating schema {schema_full_name}")
        client.schemas.create(name=schema, catalog_name=catalog)

    try:
        client.volumes.read(volume_full_name)
    except NotFound as error:
        if not create_storage:
            raise RuntimeError(
                f"Volume {volume_full_name} does not exist or is not visible. "
                "Create it first or add --create-storage."
            ) from error
        print(f"Creating managed Volume {volume_full_name}")
        client.volumes.create(
            catalog_name=catalog,
            schema_name=schema,
            name=volume,
            volume_type=VolumeType.MANAGED,
            comment="Sample files for the AI Parse Document REST API",
        )


def upload_pdf(
    client: WorkspaceClient,
    local_path: Path,
    volume_path: str,
) -> None:
    """Upload a local PDF to a Unity Catalog Volume.

    Args:
        client: Authenticated Databricks workspace client.
        local_path: PDF on the local filesystem.
        volume_path: Destination file path in a UC Volume.
    """
    with local_path.open("rb") as pdf_file:
        client.files.upload(
            file_path=volume_path,
            contents=pdf_file,
            overwrite=True,
        )


def parse_document(
    client: WorkspaceClient,
    volume_path: str,
    page_range: str | None = None,
) -> dict[str, Any]:
    """Parse a document from a Unity Catalog Volume.

    Args:
        client: Authenticated Databricks workspace client.
        volume_path: Source file path in a UC Volume.
        page_range: Optional 1-indexed pages, such as ``1,3,5-10``.

    Returns:
        Parsed document response from Databricks.

    Raises:
        TypeError: If the API returns an unexpected response type.
    """
    options = {"version": "2.0"}
    if page_range:
        options["page_range"] = page_range

    response = client.api_client.do(
        method="POST",
        path=AI_PARSE_DOCUMENT_PATH,
        body={"content": volume_path, "options": options},
    )
    if not isinstance(response, dict):
        raise TypeError("AI Parse Document returned a non-object response.")
    return response


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments for the sample workflow.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Download a sample PDF, upload it to a UC Volume, and parse it "
            "with the Databricks AI Functions REST API."
        )
    )
    parser.add_argument("--profile", required=True, help="Databricks CLI profile name")
    parser.add_argument("--catalog", required=True, help="Existing Unity Catalog catalog")
    parser.add_argument(
        "--schema",
        default="ai_functions_demos",
        help="Target schema (default: ai_functions_demos)",
    )
    parser.add_argument(
        "--volume",
        default="document_samples",
        help="Target managed Volume (default: document_samples)",
    )
    parser.add_argument(
        "--remote-name",
        default="rest_sample_fw9.pdf",
        help="Uploaded PDF file name (default: rest_sample_fw9.pdf)",
    )
    parser.add_argument(
        "--create-storage",
        action="store_true",
        help="Create the schema and managed Volume if they do not exist",
    )
    parser.add_argument("--url", default=DEFAULT_PDF_URL, help="Public PDF URL")
    parser.add_argument(
        "--download-path",
        type=Path,
        default=Path("fw9.pdf"),
        help="Local PDF destination (default: fw9.pdf)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("parsed_document.json"),
        help="Local JSON output path (default: parsed_document.json)",
    )
    parser.add_argument(
        "--page-range",
        help='Optional pages to parse, for example "1,3,5-10"',
    )
    return parser.parse_args()


def main() -> None:
    """Run the download, upload, and parse workflow."""
    args = parse_args()
    volume_path = build_volume_path(
        args.catalog,
        args.schema,
        args.volume,
        args.remote_name,
    )

    client = WorkspaceClient(profile=args.profile)
    print(f"Connected to {client.config.host} using profile {args.profile}")
    ensure_storage(
        client,
        args.catalog,
        args.schema,
        args.volume,
        args.create_storage,
    )

    print(f"Downloading {args.url} to {args.download_path}")
    download_pdf(args.url, args.download_path)

    print(f"Uploading {args.download_path} to {volume_path}")
    upload_pdf(client, args.download_path, volume_path)

    print("Parsing the uploaded document")
    result = parse_document(client, volume_path, args.page_range)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    document = result.get("document", {})
    pages = document.get("pages", []) if isinstance(document, dict) else []
    elements = document.get("elements", []) if isinstance(document, dict) else []
    errors = result.get("error_status", [])
    print(
        f"Saved {len(pages)} pages and {len(elements)} elements to {args.output}; "
        f"partial page errors: {len(errors) if isinstance(errors, list) else 0}"
    )


if __name__ == "__main__":
    main()
