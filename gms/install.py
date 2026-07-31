import frappe
import json

def after_install(app_name=None):
    """Create GMS workspace after app install"""
    try:
        # Delete if exists
        if frappe.db.exists("Workspace", "GMS"):
            frappe.delete_doc("Workspace", "GMS", force=True)
        
        # Create workspace with all cards and links
        workspace_data = {
            "doctype": "Workspace",
            "name": "GMS",
            "title": "GMS",
            "icon": "fa fa-dumbbell",
            "label": "GMS",
            "public": 1,
            "module": "GMS",
            "type": "Workspace",
            "content": json.dumps([
                {"id":"header","type":"header","data":{"text":"<span class='h4'>Welcome to the GMS workspace</span>","col":12}},
                {"id":"card1","type":"card","data":{"card_name":"Lead & Packages","col":4}},
                {"id":"card2","type":"card","data":{"card_name":"Membership Management","col":4}},
                {"id":"card3","type":"card","data":{"card_name":"Training & Centers","col":4}},
                {"id":"card4","type":"card","data":{"card_name":"Analysis","col":4}},
                {"id":"card5","type":"card","data":{"card_name":"Communication","col":4}}
            ]),
            "links": [
                {"type": "Card Break", "label": "Lead & Packages", "link_type": "DocType", "link_count": 2},
                {"type": "Link", "label": "Lead", "link_to": "Lead-", "link_type": "DocType"},
                {"type": "Link", "label": "Package Name", "link_to": "Package Name", "link_type": "DocType"},
                {"type": "Card Break", "label": "Membership Management", "link_type": "DocType", "link_count": 3},
                {"type": "Link", "label": "Member", "link_to": "Member", "link_type": "DocType"},
                {"type": "Link", "label": "Membership", "link_to": "Membership", "link_type": "DocType"},
                {"type": "Link", "label": "Payment", "link_to": "Payment", "link_type": "DocType"},
                {"type": "Card Break", "label": "Training & Centers", "link_type": "DocType", "link_count": 3},
                {"type": "Link", "label": "Class", "link_to": "Class", "link_type": "DocType"},
                {"type": "Link", "label": "Center", "link_to": "Center Name", "link_type": "DocType"},
                {"type": "Link", "label": "Trainer", "link_to": "Trainer", "link_type": "DocType"},
                {"type": "Card Break", "label": "Analysis", "link_type": "DocType", "link_count": 1},
                {"type": "Link", "label": "Measurement Analysis", "link_to": "Measurement Analysis", "link_type": "DocType"},
                {"type": "Card Break", "label": "Communication", "link_type": "DocType", "link_count": 2},
                {"type": "Link", "label": "✅WhatsApp Message Log", "link_to": "WhatsApp Message Log", "link_type": "DocType"},
                {"type": "Link", "label": "✅WhatsApp Template", "link_to": "WhatsApp Template", "link_type": "DocType"}
            ]
        }
        
        ws = frappe.get_doc(workspace_data)
        ws.insert()
        frappe.db.commit()
        
        print("GMS Workspace created successfully!")
    except Exception as e:
        frappe.log_error(f"Workspace creation error: {str(e)}")
