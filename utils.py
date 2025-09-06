import math
from datetime import datetime

def format_currency(amount, language='en'):
    """Format currency based on language preference"""
    if language == 'ne':
        return f"रू {amount:,.0f}"
    else:
        return f"NPR {amount:,.0f}"

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates using Haversine formula"""
    # Radius of the Earth in kilometers
    R = 6371.0
    
    # Convert latitude and longitude from degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Difference in coordinates
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    # Distance in kilometers
    distance = R * c
    return distance

def get_categories(language='en'):
    """Get product categories based on language"""
    if language == 'ne':
        return {
            'electronics': 'इलेक्ट्रोनिक्स',
            'clothing': 'लुगा फेसन',
            'home_garden': 'घर बगैंचा',
            'vehicles': 'सवारी साधन',
            'books': 'किताब शिक्षा',
            'sports': 'खेलकुद मनोरञ्जन',
            'services': 'सेवाहरू',
            'others': 'अन्य'
        }
    else:
        return {
            'electronics': 'Electronics',
            'clothing': 'Clothing & Fashion',
            'home_garden': 'Home & Garden',
            'vehicles': 'Vehicles',
            'books': 'Books & Education',
            'sports': 'Sports & Recreation',
            'services': 'Services',
            'others': 'Others'
        }

def format_time_ago(timestamp):
    """Format timestamp as 'time ago' string"""
    try:
        created_time = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
        now = datetime.now()
        diff = now - created_time
        
        if diff.days > 0:
            return f"{diff.days} days ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hours ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minutes ago"
        else:
            return "Just now"
    except:
        return timestamp

def validate_nepali_text(text):
    """Basic validation for Nepali text input"""
    # Check if text contains Devanagari characters
    devanagari_range = range(0x0900, 0x097F)
    has_nepali = any(ord(char) in devanagari_range for char in text)
    return has_nepali or text.isascii()

def get_location_suggestions():
    """Get common location suggestions for Nepal"""
    return [
        'Kathmandu',
        'Lalitpur',
        'Bhaktapur',
        'Pokhara',
        'Chitwan',
        'Biratnagar',
        'Birgunj',
        'Dharan',
        'Hetauda',
        'Janakpur',
        'Butwal',
        'Nepalgunj',
        'Dhangadhi',
        'Mahendranagar'
    ]

def sanitize_input(text):
    """Sanitize user input to prevent basic security issues"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&', ';']
    for char in dangerous_chars:
        text = text.replace(char, "")
    
    return text.strip()

def generate_listing_slug(title):
    """Generate URL-friendly slug from listing title"""
    import re
    
    # Convert to lowercase and replace spaces with hyphens
    slug = title.lower().replace(' ', '-')
    
    # Remove special characters except hyphens
    slug = re.sub(r'[^a-z0-9\-]', '', slug)
    
    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)
    
    # Remove leading/trailing hyphens
    slug = slug.strip('-')
    
    return slug

def is_valid_image_type(filename):
    """Check if uploaded file is a valid image type"""
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    return any(filename.lower().endswith(ext) for ext in allowed_extensions)

def compress_image_data(image_data, max_size_kb=500):
    """Compress image data if it exceeds max size"""
    import base64
    
    # Calculate current size in KB
    current_size_kb = len(image_data) * 3 / 4 / 1024  # Base64 encoding overhead
    
    if current_size_kb <= max_size_kb:
        return image_data
    
    # If compression is needed, return original for now
    # In a production app, implement actual compression
    return image_data
