
import re

# FICTIONAL TEST RECORDS ONLY
DEMO_DATABASE = {
    "Aadhaar Card": [
        {
            "id_number": "999900001111",
            "name": "ANU THOMAS",
            "dob": "12-05-2002"
        }
    ],
    "PAN Card": [
        {
            "id_number": "ZZZZZ0000Z",
            "name": "ANU THOMAS",
            "dob": "12-05-2002"
        }
    ],
    "Voter ID": [
        {
            "id_number": "ZZZ0000000",
            "name": "ANU THOMAS",
            "dob": "12-05-2002"
        }
    ],
    "Driving Licence": [
        {
            "id_number": "ZZ-99-9999-9999999",
            "name": "ANU THOMAS",
            "dob": "12-05-2002"
        }
    ]
}


def normalize(value):
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def verify_demo_record(ocr_text, id_type):
    text = normalize(ocr_text)

    records = DEMO_DATABASE.get(id_type, [])

    if not records:
        return {
            "status": "UNABLE TO VERIFY",
            "reason": "No demo database is available for this document type."
        }

    for record in records:
        expected_id = normalize(record["id_number"])

        if expected_id in text:
            expected_name = normalize(record["name"])
            expected_dob = normalize(record["dob"])

            name_found = expected_name in text
            dob_found = expected_dob in text

            if name_found and dob_found:
                return {
                    "status": "DEMO RECORD MATCHED",
                    "reason": "ID number, name and date of birth match the fictional demo record."
                }

            return {
                "status": "DETAIL MISMATCH OR OCR ISSUE",
                "reason": "The ID number matched, but the name or date of birth could not be confirmed."
            }

    return {
        "status": "UNABLE TO VERIFY",
        "reason": "No matching ID number was found in the fictional demo database."
    }
