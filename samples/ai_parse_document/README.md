# `ai_parse_document` starter notebook

[`ai_parse_document_intro.ipynb`](ai_parse_document_intro.ipynb) is a portable,
introductory Databricks notebook for parsing a batch of documents with Python.
It follows the documented pattern of reading files with Spark's `binaryFile`
reader and invoking `ai_parse_document` through `expr()`.

[`parse_document_rest.py`](parse_document_rest.py) is a local Python sample for
the REST API. It downloads a blank IRS Form W-9, uploads it to a Unity Catalog
Volume, invokes AI Parse Document, and saves the response as local JSON.

The notebook:

- downloads eight blank IRS PDF forms into a Unity Catalog Volume;
- parses all eight documents with `ai_parse_document` version 2.0;
- persists the `VARIANT` results to a Delta table so parsing runs once;
- converts the results to JSON for straightforward Python exploration; and
- displays a document summary and extracted content preview.

## Run the local REST API sample in a supported workspace

The REST API accepts a source file in a Unity Catalog Volume. The local sample
performs the required upload before parsing. It uses a named Databricks CLI
profile so the target workspace is always explicit.

### 1. Confirm workspace support

Before starting, confirm that:

- the workspace is enabled for Unity Catalog;
- `ai_parse_document` is available in the workspace region;
- the identity used by the CLI can access the `ai-functions` API; and
- an existing Unity Catalog catalog is available for the sample resources.

