{
    "name": "Hospital Invoicing",
    "summary": "Invoice hospital appointments with Odoo Accounting",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Marwan Alasmi",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["hospital", "account"],
    "data": [
        "security/hospital_account_security.xml",
        "views/hospital_doctor_views.xml",
        "views/hospital_appointment_views.xml",
    ],
    "auto_install": True,
}
