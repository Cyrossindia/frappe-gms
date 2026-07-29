import frappe

def after_install():
    """Run after app is installed"""
    try:
        frappe.log_error("GMS module installed successfully")
        frappe.db.commit()
    except:
        pass
