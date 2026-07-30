import frappe
from datetime import datetime

def birthday():
    """Send birthday wishes every day"""
    today = frappe.utils.today()
    members = frappe.get_all("Member", 
        filters=[["date_of_birth", "like", today.split("-")[1] + "-" + today.split("-")[2]]],
        fields=["name", "member_name", "phone"]
    )
    
    for member in members:
        # Send WhatsApp or SMS here
        frappe.log_error(f"Birthday wish: {member.member_name}")

def expiry():
    """Send expiry reminders 7 days before"""
    expiry_date = frappe.utils.add_days(frappe.utils.today(), 7)
    
    memberships = frappe.get_all("Membership",
        filters=[["end_date", "=", expiry_date]],
        fields=["name", "member", "end_date"]
    )
    
    for membership in memberships:
        member = frappe.get_doc("Member", membership.member)
        # Send WhatsApp or SMS here
        frappe.log_error(f"Membership expiring: {member.member_name}")
