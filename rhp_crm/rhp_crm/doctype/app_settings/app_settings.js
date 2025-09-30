// Copyright (c) 2025, ATHM and contributors
// For license information, please see license.txt

const make_update_contacts_button = (frm) => {
	frm.add_custom_button(__("Create New Contacts"), () => {
		frm.call({
			doc: frm.doc,
			method: "create_new_contacts",
			freeze: true,
			callback: (r) => {
				frappe.msgprint(__("Contacts created"));
			},
		});
	});

	frm.add_custom_button(__("Check Existing Contacts in CRM"), () => {
		frm.call({
			doc: frm.doc,
			method: "check_existing_contacts_in_crm",
			freeze: true,
			callback: (r) => {
				frappe.msgprint(__("Contacts checked"));
			},
		});
	});	
}

frappe.ui.form.on('APP Settings', {
	refresh: function(frm) {
		make_update_contacts_button(frm);
	}
});
