from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from routes.instagram import instagram_bp
from routes.wishlist import wishlist_bp
from routes.brand import brand_bp
from jobs.sync_instagram import init_sync_job

def create_app():
    """Create and configure Flask application"""
    
    # Initialize Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(Config)
    
    # Validate configuration
    Config.validate_config()
    
    # Enable CORS for all routes
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(instagram_bp)
    app.register_blueprint(wishlist_bp)
    app.register_blueprint(brand_bp)
    
    # Initialize background sync job
    sync_job = init_sync_job(app)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'Instagram Backend API',
            'version': '1.0.0'
        })
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint with API information"""
        return jsonify({
            'service': 'Instagram Backend API',
            'version': '1.0.0',
            'endpoints': {
                'oauth': '/api/instagram/login',
                'callback': '/api/instagram/callback',
                'creators_me': '/api/instagram/creators/me',
                'creators': '/api/instagram/creators',
                'sync': '/api/instagram/sync/<instagram_user_id>',
                'disconnect': '/api/instagram/disconnect/<instagram_user_id>',
                'wishlist_add': '/api/wishlist/add',
                'wishlist_all': '/api/wishlist/all',
                'wishlist_get': '/api/wishlist/<email>',
                'wishlist_update': '/api/wishlist/<email>',
                'wishlist_delete': '/api/wishlist/<email>',
                'brand_add': '/api/brand/add',
                'brand_all': '/api/brand/all',
                'brand_get': '/api/brand/<email>',
                'brand_update': '/api/brand/<email>',
                'brand_delete': '/api/brand/<email>',
                'health': '/health'
            }
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Not found',
            'message': 'The requested endpoint does not exist'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An unexpected error occurred'
        }), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'success': False,
            'error': 'Bad request',
            'message': 'The request is invalid'
        }), 400
    
    # Scheduler status endpoint
    @app.route('/api/scheduler/status', methods=['GET'])
    def scheduler_status():
        """Get background scheduler status"""
        return jsonify({
            'success': True,
            'data': sync_job.get_scheduler_status()
        })
    
    return app

if __name__ == '__main__':
    # Create app
    app = create_app()
    
    # Run development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
