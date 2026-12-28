# Design Language Validation 01

Cross-lecture validation of Extraction 01 against the Machine-Level
Procedures lecture PDF. Color and typography only.

- [VALIDATION_REPORT.md](VALIDATION_REPORT.md) — method, independent
  observations, classified findings, PDF limits, revision suggestions
- [archived data manifest](../RESEARCH_ARCHIVE_MANIFEST.json) — traceable JSON evidence
- [scripts/](scripts/) — independent extract, then comparison

The source PDF is not redistributed here. Re-run:

```sh
python3 docs/design-language/validation-01/scripts/run_validation.py \
  --pdf /path/to/07-machine-procedures.pdf
```

This folder is research material. It is not part of the published
CSAPP Explorer site. Extraction 01 originals remain in
`docs/design-language/extraction-01/`.
