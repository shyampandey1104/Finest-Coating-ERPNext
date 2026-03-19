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

    # If it's a full URL to our own site, strip the domain to process it as a local path
    base_url = frappe.utils.get_url()
    if file_path.startswith(base_url):
        file_path = file_path.replace(base_url, "")
    
    # Also check for common variations of the domain
    for domain in ["https://finestcoating.com", "http://finestcoating.com", "https://finest-coating.com", "http://finest-coating.com"]:
        if file_path.startswith(domain):
            file_path = file_path.replace(domain, "")

    # If it's an external URL (not ours), return it as is
    if file_path.startswith("http"):
        return file_path

    # Handle URL encoding (e.g. %20 for spaces)
    from urllib.parse import unquote
    file_path = unquote(file_path)

    # If it's a private file, try to make it public
    if "/private/files/" in file_path:
        file_name = file_path.split("/private/files/")[-1]
        public_path = frappe.get_site_path("public", "files", file_name)
        
        if os.path.exists(public_path):
            file_path = "/files/" + file_name

        # If not in public, try to find the record and move it
        else:
            file_record = frappe.db.get_value("File", {"file_url": file_path}, ["name", "is_private"], as_dict=True)
            if not file_record:
                file_record = frappe.db.get_value("File", {"file_name": file_name}, ["name", "is_private"], as_dict=True)
                
            if file_record:
                try:
                    # Direct DB updates are safer than fdoc.save() for this specific case
                    frappe.db.set_value("File", file_record.name, "is_private", 0)
                    new_public_url = "/files/" + file_name
                    frappe.db.set_value("File", file_record.name, "file_url", new_public_url)
                    frappe.db.commit()
                    
                    # Physical move
                    private_path = frappe.get_site_path("private", "files", file_name)
                    if os.path.exists(private_path):
                        import shutil
                        shutil.copy2(private_path, public_path)
                    
                    file_path = new_public_url
                except Exception:
                    pass
            else:
                # Physical fallback if no DB record
                private_path = frappe.get_site_path("private", "files", file_name)
                if os.path.exists(private_path):
                    import shutil
                    if not os.path.exists(public_path):
                        shutil.copy2(private_path, public_path)
                    file_path = "/files/" + file_name

    # Prepend site URL if it's a local relative path starting with /
    if file_path.startswith("/") and not file_path.startswith("http"):
        return frappe.utils.get_url() + file_path
        
    return file_path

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
            "before_images": [],
            "after_images": [],
            "industries": [],
            "testimonials": [],
            "faqs": [],
            "warranty_cards": [],
            "warranty_images": [],
            "care_tips": []
        }

        # Services - fetch from Finest Coating child table
        try:
            services_list = frappe.get_all(
                "Finest Coating Service",
                filters={"parent": "Finest Coating"},
                fields=["name", "title", "image", "description"],
                order_by="idx",
                ignore_permissions=True
            )
            for s in services_list:
                stitle = s.get('title') or ''
                if not stitle:
                    continue
                data["services"].append({
                    "name": stitle,
                    "title": stitle,
                    "category": '',
                    "image": get_public_file_url(s.get('image')) if s.get('image') else None,
                    "description": s.get('description') or '',
                    "full_description": '',
                    "hero_tagline": '',
                    "hero_badge_text": '',
                    "hero_badge_label": '',
                    "stats": [],
                    "coating_items": [],
                    "process_steps": [],
                    "gallery_images": [],
                })
        except Exception as e:
            frappe.log_error(f"Services Fetch Error: {str(e)}")

        # Benefits
        try:
            benefits = frappe.get_all("Finest Coating Benefit", filters={"parent": "Finest Coating"}, fields=["icon", "title", "description"], order_by="idx", ignore_permissions=True)
            for b in benefits:
                try:
                    data["benefits"].append({
                        "icon": b.get('icon'),
                        "title": b.get('title'),
                        "description": b.get('description')
                    })
                except Exception: continue
        except Exception: pass

        # Process Steps
        try:
            steps = frappe.get_all("Finest Coating Process Step", filters={"parent": "Finest Coating"}, fields=["step_number", "title", "image", "description"], order_by="step_number", ignore_permissions=True)
            for p in steps:
                try:
                    data["process_steps"].append({
                        "step_number": p.get('step_number'),
                        "title": p.get('title'),
                        "image": get_public_file_url(p.get('image')) if p.get('image') else None,
                        "description": p.get('description')
                    })
                except Exception: continue
        except Exception: pass

        # Gallery Images
        try:
            gallery = frappe.get_all("Finest Coating Gallery Image", filters={"parent": "Finest Coating"}, fields=["image", "category"], order_by="idx", ignore_permissions=True)
            for g in gallery:
                try:
                    data["gallery_images"].append({
                        "image": get_public_file_url(g.get('image')) if g.get('image') else None,
                        "category": g.get('category')
                    })
                except Exception: continue
        except Exception: pass

        # Before Images
        try:
            before = frappe.get_all("Finest Coating Before Image", filters={"parent": "Finest Coating"}, fields=["image", "caption"], order_by="idx", ignore_permissions=True)
            for b in before:
                try:
                    data["before_images"].append({
                        "image": get_public_file_url(b.get('image')) if b.get('image') else None,
                        "caption": b.get('caption') or ""
                    })
                except Exception: continue
        except Exception: pass

        # After Images
        try:
            after = frappe.get_all("Finest Coating After Image", filters={"parent": "Finest Coating"}, fields=["image", "caption"], order_by="idx", ignore_permissions=True)
            for a in after:
                try:
                    data["after_images"].append({
                        "image": get_public_file_url(a.get('image')) if a.get('image') else None,
                        "caption": a.get('caption') or ""
                    })
                except Exception: continue
        except Exception: pass

        # Industries
        try:
            industries = frappe.get_all("Finest Coating Industry", filters={"parent": "Finest Coating"}, fields=["name1", "image"], order_by="idx", ignore_permissions=True)
            for i in industries:
                try:
                    data["industries"].append({
                        "name1": i.get('name1'),
                        "image": get_public_file_url(i.get('image')) if i.get('image') else None
                    })
                except Exception: continue
        except Exception: pass

        # Testimonials
        try:
            testimonials = frappe.get_all("Finest Coating Testimonial", filters={"parent": "Finest Coating"}, fields=["name1", "location", "rating", "avatar", "content"], order_by="idx", ignore_permissions=True)
            for t in testimonials:
                try:
                    data["testimonials"].append({
                        "name1": t.get('name1'),
                        "location": t.get('location'),
                        "rating": t.get('rating'),
                        "avatar": get_public_file_url(t.get('avatar')) if t.get('avatar') else None,
                        "content": t.get('content')
                    })
                except Exception: continue
        except Exception: pass

        # FAQs
        try:
            faqs = frappe.get_all("Finest Coating FAQ", filters={"parent": "Finest Coating"}, fields=["question", "answer"], order_by="idx", ignore_permissions=True)
            for f in faqs:
                try:
                    data["faqs"].append({
                        "question": f.get('question'),
                        "answer": f.get('answer')
                    })
                except Exception: continue
        except Exception: pass

        # Warranty Cards
        try:
            wcards = frappe.get_all("Finest Coating Warranty Card", filters={"parent": "Finest Coating"}, fields=["icon", "title", "description", "items"], order_by="idx", ignore_permissions=True)
            for w in wcards:
                try:
                    data["warranty_cards"].append({
                        "icon": w.get('icon'),
                        "title": w.get('title'),
                        "description": w.get('description'),
                        "items": w.get('items')
                    })
                except Exception: continue
        except Exception: pass

        # Warranty Images
        try:
            wimgs = frappe.get_all("Finest Coating Warranty Image", filters={"parent": "Finest Coating"}, fields=["image", "badge_text"], order_by="idx", ignore_permissions=True)
            for wi in wimgs:
                try:
                    data["warranty_images"].append({
                        "image": get_public_file_url(wi.get('image')) if wi.get('image') else None,
                        "badge_text": wi.get('badge_text')
                    })
                except Exception: continue
        except Exception: pass

        # Care Tips
        try:
            ctips = frappe.get_all("Finest Coating Care Tip", filters={"parent": "Finest Coating"}, fields=["icon", "title", "description"], order_by="idx", ignore_permissions=True)
            for ct in ctips:
                try:
                    data["care_tips"].append({
                        "icon": ct.get('icon'),
                        "title": ct.get('title'),
                        "description": ct.get('description')
                    })
                except Exception: continue
        except Exception: pass

        return {"success": True, "data": data}

    except Exception as e:
        import traceback
        frappe.log_error(title="get_website_settings Error", message=traceback.format_exc())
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
        lead_source = "Website"
        if not frappe.db.exists("Lead Source", lead_source):
            try:
                ls = frappe.new_doc("Lead Source")
                ls.source_name = lead_source
                ls.insert(ignore_permissions=True)
                frappe.db.commit()
            except Exception as e:
                frappe.log_error(f"Error creating Lead Source: {str(e)}")

        # Create Lead
        lead = frappe.new_doc("Lead")
        lead.first_name = first_name
        lead.last_name = last_name
        lead.lead_name = lead_name
        lead.email_id = email
        lead.phone = phone
        lead.mobile_no = phone
        lead.whatsapp_no = phone
        lead.source = lead_source
        lead.status = "Lead"
        lead.job_title = service_type # Put service type here for quick visibility

        # Store service type and message in notes
        note_text = ""
        if service_type:
            note_text += f"Service Required: {service_type}\n"
        if message:
            note_text += f"Message: {message}"

        if note_text:
            # Traditional note child table
            lead.append("notes", {
                "note": note_text.replace("\n", "<br>"),
                "added_by": "Administrator",
                "added_on": frappe.utils.now()
            })

        lead.insert(ignore_permissions=True)
        
        # Add a comment (Visible in Timeline)
        if note_text:
            lead.add_comment("Comment", text=note_text)
            
        frappe.db.commit()

        return {"success": True, "lead": lead.name}

    except Exception as e:
        frappe.log_error(f"create_lead Error: {str(e)}")
        # Don't throw for guest to avoid 500 on frontend if possible, 
        # but returning success: False allows frontend to know
        return {"success": False, "error": str(e)}

