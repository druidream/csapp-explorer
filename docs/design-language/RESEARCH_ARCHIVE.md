# Design Language research archive boundary

The three acquisition/validation stages produced 32 machine-derived evidence
files (5,345,986 bytes). Keep these in a separate owner-private archive;
do not version generated evidence directories in product main. The archive
retains every original byte using the paths and SHA-256 in
[RESEARCH_ARCHIVE_MANIFEST.json](RESEARCH_ARCHIVE_MANIFEST.json).
No source PDF or PPTX is included. The archive is named
`CSAPP-Design-Language-Evidence-20261228.zip` and stored in the owner's
private file library. Git history still preserves the original research
revision identified by the manifest. Removing the files from the current
tree is not an erasure of public Git history.

The research reports, methods, scripts, separate showcases, and consolidated
Foundation are retained in Git. Consolidation 01 is self-contained, including
its three structured data files. No research claims or source observations
have been edited. The product Design System is separate from all of those.

## Restore and verify research independently

In a disposable research checkout of product main, restore only the untracked
evidence directories (never add them to Git):

```sh
python3 docs/design-language/restore_evidence.py /path/to/CSAPP-Design-Language-Evidence-20261228.zip
python3 -m unittest discover -s docs/design-language/tests -v
```

Use a dedicated disposable checkout, not the product release checkout.
The product test suite rejects restored research files.
The restore checks archive membership, pinned manifest and every file's
size and SHA-256 before writing; it refuses conflicting existing evidence.
The four original research test modules are preserved in the independent
suite. Re-running the extraction tools also requires the lawful local source
PPTX/PDF files, as documented by each stage.

## Product release

Product CI continues to use `python3 -m unittest discover -s tests -v`.
It does not need the private archive, and GitHub Pages still publishes only
`site/`. The existing Bot relay is unchanged, including its file allowlist,
1 MB per-file, 8 MB total-tree limits, validation and verified bot identity.
This boundary avoids having unrelated generated evidence block normal releases.
