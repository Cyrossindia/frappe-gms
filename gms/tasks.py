import frappe

def send_birthday_wishes():
    """Send WhatsApp birthday wishes to members"""
    try:
        # Get members with birthday today
        today = frappe.utils.today()
        members = frappe.get_all("Member", 
            filters=[["date_of_birth", "=", today]],
            fields=["name", "phone", "member_name"]
        )
        
        for member in members:
            # Send WhatsApp message
            # Add your WhatsApp integration logic here
            frappe.log_error(f"Birthday wish sent to {member.member_name}")
            
    except Exception as e:
        frappe.log_error(f"Error in send_birthday_wishes: {str(e)}")

def send_membership_expiry_reminders():
    """Send WhatsApp reminders for expiring memberships"""
    try:
        # Get memberships expiring in 7 days
        import datetime
        expiry_date = frappe.utils.add_days(frappe.utils.today(), 7)
        
        memberships = frappe.get_all("Membership",
            filters=[["end_date", "=", expiry_date]],
            fields=["name", "member", "end_date"]
        )
        
        for membership in memberships:
            member = frappe.get_doc("Member", membership.member)
            # Send WhatsApp reminder
            # Add your WhatsApp integration logic here
            frappe.log_error(f"Expiry reminder sent to {member.member_name}")
            
    except Exception as e:
        frappe.log_error(f"Error in send_membership_expiry_reminders: {str(e)}")
