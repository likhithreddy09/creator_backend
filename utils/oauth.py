import secrets
import hashlib
import urllib.parse
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from config import Config

class OAuthManager:
    """Manages OAuth flow for Instagram/Meta authentication"""
    
    def __init__(self):
        self.app_id = Config.INSTAGRAM_APP_ID
        self.app_secret = Config.INSTAGRAM_APP_SECRET
        self.redirect_uri = Config.INSTAGRAM_REDIRECT_URI
        self.scopes = Config.INSTAGRAM_SCOPES
        self.auth_url = Config.INSTAGRAM_AUTH_URL
        self.token_url = Config.INSTAGRAM_TOKEN_URL
        
        # Store state parameters temporarily (in production, use Redis)
        self._states = {}
    
    def generate_state(self, session_id: str = None) -> str:
        """
        Generate a secure state parameter for OAuth flow
        
        Args:
            session_id: Optional session identifier
            
        Returns:
            str: Generated state parameter
        """
        state = secrets.token_urlsafe(32)
        
        # Store state with timestamp (in production, use Redis with TTL)
        self._states[state] = {
            'session_id': session_id,
            'created_at': datetime.now(timezone.utc)
        }
        
        return state
    
    def validate_state(self, state: str, max_age_minutes: int = 10) -> bool:
        """
        Validate OAuth state parameter
        
        Args:
            state: State parameter from callback
            max_age_minutes: Maximum age of state in minutes
            
        Returns:
            bool: True if valid, False otherwise
        """
        if state not in self._states:
            return False
        
        state_data = self._states[state]
        created_at = state_data['created_at']
        
        # Check if state is too old
        if datetime.now(timezone.utc) - created_at > timedelta(minutes=max_age_minutes):
            del self._states[state]
            return False
        
        # Clean up used state
        del self._states[state]
        return True
    
    def get_authorization_url(self, state: str) -> str:
        """
        Build Instagram OAuth authorization URL
        
        Args:
            state: OAuth state parameter
            
        Returns:
            str: Authorization URL
        """
        params = {
            'client_id': self.app_id,
            'redirect_uri': self.redirect_uri,
            'scope': ' '.join(self.scopes),
            'response_type': 'code',
            'state': state
        }
        
        return f"{self.auth_url}?{urllib.parse.urlencode(params)}"
    
    def exchange_code_for_token(self, authorization_code: str) -> Optional[Dict[str, Any]]:
        """
        Exchange authorization code for access token
        
        Args:
            authorization_code: Authorization code from OAuth callback
            
        Returns:
            Dict: Token data or None if failed
        """
        import requests
        
        data = {
            'client_id': self.app_id,
            'client_secret': self.app_secret,
            'code': authorization_code,
            'redirect_uri': self.redirect_uri
        }
        
        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Calculate token expiration
            expires_in = token_data.get('expires_in', 3600)  # Default 1 hour
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
            
            return {
                'access_token': token_data['access_token'],
                'token_type': token_data.get('token_type', 'bearer'),
                'expires_in': expires_in,
                'expires_at': expires_at
            }
            
        except requests.exceptions.RequestException as e:
            print(f"Error exchanging code for token: {e}")
            return None
        except KeyError as e:
            print(f"Missing expected field in token response: {e}")
            return None
    
    def get_long_lived_token(self, short_lived_token: str) -> Optional[Dict[str, Any]]:
        """
        Exchange short-lived token for long-lived token (60 days)
        
        Args:
            short_lived_token: Short-lived access token
            
        Returns:
            Dict: Long-lived token data or None if failed
        """
        import requests
        
        url = f"{Config.INSTAGRAM_API_URL}/oauth/access_token"
        
        data = {
            'grant_type': 'fb_exchange_token',
            'client_id': self.app_id,
            'client_secret': self.app_secret,
            'fb_exchange_token': short_lived_token
        }
        
        try:
            response = requests.post(url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Calculate token expiration (60 days)
            expires_in = token_data.get('expires_in', 5184000)  # 60 days in seconds
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
            
            return {
                'access_token': token_data['access_token'],
                'token_type': token_data.get('token_type', 'bearer'),
                'expires_in': expires_in,
                'expires_at': expires_at
            }
            
        except requests.exceptions.RequestException as e:
            print(f"Error getting long-lived token: {e}")
            return None
        except KeyError as e:
            print(f"Missing expected field in token response: {e}")
            return None
    
    def is_token_expired(self, expires_at: datetime, buffer_seconds: int = None) -> bool:
        """
        Check if token is expired or about to expire
        
        Args:
            expires_at: Token expiration time
            buffer_seconds: Buffer time before expiration (default from config)
            
        Returns:
            bool: True if expired or about to expire
        """
        if buffer_seconds is None:
            buffer_seconds = Config.TOKEN_EXPIRY_BUFFER
        
        return datetime.now(timezone.utc) >= (expires_at - timedelta(seconds=buffer_seconds))
    
    def cleanup_expired_states(self, max_age_minutes: int = 10):
        """
        Clean up expired state parameters
        
        Args:
            max_age_minutes: Maximum age of states to keep
        """
        current_time = datetime.now(timezone.utc)
        expired_states = []
        
        for state, data in self._states.items():
            if current_time - data['created_at'] > timedelta(minutes=max_age_minutes):
                expired_states.append(state)
        
        for state in expired_states:
            del self._states[state]
