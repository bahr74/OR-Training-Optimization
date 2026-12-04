
"""Generate the final academic research presentation."""

import csv
import re
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]

REPORT = ROOT / "report" / "final_paper.md"

TABLES = ROOT / "results" / "tables" / "member_3"

FIGURES = ROOT / "results" / "figures"

OUTPUT = (
    ROOT
    / "report"
    / "exports"
    / "Project_Presentation.pptx"
)

WIDTH = 13.333
HEIGHT = 7.5

NAVY = "12263D"
TEAL = "087B75"
ACCENT = "149B93"
BLUE = "536F93"
BACKGROUND = "F5F7FA"
WHITE = "FFFFFF"
TEXT = "24364B"
MUTED = "64748B"
BORDER = "DDE4ED"
PALE_TEAL = "E0EFEE"

FONT = "Arial"


def rgb(value):
    """Convert a hexadecimal color to a PowerPoint RGB color."""

    return RGBColor.from_string(value)


def read_csv(path):
    """Read recorded numerical research evidence."""

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError(f"Empty research table: {path}")

    return rows


def indexed_rows(rows):
    """Index unique experimental scenario identifiers."""

    indexed = {}

    for row in rows:

        scenario = row["scenario_id"]

        if scenario in indexed:
            raise ValueError(f"Duplicate scenario: {scenario}")

        indexed[scenario] = row

    return indexed


def metadata_value(manuscript, label):
    """Extract cover-page information from the manuscript."""

    pattern = rf"(?m)^\*\*{re.escape(label)}:\*\*\s*(.+)$"

    match = re.search(pattern, manuscript)

    if not match:
        raise ValueError(f"Missing manuscript field: {label}")

    return match.group(1).strip().strip("[]")


def rectangle(
    slide,
    x,
    y,
    width,
    height,
    color,
):
    """Add a simple filled rectangular shape."""

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)

    shape.line.fill.background()

    return shape


def text(
    slide,
    value,
    x,
    y,
    width,
    height,
    size=20,
    color=TEXT,
    bold=False,
    align=PP_ALIGN.LEFT,
):
    """Add editable text with explicit typography."""

    shape = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    frame = shape.text_frame

    frame.clear()
    frame.word_wrap = True

    frame.margin_left = Inches(0)
    frame.margin_right = Inches(0)
    frame.margin_top = Inches(0)
    frame.margin_bottom = Inches(0)

    paragraph = frame.paragraphs[0]

    paragraph.text = str(value)

    paragraph.alignment = align

    paragraph.font.name = FONT
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = rgb(color)

    paragraph.space_after = Pt(0)

    return shape


def notes(slide, content):
    """Attach presenter notes to the current slide."""

    slide.notes_slide.notes_text_frame.text = content


def new_slide(
    presentation,
    title,
    section,
    source="",
):
    """Create a consistent academic slide layout."""

    slide = presentation.slides.add_slide(
        presentation.slide_layouts[6]
    )

    slide.background.fill.solid()

    slide.background.fill.fore_color.rgb = rgb(
        BACKGROUND
    )

    rectangle(
        slide,
        0,
        0,
        WIDTH,
        0.09,
        ACCENT,
    )

    text(
        slide,
        section.upper(),
        0.55,
        0.28,
        12.2,
        0.27,
        size=11,
        bold=True,
        color=TEAL,
    )

    text(
        slide,
        title,
        0.55,
        0.70,
        12.2,
        0.70,
        size=30,
        bold=True,
        color=NAVY,
    )

    rectangle(
        slide,
        0.55,
        1.45,
        12.23,
        0.025,
        BORDER,
    )

    rectangle(
        slide,
        0.55,
        6.93,
        12.23,
        0.025,
        BORDER,
    )

    text(
        slide,
        source,
        0.55,
        7.03,
        11.4,
        0.24,
        size=9,
        color=MUTED,
    )

    text(
        slide,
        str(len(presentation.slides)),
        12.05,
        7.02,
        0.65,
        0.30,
        size=10,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )

    return slide


def bullet_block(
    slide,
    items,
    x,
    y,
    width,
    spacing=0.82,
    size=20,
):
    """Add vertically spaced, editable bullet text."""

    for index, item in enumerate(items):

        current_y = y + index * spacing

        rectangle(
            slide,
            x,
            current_y + 0.12,
            0.075,
            0.075,
            ACCENT,
        )

        text(
            slide,
            item,
            x + 0.23,
            current_y,
            width - 0.23,
            spacing - 0.06,
            size=size,
        )


