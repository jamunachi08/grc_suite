from . import __version__ as app_version

app_name = "grc_suite"
app_title = "GRC Suite"
app_publisher = "Your Organization"
app_description = "Governance, Risk & Compliance suite for Frappe/ERPNext"
app_email = "admin@example.com"
app_license = "MIT"
app_version = app_version

# This app is built on top of ERPNext doctypes (Employee, Department, etc.)
required_apps = ["erpnext"]

# Runs once, right after `bench install-app grc_suite`
after_install = "grc_suite.install.after_install"

# Uncomment as future phases add more automation:
# doc_events = {
#     "GRC Policy": {
#         "on_update": "grc_suite.grc.doctype.grc_policy.grc_policy.notify_on_publish"
#     }
# }
