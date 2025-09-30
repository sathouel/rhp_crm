# Copyright (c) 2025, ATHM and contributors
# For license information, please see license.txt
import json

import frappe
from frappe.utils import getdate
from frappe.model.document import Document

from rhp_crm.clients.appointedd import Client as AppointeddClient

class APPSettings(Document):
	
	@property
	def config(self):
		if not self.config_json:
			return frappe._dict({})
		
		if hasattr(self, '_config'):
			return self._config
		
		self._config = frappe._dict(
			json.loads(self.config_json)
		)
		return self._config
	
	@property
	def auth_config(self):
		return frappe._dict(
			self.config.get("auth", {})
		)
	
	@property
	def api_client(self):
		if hasattr(self, '_api_client'):
			return self._api_client
		
		self._api_client = AppointeddClient(
			auth_config=self.config.auth
		)
		return self._api_client
	
	@frappe.whitelist()
	def create_new_contacts(self):
		if not self.last_sync_date:
			frappe.throw("Last Sync Date is not set")

		from_date = getdate(self.last_sync_date)
		from_date_formatted = from_date.strftime("%Y-%m-%d")
		contacts = self.api_client.fetch_customers({
			"filter[updatedSince]": from_date_formatted
		})

		print(f"Found {len(contacts)} contacts")

		db_contacts = frappe.db.get_all(
			"APP Contact",
			fields=['name', 'phone']
		)
		contacts_phones = set(contact.phone for contact in db_contacts)
		db_contacts = set(contact.name for contact in db_contacts)
		for i, contact_data in enumerate(contacts):
			print(f"Processing contact {i+1} of {len(contacts)}")
			contact_id = contact_data['id']
			contact_phone = contact_data.get(
				"attributes", {}
			).get("mobile", {}).get("number")
			if (
				contact_id in db_contacts or 
				(contact_phone and contact_phone in contacts_phones)
			):
				continue

			try:
				frappe.get_doc({
					"doctype": "APP Contact",
					"contact_id": contact_id,
					"data_json": json.dumps(contact_data)
				}).save()
				contacts_phones.add(contact_phone)
			except Exception as e:
				print(f"Error processing contact {contact_id}: {e}")
				continue

		self.db_set(
			"last_sync_date",
			getdate()
		)		
	
	@frappe.whitelist()
	def check_existing_contacts_in_crm(self):
		crm_contacts = frappe.db.get_all(
			"ZC Contact",
			fields=['name', 'cleaned_phone']
		)
		crm_contacts_phones = set(contact.cleaned_phone for contact in crm_contacts)
		app_contacts = frappe.db.get_all(
			"APP Contact",
			filters={
				"exists_in_crm": 0
			},
			fields=['name', 'cleaned_phone']
		)
		app_contacts_to_update = []
		for app_contact in app_contacts:
			if app_contact.cleaned_phone in crm_contacts_phones:
				app_contacts_to_update.append(app_contact.name)
		
		if app_contacts_to_update:
			frappe.db.set_value(
				"APP Contact",
				{
					'name': ('in', app_contacts_to_update)
				},
				"exists_in_crm",
				1
			)