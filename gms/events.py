import frappe
from datetime import datetime

def on_daily():
    """Run daily tasks"""
    # Birthday wishes
    today = frappe.utils.today()
    members = frappe.get_all("Member", 
        filters=[["date_of_birth", "like", today.split("-")[1] + "-" + today.split("-")[2]]],
        fields=["name", "member_name", "phone"]
    )
    
    for member in members:
        frappe.log_error(f"Birthday: {member.member_name}")
    
    # Expiry reminders
    expiry_date = frappe.utils.add_days(today, 7)
    memberships = frappe.get_all("Membership",
        filters=[["end_date", "=", expiry_date]],
        fields=["name", "member", "end_date"]
    )
    
    for membership in memberships:
        member = frappe.get_doc("Member", membership.member)
        frappe.log_error(f"Expiry: {member.member_name}")
