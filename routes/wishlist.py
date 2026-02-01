from flask import Blueprint, request, jsonify
from models.wishlist_model import WishlistModel
import re

# Create Blueprint
wishlist_bp = Blueprint('wishlist', __name__, url_prefix='/api/wishlist')

# Initialize model
wishlist_model = WishlistModel()

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_instagram_url(username):
    """Validate Instagram URL or username"""
    # Remove @ if present
    username = username.lstrip('@')
    
    # Check if it's a full URL
    if username.startswith('https://www.instagram.com/'):
        username = username.replace('https://www.instagram.com/', '')
    elif username.startswith('http://www.instagram.com/'):
        username = username.replace('http://www.instagram.com/', '')
    elif username.startswith('instagram.com/'):
        username = username.replace('instagram.com/', '')
    
    # Remove trailing slash if present
    username = username.rstrip('/')
    
    # Validate username format (alphanumeric, dots, underscores, 1-30 chars)
    pattern = r'^[a-zA-Z0-9._]{1,30}$'
    return re.match(pattern, username) is not None, username

@wishlist_bp.route('/add', methods=['POST'])
def add_to_wishlist():
    """
    Add creator to wishlist
    
    Request Body:
        full_name: Creator's full name
        email: Creator's email address
        instagram_id: Instagram URL or username
        
    Returns:
        JSON response with success status
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['full_name', 'email', 'instagram_id']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': f'Please provide: {", ".join(missing_fields)}'
            }), 400
        
        full_name = data['full_name'].strip()
        email = data['email'].strip().lower()
        instagram_id_input = data['instagram_id'].strip()
        
        # Validate email
        if not validate_email(email):
            return jsonify({
                'success': False,
                'error': 'Invalid email format',
                'message': 'Please provide a valid email address'
            }), 400
        
        # Validate Instagram ID
        is_valid_instagram, instagram_username = validate_instagram_url(instagram_id_input)
        if not is_valid_instagram:
            return jsonify({
                'success': False,
                'error': 'Invalid Instagram ID',
                'message': 'Please provide a valid Instagram username or URL'
            }), 400
        
        # Check if email already exists
        existing_entry = wishlist_model.get_wishlist_by_email(email)
        if existing_entry:
            return jsonify({
                'success': False,
                'error': 'Email already exists',
                'message': 'This email is already registered in the wishlist'
            }), 409
        
        # Create wishlist entry
        wishlist_data = {
            'full_name': full_name,
            'email': email,
            'instagram_username': instagram_username,
            'instagram_url': f'https://www.instagram.com/{instagram_username}'
        }
        
        entry_id = wishlist_model.create_wishlist_entry(wishlist_data)
        
        return jsonify({
            'success': True,
            'message': 'Successfully added to wishlist',
            'data': {
                'id': entry_id,
                'full_name': full_name,
                'email': email,
                'instagram_username': instagram_username,
                'instagram_url': f'https://www.instagram.com/{instagram_username}'
            }
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@wishlist_bp.route('/all', methods=['GET'])
def get_all_wishlist():
    """
    Get all wishlist entries
    
    Returns:
        JSON response with all wishlist entries
    """
    try:
        entries = wishlist_model.get_all_wishlist_entries()
        
        return jsonify({
            'success': True,
            'data': entries,
            'count': len(entries)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@wishlist_bp.route('/<email>', methods=['GET'])
def get_wishlist_by_email(email):
    """
    Get wishlist entry by email
    
    Args:
        email: Email address
        
    Returns:
        JSON response with wishlist entry
    """
    try:
        entry = wishlist_model.get_wishlist_by_email(email.lower())
        
        if not entry:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No wishlist entry found for this email'
            }), 404
        
        return jsonify({
            'success': True,
            'data': entry
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@wishlist_bp.route('/<email>', methods=['PUT'])
def update_wishlist(email):
    """
    Update wishlist entry
    
    Args:
        email: Email address
        
    Request Body:
        full_name: Updated full name (optional)
        instagram_id: Updated Instagram ID (optional)
        
    Returns:
        JSON response with updated entry
    """
    try:
        data = request.get_json()
        
        # Check if entry exists
        existing_entry = wishlist_model.get_wishlist_by_email(email.lower())
        if not existing_entry:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No wishlist entry found for this email'
            }), 404
        
        update_data = {}
        
        # Update full name if provided
        if 'full_name' in data:
            full_name = data['full_name'].strip()
            if full_name:
                update_data['full_name'] = full_name
        
        # Update Instagram ID if provided
        if 'instagram_id' in data:
            instagram_id_input = data['instagram_id'].strip()
            if instagram_id_input:
                is_valid_instagram, instagram_username = validate_instagram_url(instagram_id_input)
                if not is_valid_instagram:
                    return jsonify({
                        'success': False,
                        'error': 'Invalid Instagram ID',
                        'message': 'Please provide a valid Instagram username or URL'
                    }), 400
                
                update_data['instagram_username'] = instagram_username
                update_data['instagram_url'] = f'https://www.instagram.com/{instagram_username}'
        
        if not update_data:
            return jsonify({
                'success': False,
                'error': 'No valid data to update',
                'message': 'Please provide at least one field to update'
            }), 400
        
        # Update entry
        success = wishlist_model.update_wishlist_entry(email.lower(), update_data)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Update failed',
                'message': 'Failed to update wishlist entry'
            }), 500
        
        # Get updated entry
        updated_entry = wishlist_model.get_wishlist_by_email(email.lower())
        
        return jsonify({
            'success': True,
            'message': 'Wishlist entry updated successfully',
            'data': updated_entry
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@wishlist_bp.route('/<email>', methods=['DELETE'])
def delete_wishlist(email):
    """
    Delete wishlist entry
    
    Args:
        email: Email address
        
    Returns:
        JSON response with deletion status
    """
    try:
        success = wishlist_model.delete_wishlist_entry(email.lower())
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No wishlist entry found for this email'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Wishlist entry deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500
