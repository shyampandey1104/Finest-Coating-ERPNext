import frappe
import json
import os
import cloudinary
import cloudinary.uploader
import cloudinary.api
from frappe import _


def get_public_file_url(file_path):
    """Convert private file paths to public accessible URLs.
    If file is in /private/files/, move it to /files/ (public).
    Returns full URL for the file."""
    if not file_path:
        return None

    # Already a full external URL (cloudinary etc)
    if file_path.startswith("http://") or file_path.startswith("https://"):
        return file_path

    # If it's a private file, make it public
    if "/private/files/" in file_path:
        file_name = file_path.split("/private/files/")[-1]
        # Try to find and update File doc
        file_docs = frappe.get_all("File",
            filters={"file_url": file_path},
            fields=["name"],
            limit=1
        )
        if not file_docs:
            file_docs = frappe.get_all("File",
                filters={"file_name": file_name},
                fields=["name"],
                limit=1
            )
        if file_docs:
            try:
                file_doc = frappe.get_doc("File", file_docs[0].name)
                if file_doc.is_private:
                    file_doc.is_private = 0
                    file_doc.save(ignore_permissions=True)
                    frappe.db.commit()
                file_path = file_doc.file_url
            except Exception:
                pass
        else:
            # No File doc found - physically copy file to public
            try:
                private_path = frappe.get_site_path("private", "files", file_name)
                public_path = frappe.get_site_path("public", "files", file_name)
                if os.path.exists(private_path) and not os.path.exists(public_path):
                    import shutil
                    shutil.copy2(private_path, public_path)
                file_path = "/files/" + file_name
            except Exception:
                pass

    return frappe.utils.get_url(file_path)

# Cloudinary Configuration
CLOUDINARY_CONFIG = {
    'cloud_name': 'dqoj9mwmb',
    'api_key': '479825479686471',
    'api_secret': 'Wj-tlHudE_Crc_a8GZ3E3XGMDGw'
}

cloudinary.config(
    cloud_name=CLOUDINARY_CONFIG['cloud_name'],
    api_key=CLOUDINARY_CONFIG['api_key'],
    api_secret=CLOUDINARY_CONFIG['api_secret']
)

CLOUDINARY_FOLDERS = {
    'about': 'Finest Coating/About',
    'benefits': 'Finest Coating/Benefits',
    'buffing': 'Finest Coating/Buffing',
    'healthcare': 'Finest Coating/Healthcare',
    'industrial': 'Finest Coating/Industrial',
    'bathtubs': 'Finest Coating/Bathtubs',
    'urinals': 'Finest Coating/Urinals',
    'kitchen': 'Finest Coating/Kitchen',
    'leftBefore': 'Finest Coating/More Images/Left Before',
    'leftAfter': 'Finest Coating/More Images/Left After',
    'rightBefore': 'Finest Coating/More Images/Right Before',
    'rightAfter': 'Finest Coating/More Images/Right After',
    'beforeAfterGallery': 'Finest Coating/Before After Transformations',
    'process': 'Finest Coating/Process',
    'hero': 'Finest Coating/Hero',
    'services': 'Finest Coating/Services',
    'industries': 'Finest Coating/Industries We Serve',
    'warranty': 'Finest Coating/Warranty Conditions',
    'faq': 'Finest Coating/Frequently Asked Questions',
    'decorative': 'Finest Coating/Decorative',
    'bathroom': 'Finest Coating/Bathroom'
}

def get_images_json_path():
    # Store in site's public files to persist across updates
    path = frappe.get_site_path('public', 'files', 'images.json')
    if not os.path.exists(path):
        # Initialize if not exists
        default_data = {k: [] for k in CLOUDINARY_FOLDERS.keys()}
        # Try to load from app's public if it was copied there
        app_path = frappe.get_app_path('finest_coating', 'public', 'images.json')
        if os.path.exists(app_path):
            with open(app_path, 'r') as f:
                return app_path
        
        with open(path, 'w') as f:
            json.dump(default_data, f, indent=2)
    return path

@frappe.whitelist(allow_guest=True)
def get_images(category=None):
    path = get_images_json_path()
    with open(path, 'r') as f:
        data = json.load(f)
    
    if category:
        return data.get(category, [])
    return data

