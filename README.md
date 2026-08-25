# Databricks AI Functions samples

Introductory, runnable notebooks for Databricks AI Functions. Each sample is
self-contained and organized by function so the repository can grow without
mixing setup instructions or generated resources across demos.

## Samples

| AI Function | Description | Notebook |
|---|---|---|
| [`ai_parse_document`](samples/ai_parse_document/) | Parse a batch of PDFs into structured `VARIANT` output and explore it with Python. | [Open notebook](samples/ai_parse_document/ai_parse_document_intro.ipynb) |

## Repository structure

```text
samples/
└── <ai_function_name>/
    ├── README.md                  # Requirements, setup, and validation
    └── <sample_notebook>.ipynb   # Portable Databricks notebook
```

New examples should use one folder per AI Function. Keep sample-specific
catalog objects, input data, compute requirements, costs, and documentation in
that folder's README. Add every new sample to the table above.

## Using a sample

1. Open the sample folder and read its README.
2. Import the `.ipynb` into a Databricks workspace or open it from a Databricks
   Git folder.
3. Review the notebook's catalog, schema, Volume, and output names.
4. Attach the compute type required by that specific AI Function.
5. Run all cells.

AI Function availability, compute requirements, and regional support vary by
function. Treat each sample's README and the linked official documentation as
the source for its prerequisites.

## General considerations

- AI Functions are billable operations. Avoid recomputing results unnecessarily;
  persist expensive output before downstream exploration.
- Use only data that your organization permits for AI processing.
- Confirm Unity Catalog permissions before creating schemas, Volumes, or tables.
- Review and change default object names before running in shared environments.
- Sample notebooks may access public URLs; check workspace egress policies first.

## Documentation

- [Databricks AI Functions overview](https://docs.databricks.com/aws/en/large-language-models/ai-functions)
- [Built-in AI Functions reference](https://docs.databricks.com/aws/en/sql/language-manual/functions/)
- [AI Functions regional availability](https://docs.databricks.com/aws/en/large-language-models/ai-functions#availability)
- [Unity Catalog Volumes](https://docs.databricks.com/aws/en/volumes/)

