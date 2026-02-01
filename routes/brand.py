from flask import Blueprint, request, jsonify
from models.brand_model import BrandModel
import re

# Create Blueprint
brand_bp = Blueprint('brand', __name__, url_prefix='/api/brand')

# Initialize model
brand_model = BrandModel()

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@brand_bp.route('/add', methods=['POST'])
def add_brand():
    """
    Add a new brand
    
    Request Body:
        company_name: Company name
        email: Company email address
        
    Returns:
        JSON response with success status
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['company_name', 'email']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': 'Missing required fields',
                'message': f'Please provide: {", ".join(missing_fields)}'
            }), 400
        
        company_name = data['company_name'].strip()
        email = data['email'].strip().lower()
        
        # Validate email
        if not validate_email(email):
            return jsonify({
                'success': False,
                'error': 'Invalid email format',
                'message': 'Please provide a valid email address'
            }), 400
        
        # Check if email already exists
        existing_brand = brand_model.get_brand_by_email(email)
        if existing_brand:
            return jsonify({
                'success': False,
                'error': 'Email already exists',
                'message': 'This email is already registered'
            }), 409
        
        # Create brand entry
        brand_data = {
            'company_name': company_name,
            'email': email
        }
        
        brand_id = brand_model.create_brand(brand_data)
        
        return jsonify({
            'success': True,
            'message': 'Brand added successfully',
            'data': {
                'id': brand_id,
                'company_name': company_name,
                'email': email
            }
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@brand_bp.route('/all', methods=['GET'])
def get_all_brands():
    """
    Get all brands
    
    Returns:
        JSON response with all brands
    """
    try:
        brands = brand_model.get_all_brands()
        
        return jsonify({
            'success': True,
            'data': brands,
            'count': len(brands)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@brand_bp.route('/<email>', methods=['GET'])
def get_brand_by_email(email):
    """
    Get brand by email
    
    Args:
        email: Email address
        
    Returns:
        JSON response with brand data
    """
    try:
        brand = brand_model.get_brand_by_email(email.lower())
        
        if not brand:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No brand found for this email'
            }), 404
        
        return jsonify({
            'success': True,
            'data': brand
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@brand_bp.route('/<email>', methods=['PUT'])
def update_brand(email):
    """
    Update brand information
    
    Args:
        email: Email address
        
    Request Body:
        company_name: Updated company name (optional)
        
    Returns:
        JSON response with updated brand
    """
    try:
        data = request.get_json()
        
        # Check if brand exists
        existing_brand = brand_model.get_brand_by_email(email.lower())
        if not existing_brand:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No brand found for this email'
            }), 404
        
        update_data = {}
        
        # Update company name if provided
        if 'company_name' in data:
            company_name = data['company_name'].strip()
            if company_name:
                update_data['company_name'] = company_name
        
        if not update_data:
            return jsonify({
                'success': False,
                'error': 'No valid data to update',
                'message': 'Please provide company_name to update'
            }), 400
        
        # Update brand
        success = brand_model.update_brand(email.lower(), update_data)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Update failed',
                'message': 'Failed to update brand'
            }), 500
        
        # Get updated brand
        updated_brand = brand_model.get_brand_by_email(email.lower())
        
        return jsonify({
            'success': True,
            'message': 'Brand updated successfully',
            'data': updated_brand
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@brand_bp.route('/<email>', methods=['DELETE'])
def delete_brand(email):
    """
    Delete brand
    
    Args:
        email: Email address
        
    Returns:
        JSON response with deletion status
    """
    try:
        success = brand_model.delete_brand(email.lower())
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Not found',
                'message': 'No brand found for this email'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Brand deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500
