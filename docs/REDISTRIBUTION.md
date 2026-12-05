# Source permissions and omitted inputs

This is a private university submission/review package. It is not a declaration
that every repository asset has an open-source redistribution licence.

Yang, Yi, and Che-Yu Lin (2025), “Feasibility of Using Optimal Control Theory and
Training-Performance Model to Design Optimal Training Programs for Athletes,”
Computer Modeling in Engineering & Sciences 143(3), DOI
https://doi.org/10.32604/cmes.2025.064459, is included unmodified as
`Original_Research_Paper.pdf`. Its article footer explicitly states CC BY 4.0:
https://www.techscience.com/CMES/v143n3/62812/html . Licence:
https://creativecommons.org/licenses/by/4.0/ . Authorship and attribution are retained.

The publisher's policy explains that supplementary/research data may carry
separate terms and that TSP does not assign a separate data licence unless
stated: https://www.techscience.com/ndetail/authors and
https://www.techscience.com/info/authors (checked 4 December 2026).
No separate reuse licence was located in the original supplement.
Consequently neither delivery ZIP contains the publisher supplementary ZIP,
DOCX, XLSX, or the complete normalized workbook trajectory CSV. No rights are
inferred from the article licence for those separate assets.

To perform complete source-workbook reproduction, run from `Source_Code`:

```powershell
python -m scripts.fetch_research_inputs --download
python -m scripts.prepare_sources
```

The helper obtains the official archive at
https://www.techscience.com/uploads/attached/file/20250605/20250605155259_92086.zip,
checks recorded SHA-256 values before writing, extracts only the two expected
members to their original paths and never overwrites different source bytes.
The supplied article is copied from the adjacent top-level file into its expected
source path. If automated access is blocked, use the article's Supplementary
Material link, preserve the original names, and run source verification.
`references/SOURCES.md` records all five source hashes.

The dashboard, saved comparisons, AI models and ordinary model/optimization
tests work with the delivered project-owned outputs and synthetic inputs.
The complete test suite and workbook analyses additionally require that download.
If the course platform requests the supplement itself, obtain permission or
submit its official link separately; do not silently upload it as openly licensed.

The course statement is included as owner-provided course material for this
private assessment/review, not under an inferred public licence. The supplied
HTML and PDF design references are owner-provided assets retained in the private
review package. Embedded presentation fonts carry the SIL Open Font License 1.1;
their licence texts and source URLs accompany the source package.
