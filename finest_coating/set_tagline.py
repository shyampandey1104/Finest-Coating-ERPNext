"""
Script to set top_bar_tagline value
"""
import frappe

def set_top_bar_tagline():
    doc = frappe.get_doc("Finest Coating")
    doc.top_bar_tagline = "PREMIUM BATH SOLUTIONS"
    doc.save()
    frappe.db.commit()
    print(f"✅ top_bar_tagline set to: '{doc.top_bar_tagline}'")
    return True

if __name__ == '__main__':
    set_top_bar_tagline()
