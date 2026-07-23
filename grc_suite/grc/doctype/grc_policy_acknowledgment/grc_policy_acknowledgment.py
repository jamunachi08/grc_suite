import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class GRCPolicyAcknowledgment(Document):
	def on_update(self):
		if self.has_value_changed("acknowledged") and self.acknowledged and not self.acknowledged_on:
			self.db_set("acknowledged_on", now_datetime())
