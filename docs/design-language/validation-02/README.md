# Design Language Validation 02

Cross-lecture validation of Extraction 01 and Validation 01 against the
Virtual Memory Concepts lecture PDF. Color and typography only.

- [VALIDATION_REPORT.md](VALIDATION_REPORT.md) — method, independent
  observations, classified findings, hypothesis tests, PDF limits
- [THREE_LECTURE_FINDINGS.md](THREE_LECTURE_FINDINGS.md) — pre-Consolidation
  summary across lectures 02, 07, and 17
- [archived data manifest](../RESEARCH_ARCHIVE_MANIFEST.json) — traceable JSON evidence
- [scripts/](scripts/) — independent extract, then comparison

The source PDF is not redistributed here. Re-run:

```sh
python3 docs/design-language/validation-02/scripts/run_validation.py \
  --pdf /path/to/17-vm-concepts.pdf
```

This folder is research material. It is not part of the published
CSAPP Explorer site. Earlier research remains in
`docs/design-language/extraction-01/` and
`docs/design-language/validation-01/`.
