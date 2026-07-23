import frappe
from frappe import _
from frappe.desk.form.assign_to import add as assign_to_add
from frappe.model.document import Document


class GRCRisk(Document):
	def validate(self):
		self.calculate_risk_score()

	def calculate_risk_score(self):
		if not (self.likelihood and self.impact):
			self.risk_score = 0
			self.risk_level = None
			return

		likelihood_value = self._leading_number(self.likelihood)
		impact_value = self._leading_number(self.impact)
		score = likelihood_value * impact_value

		self.risk_score = score
		self.risk_level = self._score_to_level(score)

	@staticmethod
	def _leading_number(value):
		# Select options are stored as "3 - Possible" etc. - pull the leading digit.
		try:
			return int(str(value).split("-")[0].strip())
		except (ValueError, IndexError):
			return 0

	@staticmethod
	def _score_to_level(score):
		# Standard 5x5 risk matrix banding.
		if score >= 15:
			return "Critical"
		if score >= 10:
			return "High"
		if score >= 5:
			return "Medium"
		return "Low"

	def on_update(self):
		# ERPNext/Frappe integration: the moment treatment planning is signed off,
		# put this risk on the Risk Owner's radar using the native assignment system
		# (the same "Assigned To" mechanism used throughout ERPNext).
		if self.has_value_changed("workflow_state") and self.workflow_state == "Treatment Planned":
			self.assign_to_risk_owner()

	def assign_to_risk_owner(self):
		if not self.risk_owner:
			return

		already_assigned = frappe.get_all(
			"ToDo",
			filters={
				"reference_type": self.doctype,
				"reference_name": self.name,
				"allocated_to": self.risk_owner,
				"status": "Open",
			},
			limit=1,
		)
		if already_assigned:
			return

		assign_to_add(
			{
				"assign_to": [self.risk_owner],
				"doctype": self.doctype,
				"name": self.name,
				"description": _("Risk treatment plan approved - please execute and track the treatment actions."),
			},
			ignore_permissions=True,
		)