@frappe.whitelist(allow_guest=True)
def get_services_detail(name):
    """
    Fetch a single Services by name.
    """
    try:
        if not frappe.db.exists("Services", name):
            return {"success": False, "error": "Not Found"}
            
        doc = frappe.get_doc("Services", name)

        data = {
            "name": doc.name,
            "title": doc.title,
            "description": doc.description,
            "full_description": doc.full_description,
            "hero_tagline": doc.hero_tagline,
            "hero_badge_text": doc.hero_badge_text,
            "hero_badge_label": doc.hero_badge_label,
            "main_image": get_public_file_url(doc.main_image),
            "stats": [],
            "coating_items": [],
            "process_steps": []
        }

        for s in doc.stats:
            data["stats"].append({
                "value": s.value,
                "label": s.label
            })

        for i in doc.coating_items:
            data["coating_items"].append({
                "item_name": i.item_name,
                "item_description": i.item_description,
                "item_image": get_public_file_url(i.item_image)
            })

        for p in sorted(doc.process_steps, key=lambda x: x.step_number or 0):
            data["process_steps"].append({
                "step_number": p.step_number,
                "title": p.title,
                "description": p.description,
                "image": get_public_file_url(p.image)
            })

        return {"success": True, "data": data}

    except Exception as e:
        import traceback
        frappe.log_error(title="get_services_detail Error", message=traceback.format_exc())
        return {"success": False, "error": str(e)}
