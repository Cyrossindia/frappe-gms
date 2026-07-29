if doc.lead_reference:
    lead = frappe.get_doc("Lead-", doc.lead_reference)
    lead.status = "Converted"
    lead.save()
