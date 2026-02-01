import requests
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from config import Config
from models.creator_model import CreatorModel
from utils.oauth import OAuthManager

class InstagramService:
    """Service for interacting with Instagram Graph API"""
    
    def __init__(self):
        self.api_url = Config.INSTAGRAM_API_URL
        self.creator_model = CreatorModel()
        self.oauth_manager = OAuthManager()
    
    def get_user_pages(self, access_token: str) -> Optional[List[Dict[str, Any]]]:
        """
        Get Facebook pages associated with the user
        
        Args:
            access_token: User's access token
            
        Returns:
            List of pages or None if failed
        """
        url = f"{self.api_url}/me/accounts"
        params = {
            'access_token': access_token,
            'fields': 'id,name,instagram_business_account'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching user pages: {e}")
            return None
    
    def get_instagram_business_account(self, page_id: str, access_token: str) -> Optional[Dict[str, Any]]:
        """
        Get Instagram Business Account for a Facebook Page
        
        Args:
            page_id: Facebook Page ID
            access_token: User's access token
            
        Returns:
            Instagram Business Account data or None if failed
        """
        url = f"{self.api_url}/{page_id}"
        params = {
            'access_token': access_token,
            'fields': 'instagram_business_account{id,username,profile_picture_url,followers_count,media_count}'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('instagram_business_account')
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Instagram Business Account: {e}")
            return None
    
    def get_user_media(self, instagram_user_id: str, access_token: str, limit: int = 25) -> Optional[List[Dict[str, Any]]]:
        """
        Get user's media posts
        
        Args:
            instagram_user_id: Instagram User ID
            access_token: User's access token
            limit: Number of posts to fetch
            
        Returns:
            List of media objects or None if failed
        """
        url = f"{self.api_url}/{instagram_user_id}/media"
        params = {
            'access_token': access_token,
            'fields': 'id,media_type,media_url,caption,like_count,comments_count,timestamp',
            'limit': limit
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching user media: {e}")
            return None
    
    def get_media_insights(self, media_id: str, access_token: str) -> Optional[Dict[str, Any]]:
        """
        Get insights for a specific media post
        
        Args:
            media_id: Media ID
            access_token: User's access token
            
        Returns:
            Media insights or None if failed
        """
        url = f"{self.api_url}/{media_id}/insights"
        params = {
            'access_token': access_token,
            'metric': 'engagement,impressions,reach'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching media insights: {e}")
            return None
    
    def calculate_engagement_metrics(self, media_list: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate engagement metrics from media data
        
        Args:
            media_list: List of media objects
            
        Returns:
            Dictionary with engagement metrics
        """
        if not media_list:
            return {
                'average_likes': 0.0,
                'average_comments': 0.0,
                'engagement_rate': 0.0
            }
        
        total_likes = 0
        total_comments = 0
        total_engagement = 0
        
        for media in media_list:
            likes = media.get('like_count', 0)
            comments = media.get('comments_count', 0)
            
            total_likes += likes
            total_comments += comments
            total_engagement += likes + comments
        
        media_count = len(media_list)
        average_likes = total_likes / media_count
        average_comments = total_comments / media_count
        
        # Calculate engagement rate (total engagement / total followers * 100)
        # Note: We need followers count for accurate calculation
        engagement_rate = (total_engagement / media_count) if media_count > 0 else 0.0
        
        return {
            'average_likes': round(average_likes, 2),
            'average_comments': round(average_comments, 2),
            'engagement_rate': round(engagement_rate, 2)
        }
    
    def fetch_and_store_creator_data(self, instagram_user_id: str, access_token: str) -> bool:
        """
        Fetch and store comprehensive creator data
        
        Args:
            instagram_user_id: Instagram User ID
            access_token: User's access token
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Get basic user info
            user_info = self.get_user_basic_info(instagram_user_id, access_token)
            if not user_info:
                return False
            
            # Get media data
            media_list = self.get_user_media(instagram_user_id, access_token)
            
            # Calculate engagement metrics
            engagement_metrics = self.calculate_engagement_metrics(media_list)
            
            # Prepare creator data
            creator_data = {
                'instagram_user_id': instagram_user_id,
                'username': user_info.get('username'),
                'profile_picture': user_info.get('profile_picture_url'),
                'followers': user_info.get('followers_count', 0),
                'posts': user_info.get('media_count', 0),
                'average_likes': engagement_metrics['average_likes'],
                'average_comments': engagement_metrics['average_comments'],
                'engagement_rate': engagement_metrics['engagement_rate'],
                'last_synced_at': datetime.now(timezone.utc)
            }
            
            # Update or create creator record
            existing_creator = self.creator_model.get_creator_by_instagram_id(instagram_user_id)
            
            if existing_creator:
                success = self.creator_model.update_creator(instagram_user_id, creator_data)
            else:
                creator_data['access_token'] = access_token
                success = bool(self.creator_model.create_creator(creator_data))
            
            return success
            
        except Exception as e:
            print(f"Error fetching and storing creator data: {e}")
            return False
    
    def get_user_basic_info(self, instagram_user_id: str, access_token: str) -> Optional[Dict[str, Any]]:
        """
        Get basic user information
        
        Args:
            instagram_user_id: Instagram User ID
            access_token: User's access token
            
        Returns:
            User info or None if failed
        """
        url = f"{self.api_url}/{instagram_user_id}"
        params = {
            'access_token': access_token,
            'fields': 'id,username,profile_picture_url,followers_count,media_count'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching user basic info: {e}")
            return None
    
    def complete_oauth_flow(self, authorization_code: str) -> Optional[Dict[str, Any]]:
        """
        Complete OAuth flow and fetch user data
        
        Args:
            authorization_code: Authorization code from OAuth callback
            
        Returns:
            Creator data or None if failed
        """
        try:
            # Exchange code for short-lived token
            token_data = self.oauth_manager.exchange_code_for_token(authorization_code)
            if not token_data:
                return None
            
            # Exchange for long-lived token
            long_lived_token_data = self.oauth_manager.get_long_lived_token(token_data['access_token'])
            if not long_lived_token_data:
                return None
            
            access_token = long_lived_token_data['access_token']
            
            # Get user's Facebook pages
            pages = self.get_user_pages(access_token)
            if not pages:
                return None
            
            # Find first page with Instagram Business Account
            instagram_business_account = None
            for page in pages:
                if page.get('instagram_business_account'):
                    ig_account = self.get_instagram_business_account(page['id'], access_token)
                    if ig_account:
                        instagram_business_account = ig_account
                        break
            
            if not instagram_business_account:
                return None
            
            instagram_user_id = instagram_business_account['id']
            
            # Fetch and store comprehensive creator data
            success = self.fetch_and_store_creator_data(instagram_user_id, access_token)
            
            if success:
                # Update token information
                self.creator_model.update_token(
                    instagram_user_id,
                    access_token,
                    long_lived_token_data['expires_at']
                )
                
                # Return creator data (without token)
                return self.creator_model.get_creator_by_instagram_id(instagram_user_id)
            
            return None
            
        except Exception as e:
            print(f"Error completing OAuth flow: {e}")
            return None
    
    def refresh_creator_data(self, instagram_user_id: str) -> bool:
        """
        Refresh creator data (for background sync)
        
        Args:
            instagram_user_id: Instagram User ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Get creator with token
            creator = self.creator_model.get_creator_with_token(instagram_user_id)
            if not creator:
                return False
            
            access_token = creator.get('access_token')
            if not access_token:
                return False
            
            # Check if token is expired
            token_expires_at = creator.get('token_expires_at')
            if token_expires_at and self.oauth_manager.is_token_expired(token_expires_at):
                print(f"Token expired for user {instagram_user_id}")
                return False
            
            # Fetch and store updated data
            return self.fetch_and_store_creator_data(instagram_user_id, access_token)
            
        except Exception as e:
            print(f"Error refreshing creator data: {e}")
            return False
