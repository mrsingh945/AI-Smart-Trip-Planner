import re 
from reportlab.platypus import Image as PDFImage, Spacer, Paragraph
from reportlab.lib.units import inch
from io import BytesIO

from utils.pdf_visuals import (
    fetch_destination_image,
    capture_folium_map
)
from io import BytesIO
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)


# ----------------------------------
# PDF COLOR THEME
# ----------------------------------

NAVY = colors.HexColor("#17365D")
BLUE = colors.HexColor("#2878B5")
LIGHT_BLUE = colors.HexColor("#EAF2F8")
LIGHT_GREY = colors.HexColor("#F4F6F8")
DARK_GREY = colors.HexColor("#444444")
GREEN = colors.HexColor("#27865C")


# ----------------------------------
# FORMAT ITINERARY TEXT
# ----------------------------------


def format_itinerary(itinerary, styles):

    elements = []

    lines = str(itinerary).splitlines()

    for line in lines:

        line = line.strip()

        if not line:
            elements.append(Spacer(1, 5))
            continue

        if line.startswith("```"):
            continue

        # Horizontal separator
        if line in ["---", "***", "___"]:
            elements.append(
                HRFlowable(
                    width="100%",
                    thickness=0.5,
                    color=colors.lightgrey
                )
            )
            continue

        # Remove existing HTML tags from AI output
        line = re.sub(
            r"<[^>]*>",
            "",
            line
        )

        # Escape special HTML characters
        line = escape(line)

        # Convert Markdown bold
        line = re.sub(
            r"\*\*(.*?)\*\*",
            r"<b>\1</b>",
            line
        )

        # Convert Markdown italic
        line = re.sub(
            r"(?<!\*)\*([^*]+)\*(?!\*)",
            r"<i>\1</i>",
            line
        )

        # Headings
        if line.startswith("### "):
            elements.append(
                Paragraph(line[4:], styles["DayHeading"])
            )

        elif line.startswith("## "):
            elements.append(
                Paragraph(line[3:], styles["SectionHeading"])
            )

        elif line.startswith("# "):
            elements.append(
                Paragraph(line[2:], styles["DayHeading"])
            )

        # Bullet points
        elif line.startswith(("- ", "* ")):
            elements.append(
                Paragraph(
                    "• " + line[2:],
                    styles["BulletCustom"]
                )
            )

        # Normal paragraphs
        else:
            elements.append(
                Paragraph(
                    line,
                    styles["BodyCustom"]
                )
            )

    return elements



# ----------------------------------
# PAGE HEADER AND FOOTER
# ----------------------------------

