import frappe

def after_install(app_name=None):
    """Create workspace after app install"""
    try:
        # Create workspace
        if not frappe.db.exists("Workspace", "GMS"):
            ws = frappe.new_doc("Workspace")
            ws.workspace_name = "GMS"
            ws.title = "GMS"
            ws.type = "Workspace"
            ws.icon = "fa fa-dumbbell"
            ws.label = "GMS"
            ws.public = 1
            ws.module = "GMS"
            ws.content = "[]"
            ws.insert()
            frappe.db.commit()
            print("Workspace created!")
    except Exception as e:
        frappe.log_error(f"Workspace creation failed: {str(e)}")
