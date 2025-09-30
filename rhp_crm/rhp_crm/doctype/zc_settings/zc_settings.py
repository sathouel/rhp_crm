# Copyright (c) 2025, ATHM and contributors
# For license information, please see license.txt
import json
from time import sleep
from frappe.utils import get_datetime
import frappe
from frappe.model.document import Document

from rhp_crm.clients.zoho_crm import Client as ZohoClient

class ZCSettings(Document):
	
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
		
		self._api_client = ZohoClient(
			base_url=self.config.base_url,
			base_account_url=self.config.base_account_url,
			auth_config=self.config.auth
		)
		return self._api_client
	
	@frappe.whitelist()
	def create_update_contacts(self):
		if not self.last_contacts_update_at:
			frappe.throw("Last Contacts Update At is not set")
		
		from_datetime = get_datetime(self.last_contacts_update_at)
		from_datetime_formatted = from_datetime.strftime("%Y-%m-%dT00:00:00+00:00")

		res = self.api_client.search_contacts(
			query=f"Modified_Time:greater_than:{from_datetime_formatted}"
		)
		if res.status_code != 200:
			frappe.throw(f"Failed to get contacts: {res.status_code} {res.text}")
			return
		
		contacts = res.json().get("data", [])
		for i, contact_data in enumerate(contacts):
			print(f"Processing contact {i+1} of {len(contacts)}")
			contact_id = contact_data.get("id")
			try:
				if frappe.db.exists("ZC Contact", contact_id):
					contact_doc = frappe.get_doc("ZC Contact", contact_id)
				else:
					contact_doc = frappe.get_doc({
						"doctype": "ZC Contact",
						"contact_id": contact_id
					})

				contact_doc.update({
					"contact_name": contact_data.get("Full_Name"),
					"dirty_phone": contact_data.get("Phone"),
					"email": contact_data.get("Email"),
					"data_json": json.dumps(contact_data)
				})
				contact_doc.save()
				frappe.db.commit()
			except Exception as e:
				print(f"Error processing contact {contact_id}: {e}")
				continue

		self.db_set(
			"last_contacts_update_at",
			get_datetime()
		)

	def create_remote_contacts(self, contacts: list):
		res = self.api_client.create_contacts(contacts)
		if res.status_code != 201:
			frappe.throw(f"Failed to create contacts: {res.status_code} {res.text}")
			return
	
	def create_app_contacts_in_crm(self):
		app_contacts = frappe.db.get_all(
			"APP Contact",
			filters={
				"exists_in_crm": 0
			},
			fields=['*']
		)
		formatted_contacts = [
			{
				"First_Name": app_contact.first_name,
				"Last_Name": app_contact.last_name,
				"Phone": app_contact.cleaned_phone,
				"Email": app_contact.email,
				"Mailing_Street": app_contact.address,
				"Mailing_Zip": app_contact.zipcode,
				"Mailing_City": app_contact.city,
				"Mailing_State": app_contact.state,
				"Lead_Source": "appointedd"
			} for app_contact in app_contacts
		]
		# formatted_contacts = formatted_contacts[:1]
		print("Formatted contacts: ", formatted_contacts)
		# Split into chunks of 100 and create remotely per chunk
		chunk_size = 100
		for i in range(0, len(formatted_contacts), chunk_size):
			try:
				contacts_chunk = formatted_contacts[i:i+chunk_size]
				print(f"Creating {len(contacts_chunk)} contacts ...")
				self.create_remote_contacts(contacts_chunk)
			except Exception as e:
				raise e
				print(f"Error creating contacts: {e}")
				continue