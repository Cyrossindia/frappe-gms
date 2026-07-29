import frappe
import requests
from datetime import date, timedelta


def clean_phone(phone):
    clean = ''.join(filter(str.isdigit, str(phone)))
    if len(clean) == 12 and clean.startswith('91'):
        return clean
    if len(clean) == 10:
        return '91' + clean
    return clean


def get_phone_from_member(member_id):
    phone = ''
    try:
        result = frappe.db.get_value(
            'Member',
            member_id,
            ['member_name', 'phone', 'lead_reference'],
            as_dict=True
        )
        if result:
            phone = result.get('phone') or ''
            if not phone:
                lead_ref = result.get('lead_reference') or ''
                if lead_ref:
                    phone = frappe.db.get_value(
                        'Lead-', lead_ref, 'mobile_num'
                    ) or ''
    except Exception as e:
        frappe.log_error(title="Get Phone Error", message=str(e))
    return phone


def send_whatsapp_message(phone, message):
    try:
        cleaned = clean_phone(phone)
        response = requests.post(
            'http://127.0.0.1:4000/send',
            json={'to': cleaned, 'message': message},
            timeout=10
        )
        return response.json()
    except Exception as e:
        frappe.log_error(title="WA Send Error", message=str(e))
        return {'status': 'failed', 'error': str(e)}


def log_message(phone, message, status, doctype, docname):
    try:
        log = frappe.new_doc('WhatsApp Message Log')
        log.phone = phone
        log.message = message
        log.status = status
        log.reference_doctype = doctype
        log.reference_docname = docname
        log.insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(title="WA Log Error", message=str(e))


def send_birthday_wishes():
    """Send birthday wishes to members whose DOB is today"""
    try:
        today = date.today()
        today_month = today.month
        today_day = today.day

        # ✅ Get all members with DOB today (match month and day only)
        members = frappe.db.sql("""
            SELECT name, member_name, dob, phone, lead_reference
            FROM `tabMember`
            WHERE
                MONTH(dob) = %s
                AND DAY(dob) = %s
                AND dob IS NOT NULL
        """, (today_month, today_day), as_dict=True)

        frappe.log_error(
            title="Birthday Check",
            message=f"Today: {today}, Members with birthday: {len(members)}"
        )

        for member in members:
            phone = member.get('phone') or ''

            # Get from Lead if empty
            if not phone:
                lead_ref = member.get('lead_reference') or ''
                if lead_ref:
                    phone = frappe.db.get_value(
                        'Lead-', lead_ref, 'mobile_num'
                    ) or ''

            if not phone:
                continue

            member_name = member.get('member_name') or 'Member'

            # ✅ Birthday message
            message = (
                f"🎂 Happy Birthday {member_name}! 🎉\n\n"
                f"Wishing you a wonderful birthday and a great year ahead.\n\n"
                f"Best wishes,\nGMS Team"
            )

            result = send_whatsapp_message(phone, message)
            status = 'Sent' if result.get('status') == 'sent' else 'Failed'

            log_message(
                phone=phone,
                message=message,
                status=status,
                doctype='Member',
                docname=member.get('name')
            )

            frappe.log_error(
                title="Birthday Sent",
                message=f"Sent to {member_name} ({phone}): {status}"
            )

    except Exception as e:
        frappe.log_error(title="Birthday Task Error", message=str(e))


def send_membership_expiry_reminders():
    """Send reminder 5 days before membership expires"""
    try:
        today = date.today()
        reminder_date = today + timedelta(days=5)

        # ✅ Get memberships expiring in 5 days
        memberships = frappe.db.sql("""
            SELECT
                m.name,
                m.member_id,
                m.member_name,
                m.end_date,
                m.current_package
            FROM `tabMembership` m
            WHERE
                m.end_date = %s
                AND m.status != 'Expired'
                AND m.member_id IS NOT NULL
        """, (reminder_date,), as_dict=True)

        frappe.log_error(
            title="Expiry Check",
            message=f"Reminder date: {reminder_date}, Memberships: {len(memberships)}"
        )

        for membership in memberships:
            member_id = membership.get('member_id') or ''
            if not member_id:
                continue

            phone = get_phone_from_member(member_id)
            if not phone:
                continue

            member_name = membership.get('member_name') or 'Member'
            end_date = membership.get('end_date')
            package = membership.get('current_package') or 'your membership'

            # ✅ Expiry reminder message
            message = (
                f"⚠️ Dear {member_name},\n\n"
                f"Your {package} membership is expiring on "
                f"{end_date.strftime('%d %B %Y') if end_date else '5 days'}.\n\n"
                f"Please renew your membership to continue enjoying our services.\n\n"
                f"Contact us for renewal.\n\nGMS Team"
            )

            result = send_whatsapp_message(phone, message)
            status = 'Sent' if result.get('status') == 'sent' else 'Failed'

            log_message(
                phone=phone,
                message=message,
                status=status,
                doctype='Membership',
                docname=membership.get('name')
            )

            frappe.log_error(
                title="Expiry Reminder Sent",
                message=f"Sent to {member_name} ({phone}): {status}"
            )

    except Exception as e:
        frappe.log_error(title="Expiry Task Error", message=str(e))
