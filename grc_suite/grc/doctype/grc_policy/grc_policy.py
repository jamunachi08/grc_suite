import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class GRCPolicy(Document):
	def validate(self):
		self.validate_dates()

	def validate_dates(self):
		if self.effective_date and self.next_review_date:
			if getdate(self.next_review_date) <= getdate(self.effective_date):
				frappe.throw(_("Next Review Date must be after the Effective Date."))

	def on_update(self):
		# Fires the ERPNext integration the moment a policy moves to "Published":
		# every Active Employee gets an acknowledgment record to sign off on.
		if self.has_value_changed("workflow_state") and self.workflow_state == "Published":
			self.create_acknowledgment_records()

	def create_acknowledgment_records(self):
		employees = frappe.get_all(
			"Employee",
			filters={"status": "Active"},
			pluck="name",
		)

		already_has = set(
			frappe.get_all(
				"GRC Policy Acknowledgment",
				filters={"policy": self.name},
				pluck="employee",
			)
		)

		created = 0
		for employee in employees:
			if employee in already_has:
				continue
			frappe.get_doc(
				{
					"doctype": "GRC Policy Acknowledgment",
					"policy": self.name,
					"employee": employee,
				}
			).insert(ignore_permissions=True)
			created += 1

		if created:
			frappe.msgprint(
				_("{0} acknowledgment record(s) created for active employees.").format(created)
			)
