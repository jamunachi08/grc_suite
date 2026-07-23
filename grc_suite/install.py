import frappe


def after_install():
	create_roles()
	create_default_category()
	create_policy_workflow()
	create_default_risk_category()
	create_risk_workflow()
	frappe.db.commit()
	print("GRC Suite: Policy Management + Risk Register set up successfully.")


def create_roles():
	for role in ["GRC Manager", "GRC User"]:
		if not frappe.db.exists("Role", role):
			frappe.get_doc(
				{
					"doctype": "Role",
					"role_name": role,
					"desk_access": 1,
				}
			).insert(ignore_permissions=True)


def create_default_category():
	if not frappe.db.exists("GRC Policy Category", "General"):
		frappe.get_doc(
			{
				"doctype": "GRC Policy Category",
				"category_name": "General",
				"description": "Default policy category. Add more from GRC Policy Category list.",
			}
		).insert(ignore_permissions=True)


def create_policy_workflow():
	if frappe.db.exists("Workflow", "GRC Policy Workflow"):
		return

	states = [
		{"state": "Draft", "doc_status": "0", "allow_edit": "GRC User"},
		{"state": "Under Review", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Approved", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Published", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Under Periodic Review", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Retired", "doc_status": "0", "allow_edit": "GRC Manager"},
	]

	transitions = [
		{
			"state": "Draft",
			"action": "Submit for Review",
			"next_state": "Under Review",
			"allowed": "GRC User",
		},
		{
			"state": "Under Review",
			"action": "Approve",
			"next_state": "Approved",
			"allowed": "GRC Manager",
		},
		{
			"state": "Under Review",
			"action": "Reject",
			"next_state": "Draft",
			"allowed": "GRC Manager",
		},
		{
			"state": "Approved",
			"action": "Publish",
			"next_state": "Published",
			"allowed": "GRC Manager",
		},
		{
			"state": "Published",
			"action": "Send for Periodic Review",
			"next_state": "Under Periodic Review",
			"allowed": "GRC Manager",
		},
		{
			"state": "Under Periodic Review",
			"action": "Re-publish",
			"next_state": "Published",
			"allowed": "GRC Manager",
		},
		{
			"state": "Under Periodic Review",
			"action": "Retire",
			"next_state": "Retired",
			"allowed": "GRC Manager",
		},
		{
			"state": "Published",
			"action": "Retire",
			"next_state": "Retired",
			"allowed": "GRC Manager",
		},
	]

	workflow = frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": "GRC Policy Workflow",
			"document_type": "GRC Policy",
			"workflow_state_field": "workflow_state",
			"is_active": 1,
			"send_email_alert": 0,
			"states": states,
			"transitions": transitions,
		}
	)
	workflow.insert(ignore_permissions=True)


def create_default_risk_category():
	if not frappe.db.exists("GRC Risk Category", "General"):
		frappe.get_doc(
			{
				"doctype": "GRC Risk Category",
				"category_name": "General",
				"description": "Default risk category. Add more (Strategic, Financial, Operational, Compliance, Reputational, Technology...) from GRC Risk Category list.",
			}
		).insert(ignore_permissions=True)


def create_risk_workflow():
	if frappe.db.exists("Workflow", "GRC Risk Workflow"):
		return

	states = [
		{"state": "Identified", "doc_status": "0", "allow_edit": "GRC User"},
		{"state": "Under Assessment", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Treatment Planned", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Monitoring", "doc_status": "0", "allow_edit": "GRC Manager"},
		{"state": "Closed", "doc_status": "0", "allow_edit": "GRC Manager"},
	]

	transitions = [
		{
			"state": "Identified",
			"action": "Begin Assessment",
			"next_state": "Under Assessment",
			"allowed": "GRC User",
		},
		{
			"state": "Under Assessment",
			"action": "Approve Treatment Plan",
			"next_state": "Treatment Planned",
			"allowed": "GRC Manager",
		},
		{
			"state": "Under Assessment",
			"action": "Send Back",
			"next_state": "Identified",
			"allowed": "GRC Manager",
		},
		{
			"state": "Treatment Planned",
			"action": "Start Monitoring",
			"next_state": "Monitoring",
			"allowed": "GRC Manager",
		},
		{
			"state": "Monitoring",
			"action": "Close Risk",
			"next_state": "Closed",
			"allowed": "GRC Manager",
		},
		{
			"state": "Closed",
			"action": "Reopen",
			"next_state": "Monitoring",
			"allowed": "GRC Manager",
		},
	]

	workflow = frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": "GRC Risk Workflow",
			"document_type": "GRC Risk",
			"workflow_state_field": "workflow_state",
			"is_active": 1,
			"send_email_alert": 0,
			"states": states,
			"transitions": transitions,
		}
	)
	workflow.insert(ignore_permissions=True)