def add_page_design(canvas, doc):

    canvas.saveState()

    page_width, page_height = A4

    # Header line
    canvas.setStrokeColor(LIGHT_BLUE)
    canvas.setLineWidth(1)

    canvas.line(
        18 * mm,
        page_height - 17 * mm,
        page_width - 18 * mm,
        page_height - 17 * mm
    )

    # Footer line
    canvas.line(
        18 * mm,
        15 * mm,
        page_width - 18 * mm,
        15 * mm
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(DARK_GREY)

    canvas.drawString(
        18 * mm,
        10 * mm,
        "AI Smart Trip Planner | Your Travel Report"
    )

    canvas.drawRightString(
        page_width - 18 * mm,
        10 * mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# ----------------------------------
# GENERATE PROFESSIONAL TRIP PDF
# ----------------------------------

def generate_trip_pdf(
    trip_details,
    itinerary,
    budget_data,
    route_map_result=None
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=24 * mm,
        bottomMargin=23 * mm,
        title="AI Smart Trip Planner Report",
        author="AI Smart Trip Planner"
    )

    styles = getSampleStyleSheet()

    # ----------------------------------
    # CUSTOM STYLES
    # ----------------------------------

    styles.add(ParagraphStyle(
        name="MainTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=32,
        textColor=colors.white,
        alignment=TA_CENTER,
        spaceAfter=10
    ))

    styles.add(ParagraphStyle(
        name="SubtitleCustom",
        parent=styles["Normal"],
        fontSize=11,
        leading=16,
        textColor=colors.white,
        alignment=TA_CENTER
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=21,
        textColor=NAVY,
        spaceBefore=15,
        spaceAfter=10
    ))

    styles.add(ParagraphStyle(
        name="DayHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=17,
        textColor=BLUE,
        spaceBefore=12,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=15,
        textColor=DARK_GREY,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="BulletCustom",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        leftIndent=12,
        firstLineIndent=0,
        textColor=DARK_GREY,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        textColor=colors.white
    ))

    styles.add(ParagraphStyle(
        name="TableText",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=DARK_GREY
    ))

    elements = []

    # ----------------------------------
    # TITLE BANNER
    # ----------------------------------

    destination = str(
        trip_details.get("destination", "Your Destination")
    )

    title_content = [
        Paragraph(
            "AI SMART TRIP PLANNER",
            styles["MainTitle"]
        ),
        Paragraph(
            "Your Personalized Travel Report",
            styles["SubtitleCustom"]
        )
    ]

    title_table = Table(
        [[title_content]],
        colWidths=[174 * mm]
    )

    title_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("BOX", (0, 0), (-1, -1), 0, NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 25),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 25),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    elements.append(title_table)
    elements.append(Spacer(1, 15))

    
    elements.append(
        Paragraph(
            f"Your journey to <b>{escape(destination)}</b>",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 10))

    # ----------------------------------
    # DESTINATION IMAGE
    # ----------------------------------

    try:

        image_bytes, image_title = fetch_destination_image(
            destination
        )

        if image_bytes:

            destination_image = PDFImage(
                BytesIO(image_bytes),
                width=160 * mm,
                height=85 * mm,
                kind="proportional"
            )

            destination_image.hAlign = "CENTER"

            elements.append(destination_image)
            elements.append(Spacer(1, 5))

            elements.append(
                Paragraph(
                    escape(str(image_title)),
                    styles["BodyCustom"]
                )
            )

            elements.append(Spacer(1, 12))

    except Exception:
        # Continue generating PDF if image loading fails
        pass


    # ----------------------------------
    # TRIP DETAILS
    # ----------------------------------

    elements.append(
        Paragraph("01. TRIP OVERVIEW", styles["SectionHeading"])
    )

    details = [
        ("Starting Location", trip_details.get("starting_location", "N/A")),
        ("Destination", trip_details.get("destination", "N/A")),
        ("Departure Date", trip_details.get("start_date", "N/A")),
        ("Return Date", trip_details.get("end_date", "N/A")),
        ("Travelers", trip_details.get("travelers", "N/A")),
        ("Travel Style", trip_details.get("travel_style", "N/A")),
    ]

    details_data = []

    for label, value in details:
        details_data.append([
            Paragraph(f"<b>{escape(str(label))}</b>", styles["TableText"]),
            Paragraph(escape(str(value)), styles["TableText"])
        ])

    details_table = Table(
        details_data,
        colWidths=[55 * mm, 119 * mm]
    )

    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BLUE),
        ("BACKGROUND", (1, 0), (1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DDE5")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(details_table)
    elements.append(Spacer(1, 12))

    # ----------------------------------
    # ITINERARY
    # ----------------------------------

    elements.append(
        Paragraph("02. DAY-WISE ITINERARY", styles["SectionHeading"])
    )

    elements.extend(format_itinerary(itinerary, styles))

    elements.append(Spacer(1, 15))

    # ----------------------------------
    # BUDGET SUMMARY
    # ----------------------------------

    if budget_data:

        elements.append(
            Paragraph("03. BUDGET SUMMARY", styles["SectionHeading"])
        )

        total_budget = budget_data.get("total_budget", 0)
        per_person = budget_data.get("per_person_budget", 0)
        per_day = budget_data.get("per_day_budget", 0)

        summary_data = [[
            Paragraph("<b>Total Budget</b>", styles["TableText"]),
            Paragraph("<b>Per Person</b>", styles["TableText"]),
            Paragraph("<b>Per Day</b>", styles["TableText"])
        ], [
            Paragraph(f"Rs. {total_budget:,.0f}", styles["TableText"]),
            Paragraph(f"Rs. {per_person:,.0f}", styles["TableText"]),
            Paragraph(f"Rs. {per_day:,.0f}", styles["TableText"])
        ]]

        summary_table = Table(
            summary_data,
            colWidths=[58 * mm, 58 * mm, 58 * mm]
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BLUE),
            ("BACKGROUND", (0, 1), (-1, 1), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DDE5")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10)
        ]))

        elements.append(summary_table)
        elements.append(Spacer(1, 12))

        # Budget breakdown

        breakdown = budget_data.get("budget_breakdown", {})

        budget_rows = [[
            Paragraph("Category", styles["TableHeader"]),
            Paragraph("Allocation", styles["TableHeader"]),
            Paragraph("Amount (Rs.)", styles["TableHeader"])
        ]]

        for category, values in breakdown.items():

            budget_rows.append([
                Paragraph(escape(str(category)), styles["TableText"]),
                Paragraph(
                    f"{values.get('percentage', 0)}%",
                    styles["TableText"]
                ),
                Paragraph(
                    f"{values.get('amount', 0):,}",
                    styles["TableText"]
                )
            ])

        budget_table = Table(
            budget_rows,
            colWidths=[75 * mm, 40 * mm, 59 * mm],
            repeatRows=1
        )

        budget_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                LIGHT_GREY
            ]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DDE5")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
        ]))

        elements.append(budget_table)

    # ----------------------------------
    # FINAL NOTE
    # ----------------------------------

    elements.append(Spacer(1, 25))

    elements.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=LIGHT_BLUE
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "Thank you for using AI Smart Trip Planner. "
            "Have a wonderful and safe journey!",
            ParagraphStyle(
                "Closing",
                parent=styles["Normal"],
                fontSize=10,
                leading=15,
                textColor=GREEN,
                alignment=TA_CENTER
            )
        )
    )

    # ----------------------------------
    # BUILD PDF
    # ----------------------------------

    doc.build(
        elements,
        onFirstPage=add_page_design,
        onLaterPages=add_page_design
    )

    pdf = buffer.getvalue()
    buffer.close()

    return pdf