For the notebook workflow, the workspace must also have serverless compute
enabled, and the user must have access to a serverless usage policy with a
nonzero budget. See the [Document Parsing requirements](https://docs.databricks.com/aws/en/agents/agent-bricks/document-parsing#requirements)
and [AI Functions regional availability](https://docs.databricks.com/aws/en/large-language-models/ai-functions#availability).

### 2. Install local prerequisites

Install:

- Python 3.10 or later
- [`uv`](https://docs.astral.sh/uv/)
- [Databricks CLI 1.0 or later](https://docs.databricks.com/dev-tools/cli/install)

Clone the repository, open this sample directory, and install the locked Python
environment:

```bash
uv sync
```

### 3. Authenticate and choose a catalog

Choose a profile name and authenticate to the workspace URL. Each user should
use the URL shown in their own workspace, without `/login.html` or query
parameters:

```bash
databricks auth login \
  --host https://YOUR-WORKSPACE-HOST \
  --profile YOUR_PROFILE

databricks current-user me --profile YOUR_PROFILE
databricks catalogs list --profile YOUR_PROFILE
```

Choose an existing catalog from the final command where you are allowed to
create or use the sample resources. System catalogs such as `system` and the
read-only `samples` catalog are not suitable. If no writable catalog is listed,
ask a workspace administrator to provide one and grant the required privileges.

To let the script create its default schema, the identity needs `USE CATALOG`
and `CREATE SCHEMA` on the catalog. Creating the managed Volume requires
`USE CATALOG` on the catalog plus `USE SCHEMA` and `CREATE VOLUME` on the
schema. Using an existing Volume requires `USE CATALOG`, `USE SCHEMA`,
`READ VOLUME`, and `WRITE VOLUME`.

### 4. Run the complete workflow

The following command creates `ai_functions_demos.document_samples` when it is
missing, downloads the blank W-9 locally, uploads it, parses it, and writes the
complete response to `parsed_document.json`:

```bash
uv run python parse_document_rest.py \
  --profile YOUR_PROFILE \
  --catalog YOUR_CATALOG \
  --create-storage
```

If the schema and Volume already exist, omit `--create-storage`. Override any
resource or file setting explicitly:

```bash
uv run python parse_document_rest.py \
  --profile YOUR_PROFILE \
  --catalog YOUR_CATALOG \
  --schema YOUR_SCHEMA \
  --volume YOUR_VOLUME \
  --remote-name sample-w9.pdf \
  --download-path ./downloads/fw9.pdf \
  --output ./output/parsed-w9.json \
  --page-range "1-2"
```

Run `uv run python parse_document_rest.py --help` for the complete command
reference. The script validates the target storage before downloading or
uploading anything. API and permission errors are returned by the Databricks
SDK with the workspace request ID for troubleshooting.

The selected identity also needs access to the `ai-functions` API. The REST API
supports files up to 100 pages and 100 MB and is limited to 120 pages per minute
per workspace by default.

### 5. Inspect the response

The script writes the complete REST response to the path passed with `--output`.
A successful response resembles the following abbreviated example:

```json
{
  "document": {
    "pages": [
      {
        "id": 0,
        "image_uri": null
      }
    ],
    "elements": [
      {
        "id": 0,
        "type": "page_header",
        "content": "Form W-9",
        "description": null,
        "bbox": [
          {
            "coord": [95, 92, 272, 154],
            "page_id": 0
          }
        ],
        "confidence": 1.0
      }
    ]
  },
  "error_status": null,
  "metadata": {
    "id": "<request-id>",
    "version": "2.0",
    "file_metadata": {
      "file_path": "/Volumes/my_catalog/my_schema/my_volume/sample-w9.pdf",
      "file_name": "sample-w9.pdf",
      "file_size": 140815,
      "file_modification_time": "Wed, 16 Sep 2026 03:35:15 GMT"
    }
  }
}
```

The full response contains every parsed page and element. When individual pages
cannot be parsed, `error_status` contains their page IDs and error messages.

## Notebook requirements

- **Serverless compute only**, with serverless environment version 3 or later.
- A workspace and region where `ai_parse_document` is available.
- Access to a serverless usage policy with a nonzero budget.
- Permission to create a schema, managed Volume, and Delta table in the chosen
  Unity Catalog catalog.
- Outbound HTTPS access to `www.irs.gov` for the sample download.
- Awareness that `ai_parse_document` is a billable AI Functions operation.

Do not attach this notebook to an instance-based/classic cluster. The DBR 17.3
runtime floor mentioned in the function reference describes the underlying
runtime capability; this sample is designed and validated for serverless
compute.

## Run the notebook

1. Import the `.ipynb` into a Databricks workspace, or open it from a Databricks
   Git folder.
2. Attach serverless compute with environment version 3 or later.
3. Review the configuration cell near the top:

   ```python
   catalog = "main"
   schema = "ai_functions_demos"
   volume = "document_samples"
   ```

4. Change those values if `main` is unavailable or your organization requires a
   different namespace.
5. Run all cells.

By default, the notebook creates:

- Schema: `main.ai_functions_demos`
- Volume: `main.ai_functions_demos.document_samples`
- Output table: `main.ai_functions_demos.parsed_documents_intro`

## Moving to another workspace

Before running in another workspace, confirm:

- the selected catalog exists and the user has the required Unity Catalog
  privileges;
- serverless environment version 3+ and AI Functions are enabled in the region;
- the schema, Volume, and table names do not conflict with existing resources;
- workspace network policy permits access to the IRS URLs; and
- the user understands that rerunning the overwrite cell replaces the demo
  output table.

If public internet access is blocked, upload approved documents to a Volume and
replace `document_path`; the parsing cells do not otherwise depend on the IRS
samples.

## Sample documents

The samples are blank Forms 1040, 2848, 4506-T, 8822, 9465, W-2, W-4, and W-9,
downloaded at runtime from the [IRS PDF repository](https://www.irs.gov/pub/irs-pdf/).
The repository links to these PDFs but does not redistribute them or include any
taxpayer data.

U.S. federal government works are generally not protected by U.S. copyright
under [17 U.S.C. § 105](https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec105.htm).
Users should still follow organizational policies and consider non-copyright
restrictions and laws outside the United States.

## Validation

Validated on Databricks serverless compute on August 25, 2026:

- 8 documents processed
- 0 document parsing errors
- results persisted successfully to the configured Delta table

## Additional resources

- [Document Parsing guide](https://docs.databricks.com/aws/en/agents/agent-bricks/document-parsing)
- [AI Parse Document REST API](https://docs.databricks.com/api/ai-functions/v1/ai-parse-document)
- [`ai_parse_document` function reference (Python)](https://docs.databricks.com/aws/en/sql/language-manual/functions/ai_parse_document?language=Python)
- [Azure Databricks `ai_parse_document` reference](https://learn.microsoft.com/azure/databricks/sql/language-manual/functions/ai_parse_document)
- [Databricks AI Functions overview](https://docs.databricks.com/aws/en/large-language-models/ai-functions)
- [Serverless compute for notebooks](https://docs.databricks.com/aws/en/compute/serverless/notebooks)
- [Unity Catalog Volumes](https://docs.databricks.com/aws/en/volumes/)
- [Databricks `VARIANT` type](https://docs.databricks.com/aws/en/semi-structured/variant)
