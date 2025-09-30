// Copyright (c) 2025, ATHM and contributors
// For license information, please see license.txt

const make_update_contacts_button = (frm) => {
	frm.add_custom_button(__("Update Contacts"), () => {
		frm.call({
			doc: frm.doc,
			method: "create_update_contacts",
			freeze: true,
			callback: (r) => {
				frappe.msgprint(__("Contacts updated"));
			},
		});
	});
}

frappe.ui.form.on('ZC Settings', {
	refresh: function(frm) {
		make_update_contacts_button(frm);
	}
});
