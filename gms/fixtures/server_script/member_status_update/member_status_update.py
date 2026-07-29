if doc.member_id:
    member_doc = frappe.get_doc("Member", doc.member_id)
    member_doc.status = doc.status
    member_doc.save()
