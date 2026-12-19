
"""
Extraction schema for Project 02 - AI Invoice Audit.

Defines source-grounded extraction fields for synthetic
purchase orders and invoices.
"""

CORE_PROPERTIES = {
    "vendor": {
        "type": "string",
        "description": (
            "Extract the supplier or vendor company name "
            "explicitly stated in the document."
        ),
    },
    "document_id": {
        "type": "string",
        "description": (
            "Extract the primary invoice ID or purchase "
            "order ID of this document. Do not extract "
            "a referenced purchase order ID as the invoice ID."
        ),
    },
    "quantity": {
        "type": "string",
        "description": (
            "Extract the explicitly stated quantity "
            "of product units."
        ),
    },
    "unit_price": {
        "type": "string",
        "description": (
            "Extract the explicitly stated price per unit, "
            "preserving the original monetary text."
        ),
    },
    "total": {
        "type": "string",
        "description": (
            "Extract the stated document total amount. "
            "Do not calculate or correct the stated total."
        ),
    },
    "currency": {
        "type": "string",
        "description": (
            "Extract the explicitly stated currency code "
            "or currency name."
        ),
    },
}

INVOICE_PROPERTIES = {
    **CORE_PROPERTIES,
    "po_reference": {
        "type": "string",
        "description": (
            "Extract the purchase order ID explicitly "
            "referenced by the invoice."
        ),
    },
}

PO_PROPERTIES = CORE_PROPERTIES.copy()

REQUIRED_PO_FIELDS = tuple(PO_PROPERTIES)
REQUIRED_INVOICE_FIELDS = tuple(INVOICE_PROPERTIES)


if __name__ == "__main__":
    import json

    print("=== PURCHASE ORDER SCHEMA ===")
    print(json.dumps(PO_PROPERTIES, indent=2))

    print("\n=== INVOICE SCHEMA ===")
    print(json.dumps(INVOICE_PROPERTIES, indent=2))

    print("\n=== SCHEMA SUMMARY ===")
    print("PO fields:", len(PO_PROPERTIES))
    print("Invoice fields:", len(INVOICE_PROPERTIES))
    print("Required PO fields:", REQUIRED_PO_FIELDS)
    print("Required invoice fields:", REQUIRED_INVOICE_FIELDS)
    print("Schema definitions loaded successfully.")
