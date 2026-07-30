import frappe

def after_install(app_name=None):
    """Sync fixtures after app install"""
    try:
        from frappe.modules import sync_fixtures
        sync_fixtures("gms")
        frappe.log_error("GMS fixtures synced successfully")
    except Exception as e:
        frappe.log_error(f"Error syncing GMS fixtures: {str(e)}")
    frappe.db.commit()