def panel(
    slide,
    heading,
    body,
    x,
    y,
    width,
    height,
):
    """Add a compact information panel."""

    rectangle(
        slide,
        x,
        y,
        width,
        height,
        WHITE,
    )

    rectangle(
        slide,
        x,
        y,
        0.07,
        height,
        ACCENT,
    )

    text(
        slide,
        heading,
        x + 0.25,
        y + 0.22,
        width - 0.5,
        0.55,
        size=20,
        color=TEAL,
        bold=True,
    )

    text(
        slide,
        body,
        x + 0.25,
        y + 0.90,
        width - 0.5,
        height - 1.05,
        size=18,
    )


def metric(
    slide,
    value,
    label,
    x,
    y,
    width,
    height=1.6,
):
    """Highlight a verified numerical result."""

    rectangle(
        slide,
        x,
        y,
        width,
        height,
        WHITE,
    )

    text(
        slide,
        value,
        x + 0.18,
        y + 0.17,
        width - 0.36,
        0.73,
        size=32,
        bold=True,
        color=TEAL,
    )

    text(
        slide,
        label,
        x + 0.18,
        y + 0.99,
        width - 0.36,
        height - 1.05,
        size=15,
        color=MUTED,
    )


def callout(
    slide,
    value,
    y=6.03,
):
    """Add the principal takeaway near the slide bottom."""

    rectangle(
        slide,
        0.55,
        y,
        12.23,
        0.70,
        PALE_TEAL,
    )

    text(
        slide,
        value,
        0.77,
        y + 0.12,
        11.79,
        0.52,
        size=17,
        color=NAVY,
        bold=True,
    )


def table(
    slide,
    headers,
    rows,
    x,
    y,
    widths,
    row_height=0.53,
    size=16,
):
    """Create a native, editable PowerPoint table."""

    if any(len(row) != len(headers) for row in rows):
        raise ValueError("Inconsistent table dimensions.")

    total_width = sum(widths)

    total_height = row_height * (len(rows) + 1)

    shape = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(x),
        Inches(y),
        Inches(total_width),
        Inches(total_height),
    )

    result = shape.table

    for index, width in enumerate(widths):

        result.columns[index].width = Inches(width)

    for index in range(len(rows) + 1):

        result.rows[index].height = Inches(
            row_height
        )

    values = [headers] + rows

    for row_index, row in enumerate(values):

        for column_index, value in enumerate(row):

            cell = result.cell(
                row_index,
                column_index,
            )

            cell.fill.solid()

            if row_index == 0:
                color = NAVY
                foreground = WHITE

            else:
                color = (
                    WHITE
                    if row_index % 2
                    else "EAF0F5"
                )

                foreground = TEXT

            cell.fill.fore_color.rgb = rgb(color)

            cell.vertical_anchor = (
                MSO_ANCHOR.MIDDLE
            )

            cell.margin_left = Inches(0.11)
            cell.margin_right = Inches(0.11)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)

            frame = cell.text_frame

            frame.clear()
            frame.word_wrap = True

            paragraph = frame.paragraphs[0]

            paragraph.text = str(value)

            paragraph.font.name = FONT
            paragraph.font.size = Pt(size)

            paragraph.font.bold = (
                row_index == 0
            )

            paragraph.font.color.rgb = rgb(
                foreground
            )

            paragraph.alignment = (
                PP_ALIGN.LEFT
                if column_index == 0
                else PP_ALIGN.CENTER
            )

            paragraph.space_after = Pt(0)

    return result


def picture(
    slide,
    path,
    x,
    y,
    width,
    height,
):
    """Fit a recorded research image without stretching it."""

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    with Image.open(path) as image:

        image_width, image_height = image.size

    scale = min(
        width / image_width,
        height / image_height,
    )

    fitted_width = image_width * scale

    fitted_height = image_height * scale

    return slide.shapes.add_picture(
        str(path),
        Inches(
            x + (width - fitted_width) / 2
        ),
        Inches(
            y + (height - fitted_height) / 2
        ),
        width=Inches(fitted_width),
        height=Inches(fitted_height),
    )


