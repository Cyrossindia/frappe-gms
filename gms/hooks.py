app_name = "gms"
app_title = "GMS"
app_publisher = "Smruti Ranjan"
app_description = "A custom app for frappe"
app_email = "admin@gmail.com"
app_license = "mit"

fixtures = [
    {"dt": "DocType", "filters": [["module", "=", "GMS"]]},
    {"dt": "Custom Field", "filters": [["module", "=", "GMS"]]},
    {"dt": "Client Script", "filters": [["module", "=", "GMS"]]},
    {"dt": "Server Script", "filters": [["module", "=", "GMS"]]},
    {"dt": "Web Page", "filters": [["module", "=", "GMS"]]},
    {"dt": "Web Template", "filters": [["module", "=", "GMS"]]},
    {"dt": "Workspace", "filters": [["name", "=", "GMS"]]},
]

scheduler_events = {
    "cron": {
        "0 0 * * *": ["gms.events.on_daily"]
    }
}

after_app_install = "gms.install.after_install"

app_include_js = "assets/gms/js/gms.bundle.js"
app_include_css = "assets/gms/css/gms.bundle.css"
