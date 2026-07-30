import frappe

def send_birthday_wishes():
    """Send birthday wishes to members"""
    try:
        today = frappe.utils.today()
        members = frappe.get_all("Member", 
            filters=[["date_of_birth", "=", today]],
            fields=["name", "phone", "member_name"]
        )
        
        for member in members:
            frappe.log_error(f"Birthday: {member.member_name}")
            
    except Exception as e:
        frappe.log_error(f"Birthday error: {str(e)}")

def send_expiry_reminders():
    """Send membership expiry reminders"""
    try:
        expiry_date = frappe.utils.add_days(frappe.utils.today(), 7)
        
        memberships = frappe.get_all("Membership",
            filters=[["end_date", "=", expiry_date]],
            fields=["name", "member", "end_date"]
        )
        
        for membership in memberships:
            frappe.log_error(f"Expiry reminder: {membership.member}")
            
    except Exception as e:
        frappe.log_error(f"Expiry error: {str(e)}")
