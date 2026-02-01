from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timezone
import logging
from services.instagram_service import InstagramService
from utils.oauth import OAuthManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InstagramSyncJob:
    """Background job for syncing Instagram data"""
    
    def __init__(self, app=None):
        self.scheduler = None
        self.instagram_service = InstagramService()
        self.oauth_manager = OAuthManager()
        self.app = app
        
    def init_app(self, app):
        """Initialize with Flask app"""
        self.app = app
        
    def start_scheduler(self):
        """Start the background scheduler"""
        if self.scheduler is None:
            self.scheduler = BackgroundScheduler()
            
            # Add sync job to run every 24 hours
            self.scheduler.add_job(
                func=self.sync_all_creators,
                trigger=IntervalTrigger(hours=24),
                id='instagram_sync_job',
                name='Sync Instagram creator data',
                replace_existing=True
            )
            
            # Add cleanup job to run every hour
            self.scheduler.add_job(
                func=self.cleanup_expired_states,
                trigger=IntervalTrigger(hours=1),
                id='cleanup_states_job',
                name='Clean up expired OAuth states',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info("Instagram sync scheduler started")
    
    def stop_scheduler(self):
        """Stop the background scheduler"""
        if self.scheduler:
            self.scheduler.shutdown()
            self.scheduler = None
            logger.info("Instagram sync scheduler stopped")
    
    def sync_all_creators(self):
        """
        Sync all creators' Instagram data
        This job runs automatically every 24 hours
        """
        logger.info("Starting scheduled Instagram sync for all creators")
        
        try:
            # Get all creators with tokens
            creators = self.instagram_service.creator_model.get_all_creators_for_sync()
            
            if not creators:
                logger.info("No creators found for sync")
                return
            
            success_count = 0
            error_count = 0
            
            for creator in creators:
                instagram_user_id = creator.get('instagram_user_id')
                
                if not instagram_user_id:
                    logger.warning(f"Creator missing instagram_user_id: {creator.get('_id')}")
                    continue
                
                try:
                    # Check if token is expired
                    token_expires_at = creator.get('token_expires_at')
                    if token_expires_at and self.oauth_manager.is_token_expired(token_expires_at):
                        logger.warning(f"Token expired for user {instagram_user_id}, skipping sync")
                        continue
                    
                    # Refresh creator data
                    success = self.instagram_service.refresh_creator_data(instagram_user_id)
                    
                    if success:
                        success_count += 1
                        logger.info(f"Successfully synced creator {instagram_user_id}")
                    else:
                        error_count += 1
                        logger.error(f"Failed to sync creator {instagram_user_id}")
                        
                except Exception as e:
                    error_count += 1
                    logger.error(f"Error syncing creator {instagram_user_id}: {str(e)}")
            
            logger.info(f"Sync completed: {success_count} successful, {error_count} failed")
            
        except Exception as e:
            logger.error(f"Error in sync_all_creators: {str(e)}")
    
    def sync_single_creator(self, instagram_user_id: str) -> bool:
        """
        Manually sync a single creator
        
        Args:
            instagram_user_id: Instagram user ID to sync
            
        Returns:
            bool: True if successful, False otherwise
        """
        logger.info(f"Manual sync requested for creator {instagram_user_id}")
        
        try:
            success = self.instagram_service.refresh_creator_data(instagram_user_id)
            
            if success:
                logger.info(f"Successfully synced creator {instagram_user_id}")
            else:
                logger.error(f"Failed to sync creator {instagram_user_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error syncing creator {instagram_user_id}: {str(e)}")
            return False
    
    def cleanup_expired_states(self):
        """
        Clean up expired OAuth states
        This job runs automatically every hour
        """
        logger.info("Cleaning up expired OAuth states")
        
        try:
            self.oauth_manager.cleanup_expired_states()
            logger.info("OAuth states cleanup completed")
            
        except Exception as e:
            logger.error(f"Error cleaning up OAuth states: {str(e)}")
    
    def get_scheduler_status(self) -> dict:
        """
        Get the current status of the scheduler
        
        Returns:
            dict: Scheduler status information
        """
        if not self.scheduler:
            return {
                'running': False,
                'jobs': []
            }
        
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': job.next_run_time.isoformat() if job.next_run_time else None
            })
        
        return {
            'running': self.scheduler.running,
            'jobs': jobs
        }

# Global instance
sync_job = InstagramSyncJob()

def init_sync_job(app):
    """Initialize sync job with Flask app"""
    sync_job.init_app(app)
    
    # Start scheduler when app is ready
    with app.app_context():
        sync_job.start_scheduler()
    
    # Stop scheduler when app shuts down
    import atexit
    atexit.register(lambda: sync_job.stop_scheduler())
    
    return sync_job
