###################################################################################################
#Whatsapp integration for single / group through whatsapp getway...

import frappe
import requests

def clean_phone(phone):
    clean = ''.join(filter(str.isdigit, str(phone)))
    if len(clean) == 12 and clean.startswith('91'):
        return clean
    if len(clean) == 10:
        return '91' + clean
    return clean

@frappe.whitelist()
def send_whatsapp(phone, message, doctype=None, docname=None, template=None):
    try:
        cleaned = clean_phone(phone)
        response = requests.post(
            'http://127.0.0.1:4000/send',
            json={'to': cleaned, 'message': message},
            timeout=10
        )
        result = response.json()
        log = frappe.new_doc('WhatsApp Message Log')
        log.phone = phone
        log.message = message
        log.status = 'Sent' if result.get('status') == 'sent' else 'Failed'
        log.reference_doctype = doctype or ''
        log.reference_docname = docname or ''
        log.template = template or ''
        log.insert(ignore_permissions=True)
        frappe.db.commit()
        return result
    except Exception as e:
        log = frappe.new_doc('WhatsApp Message Log')
        log.phone = phone
        log.message = message
        log.status = 'Failed'
        log.error = str(e)
        log.reference_doctype = doctype or ''
        log.reference_docname = docname or ''
        log.insert(ignore_permissions=True)
        frappe.db.commit()
        frappe.throw(str(e))

@frappe.whitelist()
def get_templates():
    return frappe.get_all(
        'WhatsApp Template',
        fields=['name', 'template_name', 'message'],
        filters={'is_active': 1}
    )

@frappe.whitelist()
def send_bulk_whatsapp(doctype, phones_field, message, template=None):
    try:
        records = frappe.db.sql("""
            SELECT m.name, m.member_id, m.member_name, mb.phone
            FROM `tabMembership` m
            LEFT JOIN `tabMember` mb ON mb.name = m.member_id
        """, as_dict=True)

        frappe.log_error(title="Bulk WA Records", message=str(records))

        success = 0
        failed = 0
        skipped = 0

        for record in records:
            try:
                phone = record.get('phone') or ''
                member_name = record.get('member_name') or ''

                if not phone:
                    skipped += 1
                    continue

                personal_message = message.replace('{name}', member_name)
                cleaned = clean_phone(phone)

                frappe.log_error(
                    title="Bulk WA Send",
                    message=f"Sending to {cleaned} - {member_name}: {personal_message}"
                )

                response = requests.post(
                    'http://127.0.0.1:4000/send',
                    json={'to': cleaned, 'message': personal_message},
                    timeout=10
                )
                result = response.json()

                log = frappe.new_doc('WhatsApp Message Log')
                log.phone = phone
                log.message = personal_message
                log.status = 'Sent' if result.get('status') == 'sent' else 'Failed'
                log.reference_doctype = doctype
                log.reference_docname = record.get('name')
                log.template = template or ''
                log.insert(ignore_permissions=True)

                if result.get('status') == 'sent':
                    success += 1
                else:
                    failed += 1

            except Exception as e:
                frappe.log_error(title="Bulk WA Row Error", message=str(e))
                failed += 1
                continue

        frappe.db.commit()
        return {
            'success': success,
            'failed': failed,
            'skipped': skipped,
            'total': len(records)
        }

    except Exception as e:
        frappe.log_error(title="Bulk WA Fatal", message=str(e))
        frappe.throw(str(e))



#########################################################################################
#Member Status As Per Renewal date And Package Details Fetch From Membership to Member....

import re
import frappe
from frappe.utils import getdate, today
from datetime import timedelta

def extract_days(value):
    if not value:
        return 0
    m = re.search(r"\d+", str(value))
    return int(m.group()) if m else 0

@frappe.whitelist()
def update_membership_package(membership_id, package, amount, no_of_days):
    if not membership_id:
        frappe.throw("membership_id is required")

    membership = frappe.get_doc("Membership", membership_id)
    days = extract_days(no_of_days)

    membership.current_package = package
    membership.package_price = amount
    membership.package_duration = days
    membership.save(ignore_permissions=True)
    frappe.db.commit()

    frappe.publish_realtime(
        "doc_update",
        {"doctype": "Membership", "name": membership.name},
        after_commit=True
    )

    return {"status": "ok", "message": "Membership package updated"}

@frappe.whitelist()
def update_membership_dates(membership_id, renewal_date, no_of_days):
    if not membership_id:
        frappe.throw("membership_id is required")

    membership = frappe.get_doc("Membership", membership_id)
    days = extract_days(no_of_days)

    # Step 1: Set current_start_date = renewal_date
    if renewal_date:
        membership.current_start_date = getdate(renewal_date)

    # Step 2: Set start_date = current_start_date
    if membership.current_start_date:
        membership.start_date = membership.current_start_date

    # Step 3: Calculate end_date = start_date + days
    if membership.start_date and days > 0:
        membership.end_date = membership.start_date + timedelta(days=days)
    else:
        membership.end_date = None

    # Step 4: Calculate status based on current_start_date and end_date
    today_date = getdate(today())
    if membership.current_start_date and membership.end_date:
        if membership.current_start_date <= today_date <= membership.end_date:
            membership.status = "Active"
        else:
            membership.status = "Inactive"
    else:
        membership.status = "Inactive"

    membership.save(ignore_permissions=True)
    frappe.db.commit()

    frappe.publish_realtime(
        "doc_update",
        {"doctype": "Membership", "name": membership.name},
        after_commit=True
    )

    return {
        "status": "ok",
        "membership": membership.name,
        "current_start_date": membership.current_start_date,
        "start_date": membership.start_date,
        "end_date": membership.end_date,
        "membership_status": membership.status,
    }

@frappe.whitelist()
def force_update_membership(membership_id, package, amount, no_of_days, renewal_date):
    update_membership_package(membership_id, package, amount, no_of_days)
    return update_membership_dates(membership_id, renewal_date, no_of_days)




import frappe

@frappe.whitelist()
def get_member_data(member_name):
    member = frappe.get_doc("Member", member_name)
    return {
        "address_line_1": member.address_line_1,
        "citytown": member.citytown,
        "country": member.country,
        "postal_code": member.postal_code
    }






################################################################################################
#For automatic login and create lead in doctype....
import frappe
from frappe import _

@frappe.whitelist(allow_guest=True)
def create_lead(full_name, gender, age, mobile_num, plan, source="Google", status="Lead"):
    doc = frappe.get_doc({
        "doctype": "Lead-",
        "full_name": full_name,
        "gender": gender,
        "age": age,
        "mobile_num": mobile_num,
        "plan": plan,
        "source": source,
        "status": status
    })
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"success": True, "message": _("Lead created successfully")}

