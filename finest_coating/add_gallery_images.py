"""
Script to add sample gallery images to ALL coating items
"""
import frappe

def add_gallery_images():
    # Expanded sample image URLs
    sample_images = {
        'bathtub': 'https://images.unsplash.com/photo-1584622650111-993a426fbf0a?w=800',
        'bathroom': 'https://images.unsplash.com/photo-1552321554-5fefe8c9ef14?w=800',
        'washbasin': 'https://images.unsplash.com/photo-1585821569360-8a7e3922fdb5?w=800',
        'urinal': 'https://images.unsplash.com/photo-1620626011761-996317b8d101?w=800',
        'industrial_1': 'https://images.unsplash.com/photo-1581092160562-40aa08e78837?w=800',  # Factory
        'industrial_2': 'https://images.unsplash.com/photo-1565793298595-6a879b1d9492?w=800',  # Machinery
        'healthcare_1': 'https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=800',  # Hospital
        'healthcare_2': 'https://images.unsplash.com/photo-1631217868264-e5b90bb7e133?w=800',  # Medical
        'kitchen_1': 'https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800',  # Kitchen sink
        'kitchen_2': 'https://images.unsplash.com/photo-1556909172-54557c7e4fb7?w=800',  # Modern kitchen
        'decorative_1': 'https://images.unsplash.com/photo-1600585152915-d208bec867a1?w=800',  # Bathroom decor
        'decorative_2': 'https://images.unsplash.com/photo-1552321554-5fefe8c9ef14?w=800',  # Interior
    }
    
    total_added = 0
    
    # 1. Bathtubs & Washbasins
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Bathtubs & Washbasins')
        if len(doc.coating_items) >= 2:
            doc.coating_items[0].item_image = sample_images['bathtub']
            doc.coating_items[0].item_name = 'Luxury Bathtub Refinishing Work'
            doc.coating_items[1].item_image = sample_images['washbasin']
            doc.coating_items[1].item_name = 'Modern Washbasin Restoration Work'
            doc.save()
            total_added += 2
            print('✓ Added 2 gallery images to Bathtubs & Washbasins')
    except Exception as e:
        print(f'✗ Error with Bathtubs & Washbasins: {str(e)}')
    
    # 2. Urinals Refinishing
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Urinals Refinishing')
        if len(doc.coating_items) >= 2:
            doc.coating_items[0].item_image = sample_images['urinal']
            doc.coating_items[0].item_name = 'Commercial Urinal Refinishing'
            doc.coating_items[1].item_image = sample_images['bathroom']
            doc.coating_items[1].item_name = 'Urinal Restoration Work'
            doc.save()
            total_added += 2
            print('✓ Added 2 gallery images to Urinals Refinishing')
    except Exception as e:
        print(f'✗ Error with Urinals Refinishing: {str(e)}')
    
    # 3. Kitchen Items Buffing
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Kitchen Items Buffing')
        if len(doc.coating_items) >= 2:
            doc.coating_items[0].item_image = sample_images['kitchen_1']
            doc.coating_items[0].item_name = 'Stainless Steel Sink Polishing'
            doc.coating_items[1].item_image = sample_images['kitchen_2']
            doc.coating_items[1].item_name = 'Kitchen Restoration Work'
            doc.save()
            total_added += 2
            print('✓ Added 2 gallery images to Kitchen Items Buffing')
    except Exception as e:
        print(f'✗ Error with Kitchen Items Buffing: {str(e)}')
    
    # 4. Decorative Items Buffing
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Decorative Items Buffing')
        # This service might not have coating_items, so create some
        if len(doc.coating_items) == 0:
            doc.append('coating_items', {
                'item_name': 'Bathroom Fixtures Buffing',
                'item_description': 'Professional polishing of decorative bathroom fixtures',
                'item_image': sample_images['decorative_1']
            })
            doc.append('coating_items', {
                'item_name': 'Decorative Surface Restoration',
                'item_description': 'Expert restoration of decorative surfaces',
                'item_image': sample_images['decorative_2']
            })
        else:
            if len(doc.coating_items) >= 1:
                doc.coating_items[0].item_image = sample_images['decorative_1']
                doc.coating_items[0].item_name = 'Bathroom Fixtures Buffing'
            if len(doc.coating_items) >= 2:
                doc.coating_items[1].item_image = sample_images['decorative_2']
                doc.coating_items[1].item_name = 'Decorative Surface Restoration'
        doc.save()
        total_added += 2
        print('✓ Added 2 gallery images to Decorative Items Buffing')
    except Exception as e:
        print(f'✗ Error with Decorative Items Buffing: {str(e)}')
    
    # 5. Industrial Machinery Coating
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Industrial Machinery Coating')
        # This service might not have coating_items, so create some
        if len(doc.coating_items) == 0:
            doc.append('coating_items', {
                'item_name': 'Industrial Equipment Coating',
                'item_description': 'Heavy-duty protective coating for manufacturing equipment',
                'item_image': sample_images['industrial_1']
            })
            doc.append('coating_items', {
                'item_name': 'Machinery Protection Work',
                'item_description': 'Corrosion-resistant coating application',
                'item_image': sample_images['industrial_2']
            })
        else:
            if len(doc.coating_items) >= 1:
                doc.coating_items[0].item_image = sample_images['industrial_1']
                doc.coating_items[0].item_name = 'Industrial Equipment Coating'
            if len(doc.coating_items) >= 2:
                doc.coating_items[1].item_image = sample_images['industrial_2']
                doc.coating_items[1].item_name = 'Machinery Protection Work'
        doc.save()
        total_added += 2
        print('✓ Added 2 gallery images to Industrial Machinery Coating')
    except Exception as e:
        print(f'✗ Error with Industrial Machinery Coating: {str(e)}')
    
    # 6. Healthcare Fixture Refinishing
    try:
        doc = frappe.get_doc('Fibnest Coating', 'Healthcare Fixture Refinishing')
        # This service might not have coating_items, so create some
        if len(doc.coating_items) == 0:
            doc.append('coating_items', {
                'item_name': 'Hospital Fixture Refinishing',
                'item_description': 'Antimicrobial coating for medical facilities',
                'item_image': sample_images['healthcare_1']
            })
            doc.append('coating_items', {
                'item_name': 'Medical Equipment Coating',
                'item_description': 'Healthcare-safe surface restoration',
                'item_image': sample_images['healthcare_2']
            })
        else:
            if len(doc.coating_items) >= 1:
                doc.coating_items[0].item_image = sample_images['healthcare_1']
                doc.coating_items[0].item_name = 'Hospital Fixture Refinishing'
            if len(doc.coating_items) >= 2:
                doc.coating_items[1].item_image = sample_images['healthcare_2']
                doc.coating_items[1].item_name = 'Medical Equipment Coating'
        doc.save()
        total_added += 2
        print('✓ Added 2 gallery images to Healthcare Fixture Refinishing')
    except Exception as e:
        print(f'✗ Error with Healthcare Fixture Refinishing: {str(e)}')
    
    frappe.db.commit()
    print(f'\n{"="*50}')
    print(f'✅ Successfully added {total_added} gallery images across all services!')
    print(f'{"="*50}')
    return True

if __name__ == '__main__':
    add_gallery_images()
