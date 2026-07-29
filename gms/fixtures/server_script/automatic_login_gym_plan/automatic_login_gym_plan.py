@frappe.whitelist(allow_guest=True)
def get_packages():
    return frappe.get_all(
        "Package Name",
        fields=["pacn", "nod", "pacpri", "description", "tag_line"]
    )
