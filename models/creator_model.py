from datetime import datetime, timezone
from pymongo import MongoClient
from bson.objectid import ObjectId
from typing import Optional, Dict, Any
from config import Config

class CreatorModel:
    """MongoDB model for Instagram creators"""
    
    def __init__(self):
        self.client = MongoClient(Config.MONGO_URI)
        self.db = self.client[Config.DATABASE_NAME]
        self.collection = self.db.creators
        
        # Create indexes for better performance
        self.collection.create_index("instagram_user_id", unique=True)
        self.collection.create_index("username")
        self.collection.create_index("last_synced_at")
    
    def create_creator(self, creator_data: Dict[str, Any]) -> str:
        """
        Create a new creator record
        
        Args:
            creator_data: Dictionary containing creator information
            
        Returns:
            str: The ID of the created record
        """
        creator_data.update({
            'created_at': datetime.now(timezone.utc),
            'last_synced_at': datetime.now(timezone.utc)
        })
        
        result = self.collection.insert_one(creator_data)
        return str(result.inserted_id)
    
    def get_creator_by_instagram_id(self, instagram_user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get creator by Instagram user ID
        
        Args:
            instagram_user_id: Instagram user ID
            
        Returns:
            Dict: Creator data or None if not found
        """
        creator = self.collection.find_one({'instagram_user_id': instagram_user_id})
        if creator:
            creator['_id'] = str(creator['_id'])
            # Remove sensitive data from response
            creator.pop('access_token', None)
        return creator
    
    def get_creator_by_id(self, creator_id: str) -> Optional[Dict[str, Any]]:
        """
        Get creator by MongoDB ID
        
        Args:
            creator_id: MongoDB record ID
            
        Returns:
            Dict: Creator data or None if not found
        """
        try:
            creator = self.collection.find_one({'_id': ObjectId(creator_id)})
            if creator:
                creator['_id'] = str(creator['_id'])
                # Remove sensitive data from response
                creator.pop('access_token', None)
            return creator
        except:
            return None
    
    def update_creator(self, instagram_user_id: str, update_data: Dict[str, Any]) -> bool:
        """
        Update creator record
        
        Args:
            instagram_user_id: Instagram user ID
            update_data: Data to update
            
        Returns:
            bool: True if successful, False otherwise
        """
        update_data['last_synced_at'] = datetime.now(timezone.utc)
        
        result = self.collection.update_one(
            {'instagram_user_id': instagram_user_id},
            {'$set': update_data}
        )
        
        return result.modified_count > 0
    
    def update_token(self, instagram_user_id: str, access_token: str, expires_at: datetime) -> bool:
        """
        Update access token for a creator
        
        Args:
            instagram_user_id: Instagram user ID
            access_token: New access token
            expires_at: Token expiration time
            
        Returns:
            bool: True if successful, False otherwise
        """
        result = self.collection.update_one(
            {'instagram_user_id': instagram_user_id},
            {'$set': {
                'access_token': access_token,
                'token_expires_at': expires_at,
                'last_synced_at': datetime.now(timezone.utc)
            }}
        )
        
        return result.modified_count > 0
    
    def get_creator_with_token(self, instagram_user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get creator including access token (for internal use)
        
        Args:
            instagram_user_id: Instagram user ID
            
        Returns:
            Dict: Creator data with token or None if not found
        """
        creator = self.collection.find_one({'instagram_user_id': instagram_user_id})
        if creator:
            creator['_id'] = str(creator['_id'])
        return creator
    
    def get_all_creators_for_sync(self) -> list:
        """
        Get all creators that need to be synced
        
        Returns:
            list: List of creators with tokens
        """
        creators = list(self.collection.find({
            'access_token': {'$exists': True}
        }))
        
        for creator in creators:
            creator['_id'] = str(creator['_id'])
            
        return creators
    
    def delete_creator(self, instagram_user_id: str) -> bool:
        """
        Delete creator record
        
        Args:
            instagram_user_id: Instagram user ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        result = self.collection.delete_one({'instagram_user_id': instagram_user_id})
        return result.deleted_count > 0
    
    def close(self):
        """Close MongoDB connection"""
        self.client.close()
