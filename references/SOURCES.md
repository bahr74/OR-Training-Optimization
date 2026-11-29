# Source provenance and download record

Retrieved/inspected on 29 November 2026. Original assets were preserved without resaving or editing. The university statement already existed; no new project root or Git repository was created.

## Sources and status

| Asset | Local file | Status |
| --- | --- | --- |
| University statement | `references/OR Final Project.pdf` | Existing user-provided PDF; both pages read through content streams and embedded Unicode mappings |
| Published paper | `references/Yang_Lin_2025.pdf` | Downloaded directly from publisher CDN; 1,289,685 bytes |
| Official supplementary archive | `references/supplementary_92086.zip` | Downloaded directly from publisher; 2,835,978 bytes; archive retained |
| Supplementary document | `references/Supplementary material.docx` | Original archive member, extracted unchanged into references/ |
| Supplementary workbook | `data/raw/Supplementary data.xlsx` | Original archive member, extracted unchanged into data/raw/ |

No requested reference file is currently missing. The archive members are `TSP_CMES_64459-s001/Supplementary material.docx` and `TSP_CMES_64459-s001/Supplementary data.xlsx`.

## Archive retention

`references/supplementary_92086.zip` is retained locally, unchanged, and excluded from Git by that exact root-anchored path. Tracking it would duplicate the extracted original DOCX and XLSX, which are intended for Git. Its publisher URL and SHA-256 remain below so it can be downloaded and verified again. All inline local paths in this file are relative to the repository root.

## Direct publisher URLs

- DOI: https://doi.org/10.32604/cmes.2025.064459
- Article: https://www.techscience.com/CMES/v143n3/62812
- Full text: https://www.techscience.com/CMES/v143n3/62812/html
- Published PDF (successful): https://cdn.techscience.cn/files/CMES/2025/TSP_CMES-143-3/TSP_CMES_64459/TSP_CMES_64459.pdf
- Alternate PDF CDN (successful; identical SHA-256): https://cdn.techscience.press/files/CMES/2025/TSP_CMES-143-3/TSP_CMES_64459/TSP_CMES_64459.pdf
- Supplementary landing route supplied in the brief: https://www.techscience.com/doi/10.32604/cmes.2025.064459/s1
- Supplementary archive linked by the article (successful): https://www.techscience.com/uploads/attached/file/20250605/20250605155259_92086.zip

Initial requests to the supplementary route, archive and an older online-paper URL returned HTTP 403. Retrying the article-linked archive and final PDF CDNs with a browser User-Agent and article Referer succeeded (HTTP 200; application/zip and application/pdf). No error response was saved as a source file. If a future download fails, use the article's Download PDF and Supplementary Material File links, then extract the two original supplementary filenames above.

## Validation and inspection limits

- PDF responses had PDF signatures and end-of-file markers, rather than HTML bodies. The final paper URL was also parsed by the web reader as a 17-page paper with matching title, authors and DOI. Both publisher PDF mirrors returned identical bytes. A local full PDF-parser/rendering package was unavailable; local page rendering was not performed.
- Archive and both Office files passed ZIP CRC checks. DOCX contains `word/document.xml`; XLSX contains `xl/workbook.xml` and 21 worksheet parts. Both extracted files match their archive member bytes.
- The supplementary document's four sections and the workbook's per-sheet labels, headers and sample ranges were inspected. The document contains native Word math (OMML): 136 `m:oMath` elements and no `w:object` elements were found in `word/document.xml`. Extraction limited to ordinary `w:t` text omits those equations; equation-aware extraction can read them, but flattened text loses fraction/exponent structure. Read the original equation layout before implementation.
- The university statement's readable content and CMaps were inspected on both pages. It specifies individual healthcare work, approval before implementation, and the 28 December 2026 deadline. No visual layout review was needed for this documentation task and no PDF was edited.
- These checks establish file integrity and initial source understanding, not model correctness or successful reproduction. The paper is licensed CC BY 4.0; retain attribution. No redistribution license is inferred separately for other materials.

## Original-file fingerprints

Paths are relative to the repository root. Compare these before/after future processing. These are local integrity fingerprints, not independently published author checksums.

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| `references/OR Final Project.pdf` | 64385 | `949f81258c7e16148a0c917fdb93d3641914054d6b92fddbde62be08e60718af` |
| `references/Yang_Lin_2025.pdf` | 1289685 | `f096f721bcfa51b60279fef6bf793d7b87fea884e604cea2e486cadce047af3f` |
| `references/supplementary_92086.zip` | 2835978 | `9a22b6e200b0157ecac645f6067a55566fe0ca0c808b117217b9c77c46d83b55` |
| `references/Supplementary material.docx` | 3612240 | `ead0385cf2e2b24a45a9c4d05280f0b26de6cf06bab14506e979f89ea8480191` |
| `data/raw/Supplementary data.xlsx` | 427717 | `47fefddab44b1d9c4eb9f1783aedd13b4a621a76fa78f61fc109c77fbdde4974` |
