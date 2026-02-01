from flask import Blueprint, request, jsonify, session
from services.instagram_service import InstagramService
from utils.oauth import OAuthManager
from config import Config

# Create Blueprint
instagram_bp = Blueprint('instagram', __name__, url_prefix='/api/instagram')

# Initialize services
instagram_service = InstagramService()
oauth_manager = OAuthManager()

@instagram_bp.route('/login', methods=['GET'])
def login():
    """
    Initiate Instagram OAuth login flow
    
    Returns:
        Redirect to Instagram OAuth authorization URL
    """
    try:
        # Generate state parameter for CSRF protection
        state = oauth_manager.generate_state()
        
        # Store state in session
        session['oauth_state'] = state
        
        # Build authorization URL
        auth_url = oauth_manager.get_authorization_url(state)
        
        return jsonify({
            'success': True,
            'authorization_url': auth_url
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to initiate OAuth flow',
            'message': str(e)
        }), 500

@instagram_bp.route('/callback', methods=['GET'])
def callback():
    """
    Handle OAuth callback from Instagram/Meta
    
    Query Parameters:
        code: Authorization code
        state: OAuth state parameter
        
    Returns:
        JSON response with success status and user data or error
    """
    try:
        # Get parameters from request
        authorization_code = request.args.get('code')
        state = request.args.get('state')
        error = request.args.get('error')
        
        # Handle OAuth errors
        if error:
            return jsonify({
                'success': False,
                'error': 'OAuth authorization failed',
                'message': error
            }), 400
        
        # Validate required parameters
        if not authorization_code or not state:
            return jsonify({
                'success': False,
                'error': 'Missing required parameters',
                'message': 'Authorization code and state are required'
            }), 400
        
        # Validate state parameter
        session_state = session.pop('oauth_state', None)
        if not session_state or state != session_state:
            return jsonify({
                'success': False,
                'error': 'Invalid state parameter',
                'message': 'CSRF validation failed'
            }), 400
        
        # Additional state validation
        if not oauth_manager.validate_state(state):
            return jsonify({
                'success': False,
                'error': 'Invalid or expired state',
                'message': 'State validation failed'
            }), 400
        
        # Complete OAuth flow and fetch user data
        creator_data = instagram_service.complete_oauth_flow(authorization_code)
        
        if not creator_data:
            return jsonify({
                'success': False,
                'error': 'Failed to complete OAuth flow',
                'message': 'Unable to fetch user data from Instagram'
            }), 500
        
        return jsonify({
            'success': True,
            'message': 'Successfully connected Instagram account',
            'data': creator_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@instagram_bp.route('/creators/me', methods=['GET'])
def get_current_creator():
    """
    Get current creator's metrics from MongoDB
    
    Query Parameters:
        instagram_user_id: Instagram user ID
        
    Returns:
        JSON response with creator metrics
    """
    try:
        # Get Instagram user ID from query parameter
        instagram_user_id = request.args.get('instagram_user_id')
        
        if not instagram_user_id:
            return jsonify({
                'success': False,
                'error': 'Missing instagram_user_id parameter',
                'message': 'Instagram user ID is required'
            }), 400
        
        # Fetch creator data from MongoDB
        creator_data = instagram_service.creator_model.get_creator_by_instagram_id(instagram_user_id)
        
        if not creator_data:
            return jsonify({
                'success': False,
                'error': 'Creator not found',
                'message': 'No data found for the specified Instagram user ID'
            }), 404
        
        return jsonify({
            'success': True,
            'data': creator_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@instagram_bp.route('/creators', methods=['GET'])
def get_all_creators():
    """
    Get all creators (for admin purposes)
    
    Returns:
        JSON response with all creators data
    """
    try:
        # Get all creators (without sensitive data)
        creators = instagram_service.creator_model.get_all_creators_for_sync()
        
        # Remove sensitive data from response
        safe_creators = []
        for creator in creators:
            safe_creator = creator.copy()
            safe_creator.pop('access_token', None)
            safe_creators.append(safe_creator)
        
        return jsonify({
            'success': True,
            'data': safe_creators,
            'count': len(safe_creators)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@instagram_bp.route('/sync/<instagram_user_id>', methods=['POST'])
def sync_creator_data(instagram_user_id: str):
    """
    Manually trigger sync for a specific creator
    
    Path Parameters:
        instagram_user_id: Instagram user ID to sync
        
    Returns:
        JSON response with sync status
    """
    try:
        # Refresh creator data
        success = instagram_service.refresh_creator_data(instagram_user_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Creator data synced successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Sync failed',
                'message': 'Unable to sync creator data. Check if token is valid.'
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@instagram_bp.route('/disconnect/<instagram_user_id>', methods=['DELETE'])
def disconnect_instagram(instagram_user_id: str):
    """
    Disconnect Instagram account and delete creator data
    
    Path Parameters:
        instagram_user_id: Instagram user ID to disconnect
        
    Returns:
        JSON response with disconnection status
    """
    try:
        # Delete creator record
        success = instagram_service.creator_model.delete_creator(instagram_user_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Instagram account disconnected successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Disconnection failed',
                'message': 'Creator not found or already disconnected'
            }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500
