
# Generate the formatted Word and PDF research paper.
# Requires Pandoc and Microsoft Word on Windows.

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot

$reportDir = Join-Path $root "report"

$sourcePath = Join-Path $reportDir "final_paper.md"

$outputDir = Join-Path $reportDir "exports"

$docxPath = Join-Path $outputDir "Mini_Research_Paper.docx"

$pdfPath = Join-Path $outputDir "Mini_Research_Paper.pdf"

# Export to a fresh file before replacing the previous PDF. This avoids an
# in-place overwrite during native Office automation and retains the previous
# complete PDF if Word export fails.
$stagedPdfPath = Join-Path `
    $outputDir `
    ("research_pdf_" + [guid]::NewGuid() + ".pdf")

$pandoc = Get-Command pandoc -ErrorAction SilentlyContinue

if (-not $pandoc) {
    throw "Pandoc is not installed or not available on PATH."
}

if (-not (Test-Path -LiteralPath $sourcePath)) {
    throw "The consolidated manuscript is missing."
}

New-Item `
    -ItemType Directory `
    -Path $outputDir `
    -Force | Out-Null


# ============================================
# 1. Prepare the manuscript for document export
# ============================================

$source = Get-Content `
    -LiteralPath $sourcePath `
    -Raw `
    -Encoding UTF8

$titleMatch = [regex]::Match(
    $source,
    '(?m)^# ([^\r\n]+)'
)

if (-not $titleMatch.Success) {
    throw "The manuscript title was not found."
}

$title = $titleMatch.Groups[1].Value.Trim()

$body = $source.Substring(
    $titleMatch.Index + $titleMatch.Length
)

# Convert Markdown sections into Word Heading 1
# and subsections into Word Heading 2.

$body = $body -replace `
    '(?m)^##(#{0,4})(?= )', `
    '#$1'

# Remove placeholder-style square brackets around
# completed cover-page information in the export only.

$body = $body -replace `
    '(?m)^(\*\*(?:Authors|Student IDs|Institution):\*\*[ \t]*)\[([^\r\n]+)\][ \t]*\r?$', `
    '$1$2'

# Convert repository-relative evidence hyperlinks
# into portable GitHub hyperlinks.
#
# Pin the links to the verified integrated technical
# implementation, rather than a changing branch.
#
# Image paths remain local so Pandoc embeds them.

$evidenceCommit = `
    "final-review-bonus"

$repositoryUrl = `
    "https://github.com/bahr74/OR-Training-Optimization"

$linkPattern = `
    '(?<!!)\[(?<label>[^\]\r\n]+)\]\((?<target>[^)\r\n]+)\)'

$body = [regex]::Replace(
    $body,
    $linkPattern,
    {
        param($match)

        $label = $match.Groups["label"].Value

        $target = $match.Groups["target"].Value

        if (
            $target.StartsWith("../") -or
            $target -match '^member_[123]\.md$'
        ) {
            $absolute = [System.IO.Path]::GetFullPath(
                (Join-Path $reportDir $target)
            )

            if (-not (Test-Path -LiteralPath $absolute)) {
                throw "Missing manuscript reference: $target"
            }

            $relative = $absolute.Substring(
                $root.Length + 1
            ).Replace('\', '/')

            $url = "$repositoryUrl/blob/$evidenceCommit/$relative"

            return "[$label]($url)"
        }

        return $match.Value
    }
)

$tempPath = Join-Path `
    ([System.IO.Path]::GetTempPath()) `
    ("research_" + [guid]::NewGuid() + ".md")

$utf8 = [System.Text.UTF8Encoding]::new($false)

[System.IO.File]::WriteAllText(
    $tempPath,
    $body,
    $utf8
)


# ============================================
# 2. Convert Markdown into Word
# ============================================

Write-Host "Converting manuscript to Word..."

Push-Location $reportDir

try {

    & $pandoc.Source `
        "--from=markdown+tex_math_dollars-implicit_figures" `
        "--to=docx" `
        "--metadata=title:$title" `
        "--resource-path=." `
        "--output=$docxPath" `
        $tempPath

    if ($LASTEXITCODE -ne 0) {
        throw "Pandoc conversion failed."
    }

}
finally {

    Pop-Location

    Remove-Item `
        -LiteralPath $tempPath `
        -Force `
        -ErrorAction SilentlyContinue

}

if (-not (Test-Path -LiteralPath $docxPath)) {
    throw "The Word document was not generated."
}


# ============================================
# 3. Format the Word document
# ============================================

$word = $null

$document = $null

