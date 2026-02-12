#!/usr/bin/env python3
"""
Script to create sample Fibnest Coating records matching the UI design
Run with: bench --site finest-coating.com execute finest_coating.create_sample_coatings.create_sample_records
"""

import frappe

def create_sample_records():
    """Create sample Fibnest Coating records with child tables"""
    
    # First, delete all existing records to start fresh
    try:
        frappe.db.sql("DELETE FROM `tabFibnest Coating`")
        frappe.db.commit()
        print("✓ Cleared existing records")
    except Exception as e:
        print(f"Note: {str(e)}")
    
    # Sample data for coatings with child tables
    coatings_data = [
        {
            "title": "Bathtubs & Washbasins",
            "category": "Hotels & Resorts",
            "description": "Acrylic, Cast Iron, Fiberglass, Porcelain - Complete resurfacing & color restoration",
            "full_description": """<p>FINEST COATING specializes in restoring bathtubs and washbasins to their original glory. Our expert team uses advanced refinishing techniques to transform your old, worn-out bathroom fixtures into stunning, like-new pieces.</p>
<p><strong>Why Choose Our Service:</strong></p>
<ul>
<li>Save 75-90% compared to replacement costs</li>
<li>Same-day service available</li>
<li>All materials: Acrylic, Cast Iron, Fiberglass, Porcelain</li>
<li>Professional repair of chips, cracks, and damage</li>
<li>Custom color matching available</li>
<li>Eco-friendly, low-VOC coatings</li>
</ul>
<p>Transform your bathroom without the hassle and expense of replacement!</p>""",
            "hero_tagline": "Premium Refinishing Services",
            "hero_badge_text": "75-90%",
            "hero_badge_label": "Cost Savings",
            "status": "Active",
            "display_order": 1,
            # Child table: What We Refinish (Coating Items)
            "coating_items": [
                {
                    "item_name": "Bathtubs",
                    "item_description": "Acrylic, Cast Iron, Fiberglass, Porcelain - Complete resurfacing & color restoration"
                },
                {
                    "item_name": "Washbasins",
                    "item_description": "All types of sinks - Crack, Chip repair, stain removal, and glossy finish restoration"
                },
                {
                    "item_name": "Crack Repairs",
                    "item_description": "Professional repair of cracks, chips, holes, and surface damage"
                },
                {
                    "item_name": "Color Matching",
                    "item_description": "Custom colors and finishes to match your bathroom décor perfectly"
                },
                {
                    "item_name": "Anti-Slip Coating",
                    "item_description": "Safety coating application for slip-resistant bathtub surfaces"
                },
                {
                    "item_name": "Rust Treatment",
                    "item_description": "Complete rust removal and preventive coating for long-lasting results"
                }
            ],
            # Child table: Stats
            "stats": [
                {
                    "label": "Bathtubs Restored",
                    "value": "1000+"
                },
                {
                    "label": "Star Rating",
                    "value": "5 Star"
                },
                {
                    "label": "Warranty",
                    "value": "6 Months"
                }
            ],
            # Child table: Process Steps
            "process_steps": [
                {
                    "step_number": 1,
                    "title": "Inspection",
                    "description": "Assess damage & provide quote"
                },
                {
                    "step_number": 2,
                    "title": "Cleaning",
                    "description": "Deep clean & degrease surface"
                },
                {
                    "step_number": 3,
                    "title": "Repair",
                    "description": "Fix cracks, chips & holes"
                },
                {
                    "step_number": 4,
                    "title": "Priming",
                    "description": "Apply bonding primer coat"
                },
                {
                    "step_number": 5,
                    "title": "Coating",
                    "description": "Premium finish application"
                },
                {
                    "step_number": 6,
                    "title": "Curing",
                    "description": "24-48 hrs drying time"
                }
            ]
        },
        {
            "title": "Urinals Refinishing",
            "category": "Hotels & Resorts",
            "description": "Professional urinal resurfacing - Remove stains, restore shine, brand new look",
            "full_description": """<p>Our urinal refinishing service provides a cost-effective solution to restore commercial and residential urinals to like-new condition.</p>
<p><strong>What We Do:</strong></p>
<ul>
<li>Remove stubborn stains and buildup</li>
<li>Repair surface damage and cracks</li>
<li>Apply durable, stain-resistant coating</li>
<li>Restore original white appearance</li>
<li>Antimicrobial coating options</li>
</ul>
<p>Ideal for hotels, offices, restaurants, and public facilities.</p>""",
            "hero_tagline": "Commercial Urinal Restoration",
            "hero_badge_text": "24 Hours",
            "hero_badge_label": "Ready to Use",
            "status": "Active",
            "display_order": 2,
            "coating_items": [
                {
                    "item_name": "Wall-Mounted Urinals",
                    "item_description": "Complete refinishing of wall-mounted commercial urinals"
                },
                {
                    "item_name": "Floor-Standing Urinals",
                    "item_description": "Restoration of floor-standing urinal fixtures"
                },
                {
                    "item_name": "Stain Removal",
                    "item_description": "Deep cleaning and removal of hard water stains"
                }
            ],
            "stats": [
                {
                    "label": "Urinals Refinished",
                    "value": "500+"
                },
                {
                    "label": "Client Satisfaction",
                    "value": "98%"
                },
                {
                    "label": "Service Time",
                    "value": "4-6 Hours"
                }
            ],
            "process_steps": [
                {
                    "step_number": 1,
                    "title": "Assessment",
                    "description": "Inspect urinal condition"
                },
                {
                    "step_number": 2,
                    "title": "Deep Clean",
                    "description": "Remove all stains & buildup"
                },
                {
                    "step_number": 3,
                    "title": "Surface Prep",
                    "description": "Prepare for coating adhesion"
                },
                {
                    "step_number": 4,
                    "title": "Apply Coating",
                    "description": "Professional finish application"
                }
            ]
        },
        {
            "title": "Kitchen Items Buffing",
            "category": "Residential",
            "description": "Buffing and polishing kitchen items - Stainless steel, silver, copper restoration",
            "full_description": """<p>Professional buffing and polishing services for all kitchen items. We restore the original shine and luster to your kitchen fixtures and utensils.</p>
<p><strong>Services Include:</strong></p>
<ul>
<li>Stainless steel sink polishing</li>
<li>Copper and brass restoration</li>
<li>Silver item buffing</li>
<li>Scratch and stain removal</li>
<li>Protective coating application</li>
</ul>
<p>Make your kitchen shine like new!</p>""",
            "hero_tagline": "Kitchen Restoration Experts",
            "hero_badge_text": "Same Day",
            "hero_badge_label": "Service",
            "status": "Active",
            "display_order": 3,
            "coating_items": [
                {
                    "item_name": "Stainless Steel Sinks",
                    "item_description": "Professional polishing and scratch removal"
                },
                {
                    "item_name": "Copper Items",
                    "item_description": "Tarnish removal and shine restoration"
                },
                {
                    "item_name": "Brass Fixtures",
                    "item_description": "Buffing and protective coating"
                }
            ],
            "stats": [
                {
                    "label": "Items Restored",
                    "value": "2000+"
                },
                {
                    "label": "Customer Rating",
                    "value": "4.9★"
                }
            ]
        },
        {
            "title": "Decorative Items Buffing",
            "category": "Residential",
            "description": "Professional buffing for bathroom and kitchen surfaces - Restore shine and remove scratches",
            "full_description": """<p>Specialized buffing and polishing services for decorative bathroom and kitchen items.</p>
<p><strong>What We Polish:</strong></p>
<ul>
<li>Bathroom fixtures and fittings</li>
<li>Decorative tiles and surfaces</li>
<li>Metal accents and hardware</li>
<li>Glass and mirror surfaces</li>
</ul>""",
            "hero_tagline": "Decorative Restoration",
            "hero_badge_text": "Expert",
            "hero_badge_label": "Polishing",
            "status": "Active",
            "display_order": 4
        },
        {
            "title": "Industrial Machinery Coating",
            "category": "Industrial",
            "description": "Heavy-duty coating for industrial equipment - Corrosion and wear protection",
            "full_description": """<p>Protect your valuable industrial equipment with our specialized coating solutions designed for harsh industrial environments.</p>
<p><strong>Applications:</strong></p>
<ul>
<li>Manufacturing equipment</li>
<li>Processing machinery</li>
<li>Storage tanks and vessels</li>
<li>Conveyor systems</li>
<li>Industrial piping</li>
</ul>
<p>Our coatings provide superior protection against chemicals, heat, and mechanical wear.</p>""",
            "hero_tagline": "Industrial Protection Solutions",
            "hero_badge_text": "10+ Years",
            "hero_badge_label": "Durability",
            "status": "Active",
            "display_order": 5,
            "stats": [
                {
                    "label": "Equipment Protected",
                    "value": "300+"
                },
                {
                    "label": "Coating Lifespan",
                    "value": "10+ Years"
                }
            ]
        },
        {
            "title": "Healthcare Fixture Refinishing",
            "category": "Healthcare",
            "description": "Hospital-grade antimicrobial coatings for medical facilities",
            "full_description": """<p>Our healthcare-specific refinishing services meet the stringent requirements of medical facilities with antimicrobial coatings and hospital-grade finishes.</p>
<p><strong>Features:</strong></p>
<ul>
<li>Antimicrobial coating technology</li>
<li>Easy-to-clean surfaces</li>
<li>Chemical-resistant finish</li>
<li>Meets healthcare standards</li>
<li>Non-toxic, safe for patients</li>
</ul>
<p>Perfect for hospitals, clinics, and care facilities.</p>""",
            "hero_tagline": "Medical-Grade Refinishing",
            "hero_badge_text": "Certified",
            "hero_badge_label": "Healthcare Safe",
            "status": "Active",
            "display_order": 6,
            "stats": [
                {
                    "label": "Facilities Served",
                    "value": "50+"
                },
                {
                    "label": "Safety Rating",
                    "value": "100%"
                }
            ]
        }
    ]
    
    created_count = 0
    
    for coating_data in coatings_data:
        try:
            # Extract child table data
            coating_items = coating_data.pop("coating_items", [])
            stats = coating_data.pop("stats", [])
            process_steps = coating_data.pop("process_steps", [])
            
            # Create new record
            doc = frappe.get_doc({
                "doctype": "Fibnest Coating",
                **coating_data
            })
            
            # Add coating items
            for item in coating_items:
                doc.append("coating_items", item)
            
            # Add stats
            for stat in stats:
                doc.append("stats", stat)
            
            # Add process steps
            for step in process_steps:
                doc.append("process_steps", step)
            
            doc.insert()
            created_count += 1
            print(f"✓ Created: {coating_data['title']} (with {len(coating_items)} items, {len(stats)} stats, {len(process_steps)} steps)")
                
        except Exception as e:
            print(f"✗ Error with {coating_data['title']}: {str(e)}")
            frappe.log_error(f"Error creating Fibnest Coating: {str(e)}")
    
    frappe.db.commit()
    
    print(f"\n{'='*50}")
    print(f"Summary:")
    print(f"  Created: {created_count} records")
    print(f"{'='*50}")
    
    return {
        "success": True,
        "created": created_count
    }

if __name__ == "__main__":
    create_sample_records()
