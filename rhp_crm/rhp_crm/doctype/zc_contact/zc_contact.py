# Copyright (c) 2025, ATHM and contributors
# For license information, please see license.txt
import re

import frappe
from frappe.model.document import Document

class ZCContact(Document):
	
	def before_save(self):
		self.set_cleaned_phone()

	def set_cleaned_phone(self):
		self.cleaned_phone = self.dirty_phone
		if not self.dirty_phone:
			self.cleaned_phone = None
			return
		
		pattern = r"[0-9]+"
		res = re.findall(pattern, self.dirty_phone)
		if res:
			self.cleaned_phone = "".join(res)

