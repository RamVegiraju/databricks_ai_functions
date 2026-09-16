# Databricks AI Functions samples

Introductory, runnable notebooks for Databricks AI Functions. Each sample is
self-contained and organized by function so the repository can grow without
mixing setup instructions or generated resources across demos.

## Samples

| AI Function | Description | Resources |
|---|---|---|
| [`ai_parse_document`](samples/ai_parse_document/) | Parse documents into structured output through a serverless notebook or the REST API. | [Notebook](samples/ai_parse_document/ai_parse_document_intro.ipynb) · [REST sample](samples/ai_parse_document/parse_document_rest.py) · [Setup guide](samples/ai_parse_document/README.md) |

## Repository structure

```text
samples/
└── <ai_function_name>/
    ├── README.md                  # Requirements, setup, and validation
    ├── <sample_notebook>.ipynb   # Portable Databricks notebook
    ├── <local_sample>.py         # Optional local or REST workflow
    ├── pyproject.toml            # Optional local dependencies
    └── tests/                    # Optional local tests
```

New examples should use one folder per AI Function. Keep sample-specific
catalog objects, input data, compute requirements, costs, and documentation in
that folder's README. Add every new sample to the table above.

## Using a sample

1. Open the sample folder and read its README.
2. Choose the notebook or local workflow documented for that sample.
3. For a notebook, import the `.ipynb` into a Databricks workspace or open it
   from a Databricks Git folder, review its resource names, attach the required
   compute, and run all cells.
4. For a local workflow, install its dependencies, authenticate with a named
   Databricks CLI profile, and run the documented command against an explicitly
   selected workspace and catalog.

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