@frappe.whitelist(allow_guest=True)
def upload_image(category, index=None, replace=False):
    if 'image' not in frappe.request.files:
        frappe.throw(_("No file uploaded"))
    
    file = frappe.request.files['image']
    if category not in CLOUDINARY_FOLDERS:
        frappe.throw(_("Invalid category"))

    folder = CLOUDINARY_FOLDERS[category]
    
    # Upload to Cloudinary
    result = cloudinary.uploader.upload(
        file,
        folder=folder,
        resource_type="image"
    )
    
    secure_url = result.get('secure_url')
    
    # Update images.json
    path = get_images_json_path()
    with open(path, 'r') as f:
        data = json.load(f)
    
    if category not in data:
        data[category] = []
    
    if index is not None:
        index = int(index)
        # Cleanup old image if exists
        if index < len(data[category]) and data[category][index]:
            old_url = data[category][index]
            delete_from_cloudinary(old_url)
        
        # Ensure array is long enough
        while len(data[category]) <= index:
            data[category].append("")
        data[category][index] = secure_url
    elif replace:
        # Delete all old images
        for old_url in data[category]:
            delete_from_cloudinary(old_url)
        data[category] = [secure_url]
    else:
        # Append to start
        data[category].insert(0, secure_url)
    
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
        
    return {
        "success": True,
        "url": secure_url,
        "category": category
    }

@frappe.whitelist(allow_guest=True)
def delete_image(url, category):
    if not url or not category:
        frappe.throw(_("URL and category required"))
    
    # Delete from Cloudinary
    delete_from_cloudinary(url)
    
    # Remove from images.json
    path = get_images_json_path()
    with open(path, 'r') as f:
        data = json.load(f)
        
    if category in data:
        data[category] = [img for img in data[category] if img != url]
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
            
    return {"success": True, "message": "Image deleted successfully"}

def delete_from_cloudinary(url):
    try:
        # Extract public_id
        import re
        match = re.search(r'/upload/(?:v\d+/)?(.+)\.[a-z]+$', url, re.IGNORECASE)
        if match:
            public_id = match.group(1)
            from urllib.parse import unquote
            public_id = unquote(public_id)
            cloudinary.uploader.destroy(public_id)
    except Exception as e:
        frappe.log_error(f"Cloudinary Delete Error: {str(e)}")

@frappe.whitelist(allow_guest=True)
def sync_images():
    # Similar to sync in server.js
    data = get_images(None)
    total_synced = 0
    
    for category, folder in CLOUDINARY_FOLDERS.items():
        try:
            # Search variants
            variants = [folder, folder.lower()]
            unique_variants = list(set([v for v in variants if v]))
            combined_urls = []
            
            for variant in unique_variants:
                result = cloudinary.api.resources(
                    type="upload",
                    prefix=variant,
                    max_results=500
                )
                if result.get('resources'):
                    urls = [r['secure_url'] for r in result['resources']]
                    combined_urls.extend(urls)
            
            if combined_urls:
                unique_urls = list(set(combined_urls))
                data[category] = unique_urls
                total_synced += len(unique_urls)
            else:
                # Keep non-cloudinary URLs if any
                data[category] = [url for url in data.get(category, []) if "cloudinary.com" not in url]
                
        except Exception as e:
            frappe.log_error(f"Sync Error for {category}: {str(e)}")
            
    path = get_images_json_path()
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
        
    return {"success": True, "totalSynced": total_synced}


# ============================================================
# Fibnest Coating API Endpoints
# ============================================================

