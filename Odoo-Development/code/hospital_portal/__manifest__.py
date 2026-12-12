{
    "name": "Hospital Patient Portal",
    "summary": "Patients view and book appointments from the portal",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Marwan Alasmi",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["hospital", "portal"],
    "data": [
        "security/ir.access.csv",
        "data/portal_entry_data.xml",
        "views/hospital_portal_templates.xml",
    ],
    "auto_install": True,
}
