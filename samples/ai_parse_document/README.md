# `ai_parse_document` starter notebook

[`ai_parse_document_intro.ipynb`](ai_parse_document_intro.ipynb) is a portable,
introductory Databricks notebook for parsing a batch of documents with Python.
It follows the documented pattern of reading files with Spark's `binaryFile`
reader and invoking `ai_parse_document` through `expr()`.

The notebook:

- downloads eight blank IRS PDF forms into a Unity Catalog Volume;
- parses all eight documents with `ai_parse_document` version 2.0;
- persists the `VARIANT` results to a Delta table so parsing runs once;
- converts the results to JSON for straightforward Python exploration; and
- displays a document summary and extracted content preview.

## Requirements

- **Serverless compute only**, with serverless environment version 3 or later.
- A workspace and region where `ai_parse_document` is available.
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

- [`ai_parse_document` function reference (Python)](https://docs.databricks.com/aws/en/sql/language-manual/functions/ai_parse_document?language=Python)
- [Azure Databricks `ai_parse_document` reference](https://learn.microsoft.com/azure/databricks/sql/language-manual/functions/ai_parse_document)
- [Databricks AI Functions overview](https://docs.databricks.com/aws/en/large-language-models/ai-functions)
- [Serverless compute for notebooks](https://docs.databricks.com/aws/en/compute/serverless/notebooks)
- [Unity Catalog Volumes](https://docs.databricks.com/aws/en/volumes/)
- [Databricks `VARIANT` type](https://docs.databricks.com/aws/en/semi-structured/variant)