@frappe.whitelist(allow_guest=True)
def get_coatings_list():
    """
    API 1: Fetch all active Fibnest Coating records sorted by display_order.
    Endpoint: /api/method/finest_coating.api.get_coatings_list
    Returns title, description, main_image, and child table items with image urls.
    """
    try:
        coatings = frappe.get_all(
            "Fibnest Coating",
            filters={"status": "Active"},
            fields=[
                "name", "title", "description", "full_description", "main_image", "status", "display_order",
                "hero_tagline", "hero_badge_text", "hero_badge_label", "category"
            ],
            order_by="display_order asc"
        )

        for coating in coatings:
            # Get child table items sorted by display_order
            coating["coating_items"] = frappe.get_all(
                "Fibnest Coating Items",
                filters={"parent": coating["name"], "parenttype": "Fibnest Coating"},
                fields=[
                    "item_name", "item_description", "item_image",
                    "link_to_item", "link_to_customer", "price", "display_order"
                ],
                order_by="display_order asc"
            )

            # Get Statistics
            coating["stats"] = frappe.get_all(
                "Finest Coating Stat",
                filters={"parent": coating["name"], "parenttype": "Fibnest Coating"},
                fields=["label", "value"],
                order_by="idx asc"
            )

            # Get Process Steps
            coating["process_steps"] = frappe.get_all(
                "Finest Coating Process Step",
                filters={"parent": coating["name"], "parenttype": "Fibnest Coating"},
                fields=["step_number", "title", "image", "description"],
                order_by="step_number asc"
            )

            # Resolve full image URLs
            if coating.get("main_image"):
                coating["main_image"] = get_public_file_url(coating["main_image"])

            for item in coating["coating_items"]:
                if item.get("item_image"):
                    item["item_image"] = get_public_file_url(item["item_image"])

            for step in coating["process_steps"]:
                if step.get("image"):
                    step["image"] = get_public_file_url(step["image"])

        return {"success": True, "data": coatings}

    except Exception as e:
        frappe.log_error(f"get_coatings_list Error: {str(e)}")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_coating_detail(name=None):
    """
    API 2: Fetch single Fibnest Coating record by name.
    Endpoint: /api/method/finest_coating.api.get_coating_detail?name=DOCNAME
    Returns full record with child items.
    """
    if not name:
        frappe.throw(_("Name parameter is required"))

    try:
        if not frappe.db.exists("Fibnest Coating", name):
            return {"success": False, "error": "Record not found"}

        doc = frappe.get_doc("Fibnest Coating", name)

        data = {
            "name": doc.name,
            "title": doc.title,
            "description": doc.description,
            "full_description": doc.full_description,
            "main_image": get_public_file_url(doc.main_image),
            "status": doc.status,
            "display_order": doc.display_order,
            "hero_tagline": doc.hero_tagline,
            "hero_badge_text": doc.hero_badge_text,
            "hero_badge_label": doc.hero_badge_label,
            "coating_items": [],
            "stats": [],
            "process_steps": []
        }

        # Stats
        for stat in doc.stats:
            data["stats"].append({
                "label": stat.label,
                "value": stat.value
            })

        # Process Steps
        for step in sorted(doc.process_steps, key=lambda x: x.step_number or 0):
            data["process_steps"].append({
                "step_number": step.step_number,
                "title": step.title,
                "image": get_public_file_url(step.image),
                "description": step.description
            })

        # Coating Items
        for item in sorted(doc.coating_items, key=lambda x: x.display_order or 0):
            data["coating_items"].append({
                "item_name": item.item_name,
                "item_description": item.item_description,
                "item_image": get_public_file_url(item.item_image),
                "link_to_item": item.link_to_item,
                "link_to_customer": item.link_to_customer,
                "price": item.price,
                "display_order": item.display_order
            })

        return {"success": True, "data": data}

    except Exception as e:
        frappe.log_error(f"get_coating_detail Error: {str(e)}")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_website_settings():
    """
    Fetch all data from the Finest Coating Single DocType.
    Endpoint: /api/method/finest_coating.api.get_website_settings
    Returns hero, about, stats, services, benefits, process, gallery,
    industries, testimonials, faqs, contact info - all from backend.
    """
    try:
        doc = frappe.get_doc("Finest Coating")

        data = {
            # Hero Section
            "top_bar_tagline": doc.top_bar_tagline,
            "hero_title": doc.hero_title,
            "hero_subtitle": doc.hero_subtitle,
            "hero_image": get_public_file_url(doc.hero_image),
            "hero_video_link": doc.hero_video_link,

            # Statistics
            "experience_years": doc.experience_years,
            "happy_customers": doc.happy_customers,
            "avg_rating": doc.avg_rating,

            # About Section
            "about_title": doc.about_title,
            "about_subtitle": doc.about_subtitle,
            "about_description": doc.about_description,
            "about_image_main": get_public_file_url(doc.about_image_main),
            "about_image_small": get_public_file_url(doc.about_image_small),

            # Services Section
            "services_title": doc.services_title,
            "services_subtitle": doc.services_subtitle,

            # Benefits
            "benefits_title": doc.benefits_title,
            "benefits_subtitle": doc.benefits_subtitle,
            "benefits_description": doc.benefits_description,
            "benefit_image_1": get_public_file_url(doc.benefit_image_1),
            "benefit_image_2": get_public_file_url(doc.benefit_image_2),

            # Process Section
            "process_title": doc.process_title,
            "process_subtitle": doc.process_subtitle,

            # Gallery Section
            "gallery_title": doc.gallery_title,
            "gallery_subtitle": doc.gallery_subtitle,

            # Industries Section
            "industries_title": doc.industries_title,
            "industries_subtitle": doc.industries_subtitle,

            # Testimonials Section
            "testimonials_title": doc.testimonials_title,
            "testimonials_subtitle": doc.testimonials_subtitle,

            # FAQ Section
            "faq_title": doc.faq_title,
            "faq_subtitle": doc.faq_subtitle,
            "faq_image_1": get_public_file_url(doc.faq_image_1),
            "faq_image_2": get_public_file_url(doc.faq_image_2),

            # Warranty Section
            "warranty_title": doc.warranty_title,
            "warranty_subtitle": doc.warranty_subtitle,

            # Contact Info
            "contact_email": doc.contact_email,
            "contact_phone": doc.contact_phone,
            "contact_address": doc.contact_address,
            "whatsapp_number": doc.whatsapp_number,

            # Child Tables
            "services": [],
            "benefits": [],
            "process_steps": [],
            "gallery_images": [],
            "industries": [],
            "testimonials": [],
            "faqs": [],
            "warranty_cards": [],
            "warranty_images": [],
            "care_tips": []
        }

        # Services
        for s in doc.services:
            data["services"].append({
                "title": s.title,
                "image": get_public_file_url(s.image),
                "description": s.description
            })

        # Benefits
        for b in doc.benefits:
            data["benefits"].append({
                "icon": b.icon,
                "title": b.title,
                "description": b.description
            })

        # Process Steps
        for p in sorted(doc.process_steps, key=lambda x: x.step_number or 0):
            data["process_steps"].append({
                "step_number": p.step_number,
                "title": p.title,
                "image": get_public_file_url(p.image),
                "description": p.description
            })

        # Gallery Images
        for g in doc.gallery_images:
            data["gallery_images"].append({
                "image": get_public_file_url(g.image),
                "category": g.category
            })

        # Industries
        for i in doc.industries:
            data["industries"].append({
                "name1": i.name1,
                "image": get_public_file_url(i.image)
            })

        # Testimonials
        for t in doc.testimonials:
            data["testimonials"].append({
                "name1": t.name1,
                "location": t.location,
                "rating": t.rating,
                "avatar": get_public_file_url(t.avatar),
                "content": t.content
            })

        # FAQs
        for f in doc.faqs:
            data["faqs"].append({
                "question": f.question,
                "answer": f.answer
            })

        # Warranty Cards
        for w in doc.warranty_cards:
            data["warranty_cards"].append({
                "icon": w.icon,
                "title": w.title,
                "description": w.description,
                "items": w.items
            })

        # Warranty Images
        for wi in doc.warranty_images:
            data["warranty_images"].append({
                "image": get_public_file_url(wi.image),
                "badge_text": wi.badge_text
            })

        # Care Tips
        for ct in doc.care_tips:
            data["care_tips"].append({
                "icon": ct.icon,
                "title": ct.title,
                "description": ct.description
            })

        return {"success": True, "data": data}

    except Exception as e:
        frappe.log_error(f"get_website_settings Error: {str(e)}")
        return {"success": False, "error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_lead(lead_name=None, email=None, phone=None, service_type=None, message=None):
    """
    Create a Lead from the website contact form.
    Endpoint: /api/method/finest_coating.api.create_lead
    """
    if not lead_name:
        frappe.throw(_("Name is required"))

    try:
        # Split name into first/last for Lead DocType requirement
        name_parts = lead_name.strip().split(" ", 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        # Ensure "Website" Lead Source exists
        if not frappe.db.exists("Lead Source", "Website"):
            ls = frappe.new_doc("Lead Source")
            ls.source_name = "Website"
            ls.insert(ignore_permissions=True)

        lead = frappe.new_doc("Lead")
        lead.first_name = first_name
        lead.last_name = last_name
        lead.lead_name = lead_name
        lead.email_id = email
        lead.phone = phone
        lead.mobile_no = phone
        lead.source = "Website"
        lead.status = "Lead"

        # Store service type and message in notes
        note_text = ""
        if service_type:
            note_text += f"<b>Service Required:</b> {service_type}<br>"
        if message:
            note_text += f"<b>Message:</b> {message}"

        if note_text:
            lead.append("notes", {
                "note": note_text,
                "added_by": "Administrator",
                "added_on": frappe.utils.now()
            })

        lead.insert(ignore_permissions=True)
        frappe.db.commit()

        return {"success": True, "lead": lead.name}

    except Exception as e:
        frappe.log_error(f"create_lead Error: {str(e)}")
        return {"success": False, "error": str(e)}