def number(row, field):
    """Read a numerical field from a recorded result."""

    return float(row[field])


def retained(candidate, reference, field):
    """Calculate the percentage of a reference metric retained."""

    denominator = number(
        reference,
        field,
    )

    if denominator <= 0:
        raise ValueError(
            f"Nonpositive reference for {field}"
        )

    return (
        100
        * number(candidate, field)
        / denominator
    )


def change(candidate, reference, field):
    """Calculate a signed percentage change."""

    return retained(
        candidate,
        reference,
        field,
    ) - 100


def main():

    manuscript = REPORT.read_text(
        encoding="utf-8-sig"
    )

    authors = metadata_value(
        manuscript,
        "Authors",
    )

    student_ids = metadata_value(
        manuscript,
        "Student IDs",
    )

    institution = metadata_value(
        manuscript,
        "Institution",
    )

    primary = indexed_rows(
        read_csv(
            TABLES / "primary_results.csv"
        )
    )

    summary = indexed_rows(
        read_csv(
            TABLES / "comparison_summary.csv"
        )
    )

    validation = read_csv(
        TABLES / "solver_validation.csv"
    )

    if len(primary) != 10:
        raise ValueError(
            "Expected 10 primary result records."
        )

    if len(summary) != 40:
        raise ValueError(
            "Expected 40 comparative scenarios."
        )

    if len(validation) != 24:
        raise ValueError(
            "Expected 24 validation trials."
        )

    presentation = Presentation()

    presentation.slide_width = Inches(WIDTH)

    presentation.slide_height = Inches(HEIGHT)

    presentation.core_properties.title = (
        "Optimal Training Load and Fatigue Management"
    )

    presentation.core_properties.author = authors

    presentation.core_properties.subject = (
        "Operations Research in Healthcare"
    )

    member3_source = (
        "Source: Member 3 recorded experiments | "
        "results/tables/member_3/"
    )

    # =========================================
    # Slide 1: Title
    # =========================================

    slide = presentation.slides.add_slide(
        presentation.slide_layouts[6]
    )

    slide.background.fill.solid()

    slide.background.fill.fore_color.rgb = rgb(
        NAVY
    )

    rectangle(
        slide,
        0.7,
        0.65,
        1.3,
        0.07,
        ACCENT,
    )

    text(
        slide,
        institution.upper(),
        0.7,
        0.95,
        11.9,
        0.55,
        size=18,
        color="A7DBD7",
        bold=True,
    )

    text(
        slide,
        "Optimal Training Load\n"
        "and Fatigue Management",
        0.7,
        1.70,
        12,
        1.65,
        size=38,
        color=WHITE,
        bold=True,
    )

    text(
        slide,
        "A Constrained Optimal Control "
        "Approach Using SLSQP",
        0.7,
        3.48,
        11.9,
        0.85,
        size=23,
        color="DCE5EE",
    )

    text(
        slide,
        "Operations Research in Healthcare",
        0.7,
        4.53,
        12,
        0.48,
        size=19,
        color="A7DBD7",
        bold=True,
    )

    text(
        slide,
        authors,
        0.7,
        5.23,
        11.9,
        0.70,
        size=18,
        color=WHITE,
    )

    text(
        slide,
        student_ids,
        0.7,
        6.00,
        11.9,
        0.40,
        size=14,
        color="DCE5EE",
    )

    text(
        slide,
        "Academic year 2026/2027",
        0.7,
        6.72,
        11.9,
        0.30,
        size=13,
        color="A7DBD7",
    )

    notes(
        slide,
        "Introduce the three team members and the "
        "research question. Explain that the study "
        "extends an existing mathematical training "
        "optimization model. Emphasize that the "
        "evidence is numerical and simulation-based."
    )

    # =========================================
    # Slide 2: Research problem
    # =========================================

    slide = new_slide(
        presentation,
        "The research problem",
        "Motivation",
        "Yang and Lin (2025), Section 1.",
    )

    panel(
        slide,
        "Fitness",
        "Training increases the positive "
        "contribution to modeled performance.",
        0.55,
        1.78,
        5.95,
        2.25,
    )

    panel(
        slide,
        "Fatigue",
        "Training also creates a negative "
        "contribution that accumulates and decays.",
        6.78,
        1.78,
        6.0,
        2.25,
    )

    text(
        slide,
        "Research question",
        0.55,
        4.38,
        12.2,
        0.48,
        size=23,
        bold=True,
        color=NAVY,
    )

    text(
        slide,
        "How can training load be optimized while "
        "respecting fatigue, recovery and gradual "
        "load-change requirements?",
        0.55,
        4.98,
        12.2,
        0.90,
        size=25,
    )

    callout(
        slide,
        "A dynamic scheduling problem with "
        "competing performance and workload goals.",
    )

    notes(
        slide,
        "Member 1. Describe training load as "
        "the decision variable, and fitness and "
        "fatigue as dynamic states. Explain that "
        "maximizing exercise intensity alone is "
        "not equivalent to maximizing terminal "
        "performance."
    )

    # =========================================
    # Slide 3: Original study
    # =========================================

    slide = new_slide(
        presentation,
        "Original paper and research gap",
        "Reference study",
        "DOI: 10.32604/cmes.2025.064459",
    )

    panel(
        slide,
        "Original study",
        "Yi Yang and Che-Yu Lin (2025).\n"
        "Optimal Control Theory with a "
        "fitness-fatigue model.\n"
        "Forward-Backward Sweep Method.",
        0.55,
        1.78,
        5.95,
        3.72,
    )

    panel(
        slide,
        "Proposed extension",
        "Explicit accumulated-fatigue ceilings.\n"
        "Prescribed recovery-day restrictions.\n"
        "Maximum consecutive daily load changes.",
        6.78,
        1.78,
        6.0,
        3.72,
    )

    callout(
        slide,
        "Preserve the original model and objective; "
        "extend the feasible region restrictions.",
    )

    notes(
        slide,
        "Member 1. Identify the 2025 reference. "
        "Distinguish the model, the optimal-control "
        "framework and the FBSM numerical algorithm. "
        "The research gap is the absence of the "
        "three explicit intermediate scheduling "
        "restrictions investigated in our extension."
    )

    # =========================================
    # Slide 4: Mathematical model
    # =========================================

    slide = new_slide(
        presentation,
        "Fitness-fatigue mathematical model",
        "Mathematical formulation",
        "Yang and Lin (2025), Eqs. (4)-(8).",
    )

    text(
        slide,
        "df/dt = −f/τ₁ + k₁w\n"
        "du/dt = −u/τ₂ + k₂w\n"
        "p(t) = f(t) − u(t)",
        0.65,
        1.85,
        6.1,
        2.0,
        size=30,
        color=NAVY,
    )

    text(
        slide,
        "Maximize terminal performance "
        "minus squared-load penalty.",
        0.65,
        4.05,
        6.1,
        0.82,
        size=22,
        bold=True,
    )

    text(
        slide,
        "J = f(T) − u(T) − A∫w(t)² dt",
        0.65,
        5.05,
        6.1,
        0.65,
        size=24,
        color=TEAL,
    )

    table(
        slide,
        ["Parameter", "Athlete 1", "Athlete 2"],
        [
            ["Fitness decay", "25 days", "30 days"],
            ["Fatigue decay", "10 days", "5 days"],
            ["Fitness gain", "1", "1"],
            ["Fatigue gain", "2", "2"],
            ["Horizon", "128 days", "128 days"],
            ["Penalty A", "0.0003", "0.0003"],
        ],
        6.95,
        1.85,
        [2.3, 1.75, 1.75],
        row_height=0.59,
        size=15,
    )

    callout(
        slide,
        "Training load is bounded between 0 and 100 "
        "percentage points in the primary experiments.",
    )

    notes(
        slide,
        "Member 1. Define f as fitness, u as "
        "fatigue, and w as training load. Explain "
        "that the performance offset is zero in the "
        "primary scenarios. The objective integrates "
        "squared load over the complete 128-day "
        "horizon. Both states use arbitrary units."
    )

    # =========================================
    # Slide 5: Data and verification
    # =========================================

    slide = new_slide(
        presentation,
        "Source data and model verification",
        "Numerical foundation",
        "Source: Member 1 data audit and verification experiments.",
    )

    metric(
        slide,
        "21",
        "Supplementary worksheets",
        0.55,
        1.78,
        3.15,
    )

    metric(
        slide,
        "2,709",
        "Simulated source records",
        0.55,
        3.60,
        3.15,
    )

    picture(
        slide,
        FIGURES
        / "member_1"
        / "athlete_1_verification_constant50.png",
        3.95,
        1.65,
        8.83,
        4.18,
    )

    callout(
        slide,
        "Independent analytical state checks agreed "
        "within approximately 9.1 × 10⁻¹³ a.u.",
    )

    notes(
        slide,
        "Member 1. Explain that all source data "
        "are simulated, not measured athlete data. "
        "Describe exact propagation on 128 effective "
        "daily intervals and the independent "
        "constant-load verification. Source "
        "discrepancies were preserved and documented."
    )

    # =========================================
    # Slide 6: Baseline methodology
    # =========================================

    slide = new_slide(
        presentation,
        "Traditional training and original FBSM",
        "Baseline methodology",
        "Source: Member 2 baseline implementation.",
    )

    panel(
        slide,
        "Traditional schedule",
        "100% load for the first 120 days.\n"
        "Eight-day taper ending at 30%.\n"
        "Total load: 12,485 pp·day.",
        0.55,
        1.80,
        5.95,
        3.8,
    )

    panel(
        slide,
        "Forward-Backward Sweep",
        "1. Forward state simulation.\n"
        "2. Backward adjoint calculation.\n"
        "3. Projected control update.\n"
        "4. Relaxation and convergence check.",
        6.78,
        1.80,
        6.0,
        3.8,
    )

    callout(
        slide,
        "Both methods reuse the same exact "
        "fitness-fatigue simulator.",
    )

    notes(
        slide,
        "Member 2. Explain the traditional taper "
        "and the difference between a fixed "
        "schedule and an optimized schedule. "
        "Describe the discrete FBSM forward and "
        "backward sweeps. Initial load is 50%, "
        "relaxation is 0.5, tolerance is 1e-6, "
        "and the iteration limit is 500."
        " Continuous S25 diagnostics use the explicit competition horizon T=128 days; "
        "the corrected midpoint reference does not alter these optimized schedules."
    )

    # =========================================
    # Slide 7: Baseline results
    # =========================================

    slide = new_slide(
        presentation,
        "Original optimization results",
        "Baseline evidence",
        "Source: primary_results.csv and Member 2 validation.",
    )

    baseline_rows = []

    for athlete in ("athlete_1", "athlete_2"):

        for suffix, label in (
            ("traditional", "Traditional"),
            ("fbsm_original", "Original FBSM"),
        ):

            row = primary[
                f"{athlete}_{suffix}"
            ]

            baseline_rows.append(
                [
                    athlete.replace("_", " ").title(),
                    label,
                    f"{number(row, 'final_performance'):.2f}",
                    f"{number(row, 'cumulative_load'):.2f}",
                    f"{number(row, 'training_efficiency'):.4f}",
                ]
            )

    table(
        slide,
        [
            "Athlete",
            "Method",
            "Performance",
            "Total load",
            "Efficiency",
        ],
        baseline_rows,
        0.55,
        1.85,
        [1.8, 3.0, 2.5, 2.5, 2.43],
        row_height=0.76,
        size=17,
    )

    callout(
        slide,
        "All eight original FBSM scenarios "
        "converged in 31–32 iterations.",
    )

    notes(
        slide,
        "Member 2. Compare the original FBSM "
        "with traditional training. FBSM improves "
        "terminal modeled performance and reduces "
        "cumulative load in both primary scenarios. "
        "The local model does not exactly reproduce "
        "the publisher's traditional trajectories."
    )

    # =========================================
    # Slide 8: Proposed constraints
    # =========================================

    slide = new_slide(
        presentation,
        "Three additional optimization constraints",
        "Proposed improvement",
        "Source: Member 3 constrained formulation.",
    )

    panel(
        slide,
        "1. Fatigue ceiling",
        "u(t) ≤ Umax\n\n"
        "Limit accumulated modeled fatigue "
        "throughout the training horizon.",
        0.55,
        1.80,
        3.93,
        3.55,
    )

    panel(
        slide,
        "2. Recovery days",
        "w[d − 1] ≤ Wr\n\n"
        "Restrict training load on fixed "
        "prescribed recovery days.",
        4.70,
        1.80,
        3.93,
        3.55,
    )

    panel(
        slide,
        "3. Daily change",
        "|w[i+1] − w[i]| ≤ Dmax\n\n"
        "Restrict both increases and decreases "
        "between consecutive daily loads.",
        8.85,
        1.80,
        3.93,
        3.55,
    )

    callout(
        slide,
        "The original fitness-fatigue dynamics "
        "and optimization objective remain unchanged.",
    )

    notes(
        slide,
        "Member 3. Explain each additional "
        "restriction. Fatigue ceilings are "
        "investigated relative to theoretical "
        "equilibrium under maximum load. "
        "Recovery dates are fixed and day numbering "
        "is one-based. Daily changes are measured "
        "in percentage points, not relative percentages."
    )

    # =========================================
    # Slide 9: SLSQP formulation
    # =========================================

    slide = new_slide(
        presentation,
        "Why use SLSQP?",
        "Numerical optimization",
        "Source: src/improvement.py and Member 3 report.",
    )

    text(
        slide,
        "Exact state-response matrices",
        0.65,
        1.80,
        6.0,
        0.45,
        size=22,
        color=NAVY,
        bold=True,
    )

    text(
        slide,
        "f = cf + Fw\n"
        "u = cu + Uw",
        0.65,
        2.40,
        6.0,
        1.00,
        size=29,
        color=TEAL,
    )

    text(
        slide,
        "Discrete objective",
        0.65,
        3.65,
        6.0,
        0.45,
        size=22,
        color=NAVY,
        bold=True,
    )

    text(
        slide,
        "J = c + gᵀw − A Σ hᵢwᵢ²",
        0.65,
        4.27,
        6.0,
        0.80,
        size=25,
        color=TEAL,
    )

    bullet_block(
        slide,
        [
            "Analytical objective gradients.",
            "Linear inequalities and interval bounds.",
            "Strictly concave objective.",
            "Convex feasible region.",
            "Independent solution verification.",
        ],
        6.85,
        1.92,
        5.9,
        spacing=0.72,
        size=19,
    )

    callout(
        slide,
        "The feasible discrete problem has a unique "
        "global maximizer.",
    )

    notes(
        slide,
        "Member 3. Explain exact interval state "
        "propagation and the affine response "
        "matrices. The Hessian of the objective is "
        "negative definite because A and the interval "
        "widths are positive. SLSQP minimizes the "
        "negative objective. Convexity establishes "
        "uniqueness of the mathematical optimum, "
        "not an independent optimality certificate "
        "for every returned numerical solution."
    )

    # =========================================
    # Slide 10: Numerical validation
    # =========================================

    slide = new_slide(
        presentation,
        "Independent numerical validation",
        "Verification",
        "Source: solver_validation.csv and regression tests.",
    )

    metric(
        slide,
        "24/24",
        "Cross-solver trials passed",
        0.55,
        1.78,
        3.9,
    )

    metric(
        slide,
        "40/40",
        "Comparative scenarios accepted",
        4.71,
        1.78,
        3.9,
    )

    metric(
        slide,
        "255",
        "Passing regression tests",
        8.87,
        1.78,
        3.91,
    )

    error_rows = []

    for label, field in (
        ("Control error (pp)", "control_error"),
        ("Objective error", "objective_error"),
        ("Performance error", "performance_error"),
    ):

        fbsm_error = max(
            float(row[f"fbsm_{field}"])
            for row in validation
        )

        slsqp_error = max(
            float(row[f"slsqp_{field}"])
            for row in validation
        )

        error_rows.append(
            [
                label,
                f"{fbsm_error:.2e}",
                f"{slsqp_error:.2e}",
            ]
        )

    table(
        slide,
        ["Maximum error", "FBSM", "SLSQP"],
        error_rows,
        0.55,
        3.65,
        [6.23, 3.0, 3.0],
        row_height=0.51,
        size=17,
    )

    callout(
        slide,
        "Agreement with the independent analytical "
        "solution under the original formulation.",
    )

    notes(
        slide,
        "Member 3. Explain eight original-problem "
        "configurations with three repetitions "
        "each. Compare both numerical algorithms "
        "with the independent discrete analytical "
        "optimum. The full regression suite retains "
        "one strict expected source-reproduction "
        "failure. FBSM was faster in seven of "
        "eight original-problem timing comparisons."
    )

    # =========================================
    # Slide 11: Comparative results
    # =========================================

    slide = new_slide(
        presentation,
        "Primary constrained optimization results",
        "Comparative analysis",
        member3_source,
    )

    comparison_rows = []

    for athlete in ("athlete_1", "athlete_2"):

        original = primary[
            f"{athlete}_fbsm_original"
        ]

        moderate = primary[
            f"{athlete}_combined_moderate"
        ]

        for label, field in (
            ("Final performance", "final_performance"),
            ("Maximum fatigue", "max_fatigue"),
            ("Cumulative load", "cumulative_load"),
        ):

            comparison_rows.append(
                [
                    athlete.replace("_", " ").title(),
                    label,
                    f"{number(original, field):.2f}",
                    f"{number(moderate, field):.2f}",
                    f"{change(moderate, original, field):+.2f}%",
                ]
            )

    table(
        slide,
        [
            "Athlete",
            "Metric",
            "FBSM",
            "Moderate",
            "Change",
        ],
        comparison_rows,
        0.55,
        1.78,
        [1.65, 3.6, 2.3, 2.3, 2.38],
        row_height=0.53,
        size=16,
    )

    callout(
        slide,
        "Lower accumulated fatigue comes with "
        "a measurable terminal-performance cost.",
    )

    notes(
        slide,
        "Member 3. Explain that the moderate "
        "configuration imposes an 80% reference "
        "fatigue ceiling, recovery every seventh "
        "day at no more than 20%, and a maximum "
        "daily change of 30 percentage points. "
        "The additional constraints reduce the "
        "original feasible region, so a decrease "
        "in the optimized original objective "
        "is expected."
    )

    # =========================================
    # Slide 12: Individual constraint sensitivity
    # =========================================

    slide = new_slide(
        presentation,
        "Individual constraint sensitivity",
        "Sensitivity analysis",
        member3_source,
    )

    sensitivity_rows = []

    for label, suffix in (
        ("80% fatigue ceiling", "fatigue_80"),
        ("Weekly recovery at 20%", "recovery_7d_20pct"),
        ("30 pp daily-change limit", "daily_change_30"),
        ("10 pp daily-change limit", "daily_change_10"),
    ):

        values = [label]

        for athlete in ("athlete_1", "athlete_2"):

            reference = summary[
                f"{athlete}_slsqp_original"
            ]

            candidate = summary[
                f"{athlete}_{suffix}"
            ]

            values.append(
                f"{retained(candidate, reference, 'final_performance'):.2f}%"
            )

        sensitivity_rows.append(values)

    table(
        slide,
        [
            "Constraint configuration",
            "Athlete 1",
            "Athlete 2",
        ],
        sensitivity_rows,
        0.55,
        1.85,
        [6.23, 3.0, 3.0],
        row_height=0.68,
        size=18,
    )

    text(
        slide,
        "Values represent final performance retained "
        "relative to original SLSQP.",
        0.60,
        5.43,
        12.1,
        0.43,
        size=15,
        color=MUTED,
    )

    callout(
        slide,
        "Daily-change restrictions preserve most "
        "performance but barely reduce peak fatigue.",
    )

    notes(
        slide,
        "Member 3. Contrast the effects of "
        "individual restrictions. Recovery-only "
        "schedules can create abrupt transitions "
        "of 80 to 100 percentage points. "
        "Daily-change restrictions are comparatively "
        "inexpensive in performance terms, but "
        "do not independently achieve substantial "
        "peak-fatigue reductions."
    )

    # =========================================
    # Slide 13: Trade-offs
    # =========================================

    slide = new_slide(
        presentation,
        "Observed performance-fatigue trade-offs",
        "Decision analysis",
        "Source: Member 3 performance-fatigue figures.",
    )

    for athlete, x in (
        ("athlete_1", 0.55),
        ("athlete_2", 6.78),
    ):

        picture(
            slide,
            FIGURES
            / "member_3"
            / f"{athlete}_performance_fatigue_tradeoff.png",
            x,
            1.70,
            6.0,
            4.15,
        )

    callout(
        slide,
        "No single configuration is universally "
        "best without defined decision priorities.",
    )

    notes(
        slide,
        "Member 3. Explain both normalized axes "
        "and compare the original, fatigue-only, "
        "recovery-only, daily-change and combined "
        "solutions. These are observed trade-off "
        "points, not a mathematically established "
        "Pareto frontier. Combined moderate and "
        "strict fatigue ceilings are slack at "
        "their respective optimized solutions."
    )

    # =========================================
    # Slide 14: Healthcare relevance
    # =========================================

    slide = new_slide(
        presentation,
        "Healthcare relevance and limitations",
        "Research discussion",
        "Source: Final manuscript, Sections 9 and 10.",
    )

    panel(
        slide,
        "Potential applications",
        "Supervised exercise scheduling.\n"
        "Rehabilitation workload planning.\n"
        "Explicit recovery requirements.\n"
        "Quantitative decision support.",
        0.55,
        1.80,
        5.95,
        3.85,
    )

    panel(
        slide,
        "Important limitations",
        "Simulated rather than patient data.\n"
        "Simplified linear state dynamics.\n"
        "Exploratory fatigue thresholds.\n"
        "No clinical outcome validation.",
        6.78,
        1.80,
        6.0,
        3.85,
    )

    callout(
        slide,
        "The methodology illustrates a scheduling "
        "framework, not a validated clinical prescription.",
    )

    notes(
        slide,
        "Shared discussion. Explain the potential "
        "transfer to supervised exercise and "
        "rehabilitation scheduling. Do not claim "
        "injury prevention, patient benefit or "
        "physiological validation. Clinical "
        "application would require independently "
        "calibrated parameters, validated constraints "
        "and prospective outcome evaluation."
    )

    # =========================================
    # Slide 15: Conclusions and contributions
    # =========================================

    slide = new_slide(
        presentation,
        "Conclusion and individual contributions",
        "Research conclusion",
        "Reference: Yang and Lin (2025) | DOI: 10.32604/cmes.2025.064459",
    )

    text(
        slide,
        "Key conclusion",
        0.55,
        1.80,
        12.2,
        0.50,
        size=22,
        bold=True,
        color=NAVY,
    )

    text(
        slide,
        "Constrained optimization provides a "
        "flexible framework for enforcing scheduling "
        "requirements and quantifying their costs.",
        0.55,
        2.40,
        12.2,
        1.10,
        size=25,
        color=TEAL,
        bold=True,
    )

    table(
        slide,
        ["Contributor", "Individual technical responsibility"],
        [
            [
                "Member 1",
                "Model, data preparation and simulator validation",
            ],
            [
                "Member 2",
                "Traditional baseline and original FBSM",
            ],
            [
                "Member 3",
                "Constrained SLSQP and comparative evaluation",
            ],
        ],
        0.55,
        3.80,
        [2.5, 9.73],
        row_height=0.53,
        size=16,
    )

    text(
        slide,
        "Thank you — Questions and discussion",
        0.55,
        6.25,
        12.2,
        0.45,
        size=23,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    notes(
        slide,
        "Summarize the individual contributions. "
        "Emphasize the difference between "
        "numerical solver validation and clinical "
        "validation. The principal contribution "
        "is explicit constraint handling and "
        "quantitative trade-off analysis, rather "
        "than unconditional performance or runtime "
        "superiority. Invite questions."
    )

    # =========================================
    # Export and basic structural verification
    # =========================================

    if len(presentation.slides) != 15:
        raise RuntimeError(
            "Unexpected presentation slide count."
        )

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    presentation.save(str(OUTPUT))

    with ZipFile(OUTPUT) as archive:

        damaged = archive.testzip()

        if damaged:
            raise RuntimeError(
                f"Damaged PowerPoint entry: {damaged}"
            )

    reopened = Presentation(str(OUTPUT))

    if len(reopened.slides) != 15:
        raise RuntimeError(
            "Saved presentation has an "
            "incorrect slide count."
        )

    print("=" * 60)

    print("FINAL RESEARCH PRESENTATION GENERATED")

    print("=" * 60)

    print(f"Output: {OUTPUT}")

    print(f"Slides: {len(reopened.slides)}")

    print(
        "Speaker notes:",
        sum(
            slide.has_notes_slide
            for slide in reopened.slides
        ),
    )

    print(
        "File size:",
        f"{OUTPUT.stat().st_size:,} bytes",
    )

    print("PowerPoint archive integrity: passed")

    print("=" * 60)


if __name__ == "__main__":

    main()