try {

    Write-Host "Opening Microsoft Word..."

    $word = New-Object -ComObject Word.Application

    $word.Visible = $false

    $word.DisplayAlerts = 0

    $document = $word.Documents.Open($docxPath)


    # ----------------------------------------
    # Page layout
    # ----------------------------------------

    foreach ($section in $document.Sections) {

        # wdPaperA4 = 7

        $section.PageSetup.PaperSize = 7

        $section.PageSetup.TopMargin = 72

        $section.PageSetup.BottomMargin = 72

        $section.PageSetup.LeftMargin = 72

        $section.PageSetup.RightMargin = 72

        $section.PageSetup.HeaderDistance = 30

        $section.PageSetup.FooterDistance = 30

    }


    # ----------------------------------------
    # Body typography
    # ----------------------------------------

    # wdStyleNormal = -1

    $normal = $document.Styles.Item(-1)

    $normal.Font.Name = "Times New Roman"

    $normal.Font.Size = 11

    $normal.Font.Color = 0

    $normal.ParagraphFormat.Alignment = 0

    $normal.ParagraphFormat.LineSpacingRule = 0

    $normal.ParagraphFormat.SpaceAfter = 6

    $normal.ParagraphFormat.WidowControl = -1

    # Additional Pandoc body styles.

    foreach (
        $styleName in @(
            "Body Text",
            "First Paragraph",
            "Compact"
        )
    ) {

        try {

            $style = $document.Styles.Item($styleName)

            $style.Font.Name = "Times New Roman"

            $style.Font.Size = 11

            $style.Font.Color = 0

            $style.ParagraphFormat.SpaceAfter = 6

            $style.ParagraphFormat.LineSpacingRule = 0

        }
        catch {

            # Optional styles differ between Word templates.

            Write-Host "Optional style unavailable: $styleName"

        }

    }


    # ----------------------------------------
    # Main section headings
    # ----------------------------------------

    # wdStyleHeading1 = -2

    $heading1 = $document.Styles.Item(-2)

    $heading1.Font.Name = "Times New Roman"

    $heading1.Font.Size = 14

    $heading1.Font.Bold = -1

    $heading1.Font.Color = 2957584

    $heading1.ParagraphFormat.SpaceBefore = 14

    $heading1.ParagraphFormat.SpaceAfter = 6

    $heading1.ParagraphFormat.KeepWithNext = -1

    $heading1.ParagraphFormat.KeepTogether = -1


    # ----------------------------------------
    # Subsection headings
    # ----------------------------------------

    # wdStyleHeading2 = -3

    $heading2 = $document.Styles.Item(-3)

    $heading2.Font.Name = "Times New Roman"

    $heading2.Font.Size = 12

    $heading2.Font.Bold = -1

    $heading2.Font.Color = 2957584

    $heading2.ParagraphFormat.SpaceBefore = 10

    $heading2.ParagraphFormat.SpaceAfter = 5

    $heading2.ParagraphFormat.KeepWithNext = -1

    $heading2.ParagraphFormat.KeepTogether = -1


    # ----------------------------------------
    # Cover page
    # ----------------------------------------

    $abstract = $null

    foreach ($paragraph in $document.Paragraphs) {

        if (
            $paragraph.Range.Text.Trim() -eq "Abstract"
        ) {

            $abstract = $paragraph

            break

        }

    }

    if ($null -eq $abstract) {
        throw "Abstract heading not found."
    }

    $abstract.Range.ParagraphFormat.PageBreakBefore = -1

    foreach ($paragraph in $document.Paragraphs) {
        if ($paragraph.Range.Text.Trim() -eq 'References and reproducibility') {
            $paragraph.Range.ParagraphFormat.PageBreakBefore = -1
        }
    }

    $coverEnd = $abstract.Range.Start

    foreach ($paragraph in $document.Paragraphs) {

        if ($paragraph.Range.Start -ge $coverEnd) {
            break
        }

        $paragraph.Range.Font.Name = "Times New Roman"

        $paragraph.Range.Font.Size = 12

        $paragraph.Range.Font.Color = 0

        $paragraph.Range.ParagraphFormat.Alignment = 1

        $paragraph.Range.ParagraphFormat.SpaceAfter = 12

    }

    $titleParagraph = $document.Paragraphs.Item(1)

    $titleParagraph.Range.Font.Size = 22

    $titleParagraph.Range.Font.Bold = -1

    $titleParagraph.Range.Font.Color = 2957584

    foreach ($paragraph in $document.Paragraphs) {
        if ($paragraph.Range.Start -ge $coverEnd) { break }
        if ($paragraph.Range.Text -match 'Operations Research in Healthcare') {
            $paragraph.Range.Font.Color = 7832583
            $paragraph.Range.Font.Size = 13
        }
    }

    $titleParagraph.Range.ParagraphFormat.SpaceBefore = 84

    $titleParagraph.Range.ParagraphFormat.SpaceAfter = 32

    $titleParagraph.Range.ParagraphFormat.KeepTogether = -1


    # ----------------------------------------
    # Research tables
    # ----------------------------------------

    foreach ($table in $document.Tables) {

        $table.Range.Font.Name = "Times New Roman"

        $table.Range.Font.Size = 9

        $table.Range.Font.Color = 0

        $table.Range.ParagraphFormat.SpaceAfter = 3

        $table.Range.ParagraphFormat.SpaceBefore = 3

        $table.Range.ParagraphFormat.KeepWithNext = 0

        $table.Range.ParagraphFormat.KeepTogether = -1

        # wdAutoFitWindow = 2

        $table.AutoFitBehavior(2)

        $table.Rows.AllowBreakAcrossPages = 0

        # Repeat the heading row if a table spans pages.

        $table.Rows.Item(1).HeadingFormat = -1

        $table.Rows.Item(1).Range.Font.Bold = -1

        $table.Rows.Item(1).Shading.BackgroundPatternColor = `
            15132390

    }


    # ----------------------------------------
    # Research figures
    # ----------------------------------------

    foreach ($image in $document.InlineShapes) {

        # Preserve original aspect ratio.

        $image.LockAspectRatio = -1

        if ($image.Width -gt 445) {
            $image.Width = 445
        }

        if ($image.Height -gt 490) {
            $image.Height = 490
        }

        $image.Range.ParagraphFormat.Alignment = 1

        $image.Range.ParagraphFormat.KeepWithNext = -1

        $image.Range.ParagraphFormat.SpaceBefore = 6

        $image.Range.ParagraphFormat.SpaceAfter = 3

    }


    # ----------------------------------------
    # Table and figure captions
    # ----------------------------------------

    foreach ($paragraph in $document.Paragraphs) {

        $captionText = $paragraph.Range.Text.Trim()

        if ($captionText -match '^Table \d+\.') {

            $paragraph.Range.Font.Name = "Times New Roman"

            $paragraph.Range.Font.Size = 10

            $paragraph.Range.Font.Color = 0

            $paragraph.Range.ParagraphFormat.KeepWithNext = -1

            $paragraph.Range.ParagraphFormat.KeepTogether = -1

            $paragraph.Range.ParagraphFormat.SpaceBefore = 8

            $paragraph.Range.ParagraphFormat.SpaceAfter = 4

        }

        elseif ($captionText -match '^Figure \d+\.') {

            $paragraph.Range.Font.Name = "Times New Roman"

            $paragraph.Range.Font.Size = 10

            $paragraph.Range.Font.Color = 0

            $paragraph.Range.ParagraphFormat.Alignment = 1

            $paragraph.Range.ParagraphFormat.KeepTogether = -1

            $paragraph.Range.ParagraphFormat.SpaceAfter = 8

        }

    }


    # ----------------------------------------
    # Page numbers
    # ----------------------------------------

    $section = $document.Sections.Item(1)

    $section.PageSetup.DifferentFirstPageHeaderFooter = -1

    # Primary footer = 1.
    # Center-aligned page numbering = 1.

    $footer = $section.Footers.Item(1)

    $footer.Range.Font.Name = "Times New Roman"

    $footer.Range.Font.Size = 10

    $footer.Range.ParagraphFormat.Alignment = 1

    if ($footer.PageNumbers.Count -eq 0) {

        $footer.PageNumbers.Add(
            1,
            $false
        ) | Out-Null

    }


    # ========================================
    # 4. Save Word and export PDF
    # ========================================

    $document.Repaginate()

    $document.Save()

    # wdStatisticPages = 2

    $pages = $document.ComputeStatistics(2)

    $tableCount = $document.Tables.Count
    $figureCount = $document.InlineShapes.Count

}
finally {

    if ($null -ne $document) {

        $document.Close(0)

        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject(
            $document
        )

    }

    if ($null -ne $word) {

        $word.Quit()

        [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject(
            $word
        )

    }

    [GC]::Collect()

    [GC]::WaitForPendingFinalizers()

}

# Isolate PDF export from the formatting process's COM state. The saved DOCX
# is opened read-only by the helper; its native layout and mathematics remain.
Write-Host "Exporting PDF in a fresh PowerShell/Word session..."
& "$PSHOME\powershell.exe" -NoProfile -STA -File `
    (Join-Path $PSScriptRoot 'export_word_pdf.ps1') `
    -InputPath $docxPath -OutputPath $stagedPdfPath
if ($LASTEXITCODE -ne 0) {
    throw 'Native Word PDF export helper failed.'
}
Copy-Item -LiteralPath $stagedPdfPath -Destination $pdfPath -Force
Remove-Item -LiteralPath $stagedPdfPath -Force

if (-not (Test-Path -LiteralPath $pdfPath)) {
    throw "PDF export did not complete."
}

Write-Host "FINAL RESEARCH PAPER GENERATED"
Write-Host "Word document: $docxPath"
Write-Host "PDF document:  $pdfPath"
Write-Host "Page count:    $pages"
Write-Host "Tables:        $tableCount"
Write-Host "Figures:       $figureCount"

