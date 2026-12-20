
import cv2
import numpy as np
import pytesseract
import re
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def analyse_id(image, id_type):
    """
    AI-assisted preliminary identity document screening.
    This does not establish official document authenticity.
    """

    img = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    height, width = gray.shape

    # ---------------------------------
    # 1. OCR TEXT EXTRACTION
    # ---------------------------------

    text = pytesseract.image_to_string(
        gray,
        config="--psm 6"
    )

    upper_text = text.upper()

    # ---------------------------------
    # 2. IMAGE QUALITY ANALYSIS
    # ---------------------------------

    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    reasons = []
    risk_score = 0

    quality_checks = {
        "Resolution": "Good",
        "Sharpness": "Good",
        "Brightness": "Good",
        "Contrast": "Good"
    }

    if width < 300 or height < 180:
        reasons.append("Image resolution is too low.")
        risk_score += 10
        quality_checks["Resolution"] = "Poor"

    if blur_score < 50:
        reasons.append("Image appears blurry.")
        risk_score += 10
        quality_checks["Sharpness"] = "Poor"

    if brightness < 40 or brightness > 220:
        reasons.append("Image brightness is unusual.")
        risk_score += 5
        quality_checks["Brightness"] = "Needs review"

    if contrast < 25:
        reasons.append("Image contrast is low.")
        risk_score += 5
        quality_checks["Contrast"] = "Poor"

    if len(text.strip()) < 15:
        reasons.append("Very little text could be extracted.")
        risk_score += 20

    # ---------------------------------
    # 3. QR CODE ANALYSIS
    # ---------------------------------

    qr_detector = cv2.QRCodeDetector()

    qr_data, qr_points, _ = qr_detector.detectAndDecode(img)

    qr_detected = qr_points is not None
    qr_readable = bool(qr_data.strip())

    if qr_detected and qr_readable:
        qr_status = "Detected and readable"
    elif qr_detected:
        qr_status = "Detected but unreadable"
    else:
        qr_status = "Not detected"

    # QR presence or readability alone does not prove authenticity.

    # ---------------------------------
    # 4. FIELD DETECTION
    # ---------------------------------

    name_found = bool(
        re.search(r"\bname\b", text, re.I)
    )

    dob_found = bool(
        re.search(
            r"\b(DOB|Date of Birth|Birth)\b",
            text,
            re.I
        )
    )

    number_candidates = re.findall(
        r"(?<!\d)(?:\d[\s-]?){7,17}\d(?!\d)",
        text
    )

    numeric_ids = [
        re.sub(r"\D", "", item)
        for item in number_candidates
    ]

    # ---------------------------------
    # 5. ID FORMAT ANALYSIS
    # ---------------------------------

    id_number_found = False
    format_valid = None
    format_message = ""

    if id_type == "Aadhaar Card":

        aadhaar_pattern = (
            r"(?<!\d)[2-9]\d{3}[\s-]*"
            r"\d{4}[\s-]*\d{4}(?!\d)"
        )

        id_number_found = bool(
            re.search(aadhaar_pattern, text)
        )

        format_valid = id_number_found

        format_message = (
            "12-digit Aadhaar-like number pattern detected."
            if format_valid else
            "Expected a 12-digit Aadhaar-like number pattern."
        )

    elif id_type == "PAN Card":

        pan_pattern = (
            r"(?<![A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z]"
            r"(?![A-Z0-9])"
        )

        id_number_found = bool(
            re.search(pan_pattern, upper_text)
        )

        format_valid = id_number_found

        format_message = (
            "PAN number pattern detected."
            if format_valid else
            "Expected a PAN pattern: 5 letters, 4 digits, 1 letter."
        )

    elif id_type == "Voter ID":

        id_number_found = bool(
            re.search(
                r"\b[A-Z]{3}\s?[0-9]{7}\b",
                upper_text
            )
        )

        format_valid = id_number_found

        format_message = (
            "Common Voter ID pattern detected."
            if format_valid else
            "Common Voter ID pattern not detected."
        )

    elif id_type == "Driving Licence":

        id_number_found = bool(
            re.search(
                r"\b[A-Z]{2}[- ]?[0-9]{2}[- ]?"
                r"[0-9]{4}[- ]?[0-9]{7}\b",
                upper_text
            )
        )

        format_valid = id_number_found

        format_message = (
            "Common Driving Licence number pattern detected."
            if format_valid else
            "Common Driving Licence pattern not detected."
        )

    else:

        id_number_found = bool(numeric_ids)
        format_valid = None

        format_message = (
            "Basic number detection only. "
            "Document format was not validated."
        )

    # ---------------------------------
    # 6. FIELD COMPLETENESS
    # ---------------------------------

    fields = {
        "Name": name_found,
        "Date of Birth": dob_found,
        "ID Number": id_number_found
    }

    missing = [
        field
        for field, found in fields.items()
        if not found
    ]

    if missing:

        reasons.append(
            "Possible missing or unreadable fields: "
            + ", ".join(missing)
        )

        risk_score += 10 * len(missing)

    # Format mismatch is a review indicator.

    if format_valid is False:

        reasons.append(format_message)
        risk_score += 15

    elif format_message:

        reasons.append(format_message)

    # ---------------------------------
    # 7. DOCUMENT LAYOUT INDICATORS
    # ---------------------------------

    layout_checks = {
        "Name label": name_found,
        "Date of Birth label": dob_found,
        "ID number pattern": id_number_found
    }

    layout_detected = sum(layout_checks.values())

    # These are basic field-presence checks,
    # not a complete document-layout authentication.

    # ---------------------------------
    # 8. OVERALL RISK ASSESSMENT
    # ---------------------------------

    risk_score = min(risk_score, 100)

    if risk_score >= 30:
        verdict = "SUSPICIOUS"

    elif risk_score > 0:
        verdict = "REVIEW REQUIRED"

    else:
        verdict = "BASIC CHECKS PASSED"

    if not reasons:

        reasons.append(
            "No basic image-quality or format issues detected."
        )

    # ---------------------------------
    # 9. RETURN COMPLETE REPORT
    # ---------------------------------

    return {
        "verdict": verdict,
        "risk_score": risk_score,

        "extracted_text": text,

        "fields": fields,

        "reasons": reasons,

        "blur_score": round(
            float(blur_score), 2
        ),

        "brightness": round(
            brightness, 2
        ),

        "contrast": round(
            contrast, 2
        ),

        "quality_checks": quality_checks,

        "format_message": format_message,

        "format_valid": format_valid,

        "qr_detected": qr_detected,

        "qr_readable": qr_readable,

        "qr_status": qr_status,

        "qr_data": qr_data,

        "layout_checks": layout_checks,

        "layout_detected": layout_detected
    }
