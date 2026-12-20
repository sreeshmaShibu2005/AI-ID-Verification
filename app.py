
import streamlit as st
from PIL import Image
from verifier import analyse_id
from demo_database import verify_demo_record

from io import BytesIO
from datetime import datetime
import hashlib

# ReportLab compatibility fix
_original_md5 = hashlib.md5


def compatible_md5(*args, **kwargs):
    kwargs.pop("usedforsecurity", None)
    return _original_md5(*args, **kwargs)


hashlib.md5 = compatible_md5

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm


# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="AI ID Verification",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 AI Identity Document Verification")

st.caption(
    "Intelligent OCR • Image Quality • QR Analysis • "
    "Database Comparison • Risk Assessment"
)

st.info(
    "Upload a fictional or authorised test ID image "
    "to perform preliminary document screening. "
    "This application does not provide official authentication."
)


# -----------------------------------
# SIDEBAR
# -----------------------------------

st.sidebar.title("⚙️ Verification Settings")

id_type = st.sidebar.selectbox(
    "Select Document Type",
    [
        "Aadhaar Card",
        "PAN Card",
        "Driving Licence",
        "Voter ID",
        "Other / Unknown"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Analysis Modules")
st.sidebar.write("✓ OCR Text Extraction")
st.sidebar.write("✓ Image Quality Analysis")
st.sidebar.write("✓ QR Code Detection")
st.sidebar.write("✓ ID Format Screening")
st.sidebar.write("✓ Demo Database Comparison")
st.sidebar.write("✓ Risk Assessment")

st.sidebar.caption(
    "Version 3.0 | Preliminary Screening Demo"
)


# -----------------------------------
# PDF GENERATION
# -----------------------------------

def create_pdf_report(result, selected_type, demo_result):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "AI ID DOCUMENT SCREENING REPORT",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "Preliminary automated screening report",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    details = [
        ["Document Type", selected_type],
        ["Screening Result", result["verdict"]],
        ["Risk Score", str(result["risk_score"]) + "/100"],
        ["Image Sharpness", str(result["blur_score"])],
        ["Brightness", str(result["brightness"])],
        ["Contrast", str(result["contrast"])],
        ["QR Analysis", result["qr_status"]],
        [
            "Demo Database Result",
            demo_result["status"]
        ],
        [
            "Generated At",
            datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        ]
    ]

    table = Table(
        details,
        colWidths=[55 * mm, 105 * mm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(table)
    story.append(Spacer(1, 18))

    # Field detection
    story.append(
        Paragraph("FIELD DETECTION", styles["Heading2"])
    )

    for field, found in result["fields"].items():
        status = "Detected" if found else "Not detected"

        story.append(
            Paragraph(
                f"{field}: {status}",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 12))

    # Image quality
    story.append(
        Paragraph("IMAGE QUALITY", styles["Heading2"])
    )

    for item, status in result["quality_checks"].items():
        story.append(
            Paragraph(
                f"{item}: {status}",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 12))

    # Format analysis
    story.append(
        Paragraph("FORMAT ANALYSIS", styles["Heading2"])
    )

    story.append(
        Paragraph(
            result["format_message"],
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 12))

    # QR analysis
    story.append(
        Paragraph("QR CODE ANALYSIS", styles["Heading2"])
    )

    story.append(
        Paragraph(
            "QR status: " + result["qr_status"],
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 12))

    # Demo database verification
    story.append(
        Paragraph(
            "DEMO DATABASE COMPARISON",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            "Result: " + demo_result["status"],
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            demo_result["reason"],
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 12))

    # Screening reasons
    story.append(
        Paragraph(
            "SCREENING REASONS",
            styles["Heading2"]
        )
    )

    for reason in result["reasons"]:
        story.append(
            Paragraph(
                "• " + reason,
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "<b>Disclaimer:</b> This report contains "
            "preliminary screening results based on OCR, "
            "image quality, QR detection, basic format "
            "checks and comparison against a fictional "
            "demonstration database. A demo record match "
            "does not establish official document authenticity. "
            "Official verification through an authorised issuer "
            "is required.",
            styles["Normal"]
        )
    )

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# -----------------------------------
# UPLOAD SECTION
# -----------------------------------

st.header("📤 Upload Document")

uploaded_file = st.file_uploader(
    "Choose an ID card image",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file:

    try:
        image = Image.open(uploaded_file).convert("RGB")

        st.subheader("Uploaded Document")

        st.image(
            image,
            width=450
        )

        if st.button(
            "🔍 Analyse Document",
            type="primary"
        ):

            with st.spinner(
                "Analysing document... Please wait."
            ):

                # Step 1: Existing document screening
                result = analyse_id(image, id_type)

                # Step 2: Fictional database comparison
                demo_result = verify_demo_record(
                    result["extracted_text"],
                    id_type
                )

                # Step 3: Save both results
                st.session_state["result"] = result
                st.session_state["id_type"] = id_type
                st.session_state["demo_result"] = demo_result

    except Exception as e:

        st.error(
            f"Unable to read or analyse image: {e}"
        )


# -----------------------------------
# RESULTS DASHBOARD
# -----------------------------------

if (
    "result" in st.session_state
    and "demo_result" in st.session_state
):

    result = st.session_state["result"]
    selected_type = st.session_state["id_type"]
    demo_result = st.session_state["demo_result"]

    st.divider()

    st.header("📊 Verification Dashboard")

    # Risk score
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Risk Score",
            f"{result['risk_score']}/100"
        )

    with col2:
        st.metric(
            "Image Sharpness",
            result["blur_score"]
        )

    with col3:
        st.metric(
            "QR Code",
            result["qr_status"]
        )

    st.progress(
        result["risk_score"] / 100,
        text=f"Screening Risk: {result['risk_score']}%"
    )

    # Screening result
    st.subheader("🚦 Screening Result")

    if result["verdict"] == "BASIC CHECKS PASSED":
        st.success(result["verdict"])

    elif result["verdict"] == "REVIEW REQUIRED":
        st.warning(result["verdict"])

    else:
        st.error(result["verdict"])

    st.caption(
        "A screening result is not a confirmation of genuineness."
    )

    # Field detection
    st.subheader("📋 Document Field Detection")

    field_columns = st.columns(3)

    for i, (field, found) in enumerate(
        result["fields"].items()
    ):

        with field_columns[i]:

            if found:
                st.success(
                    f"✓ {field}\n\nDetected"
                )

            else:
                st.warning(
                    f"⚠ {field}\n\nNot detected"
                )

    # Image quality
    st.subheader("🖼️ Image Quality Analysis")

    quality_columns = st.columns(4)

    for i, (item, status) in enumerate(
        result["quality_checks"].items()
    ):

        with quality_columns[i]:
            st.metric(
                item,
                status
            )

    st.write(
        f"**Brightness:** {result['brightness']}"
    )

    st.write(
        f"**Contrast:** {result['contrast']}"
    )

    # QR analysis
    st.subheader("🔳 QR Code Analysis")

    st.write(
        f"**QR Detection:** {result['qr_status']}"
    )

    if result["qr_readable"]:

        st.success(
            "QR content was successfully decoded."
        )

        with st.expander("View decoded QR content"):
            st.text(result["qr_data"])

    else:

        st.info(
            "No readable QR content was obtained."
        )

    st.caption(
        "QR detection and decoding do not establish "
        "the authenticity of a document."
    )

    # Format analysis
    st.subheader("🔎 ID Format Analysis")

    st.info(
        result["format_message"]
    )

    # Demo database comparison
    st.divider()

    st.subheader("🏛️ Demo Issuer Database Verification")

    if demo_result["status"] == "DEMO RECORD MATCHED":

        st.success(
            "✓ " + demo_result["status"]
        )

    elif demo_result["status"] == "DETAIL MISMATCH OR OCR ISSUE":

        st.warning(
            "⚠ " + demo_result["status"]
        )

    else:

        st.info(
            demo_result["status"]
        )

    st.write(
        demo_result["reason"]
    )

    st.caption(
        "This is a fictional demonstration database. "
        "A match is not official government verification."
    )

    # Screening reasons
    st.subheader("⚠️ Screening Reasons")

    for reason in result["reasons"]:
        st.write("•", reason)

    # OCR text
    with st.expander("📝 View Extracted OCR Text"):
        st.text(
            result["extracted_text"]
        )

    # PDF download
    st.divider()

    st.subheader("📄 Download Verification Report")

    try:

        pdf_data = create_pdf_report(
            result,
            selected_type,
            demo_result
        )

        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_data,
            file_name="ID_Verification_Report.pdf",
            mime="application/pdf"
        )

    except Exception as e:

        st.error(
            f"PDF generation failed: {e}"
        )


# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.caption(
    "AI ID Verification System | Version 3.0"
)

st.caption(
    "Disclaimer: This application performs preliminary "
    "document screening and fictional database comparison. "
    "It cannot confirm genuine or fake identity documents "
    "without trusted issuer authentication. Results require "
    "appropriate manual or official verification."
)
