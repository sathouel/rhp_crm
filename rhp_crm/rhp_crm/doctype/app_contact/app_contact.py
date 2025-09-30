# Copyright (c) 2025, ATHM and contributors
# For license information, please see license.txt
import json
import re

import frappe
from frappe.model.document import Document

class APPContact(Document):
	
	@property
	def data(self):
		if not self.data_json:
			return frappe._dict({})
		
		if hasattr(self, '_data'):
			return self._data
		
		self._data = frappe._dict(
			json.loads(self.data_json)
		)
		return self._data
	
	def before_save(self):
		self.parse_data()
		self.set_cleaned_phone()

	def parse_data(self):
		attributes = self.data.get("attributes", {})
		custom_fields = attributes.get("customFields", {})
		self.update({
			"first_name": attributes.get("firstname"),
			"last_name": attributes.get("lastname"),
			"phone": attributes.get("mobile", {}).get("number"),
			"email": attributes.get("email"),
			"address": custom_fields.get("address_line_"),
			"city": custom_fields.get("city"),
			"zipcode": custom_fields.get("zip_code"),
			"state": custom_fields.get("state"),
		})

	def set_cleaned_phone(self):
		self.cleaned_phone = self.phone
		if not self.phone:
			self.cleaned_phone = None
			return
		
		pattern = r"[0-9]+"
		res = re.findall(pattern, self.phone)
		if res:
			self.cleaned_phone = "".join(res)
