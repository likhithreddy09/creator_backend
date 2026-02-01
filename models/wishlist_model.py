from datetime import datetime, timezone
from pymongo import MongoClient
from bson.objectid import ObjectId
from typing import Optional, Dict, Any
from config import Config

class WishlistModel:
    """MongoDB model for creator wishlist"""
    
    def __init__(self):
        self.client = MongoClient(Config.MONGO_URI)
        self.db = self.client[Config.DATABASE_NAME]
        self.collection = self.db.wishlist
        
        # Create indexes for better performance
        self.collection.create_index("email", unique=True)
        self.collection.create_index("instagram_username")
        self.collection.create_index("created_at")
    
    def create_wishlist_entry(self, wishlist_data: Dict[str, Any]) -> str:
        """
        Create a new wishlist entry
        
        Args:
            wishlist_data: Dictionary containing wishlist information
            
        Returns:
            str: The ID of the created record
        """
        wishlist_data.update({
            'created_at': datetime.now(timezone.utc)
        })
        
        result = self.collection.insert_one(wishlist_data)
        return str(result.inserted_id)
    
    def get_wishlist_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get wishlist entry by email
        
        Args:
            email: Email address
            
        Returns:
            Dict: Wishlist data or None if not found
        """
        wishlist = self.collection.find_one({'email': email})
        if wishlist:
            wishlist['_id'] = str(wishlist['_id'])
            return wishlist
        return None
    
    def get_all_wishlist_entries(self) -> list:
        """
        Get all wishlist entries
        
        Returns:
            list: List of all wishlist entries
        """
        entries = self.collection.find().sort('created_at', -1)
        return [
            {**entry, '_id': str(entry['_id'])}
            for entry in entries
        ]
    
    def update_wishlist_entry(self, email: str, update_data: Dict[str, Any]) -> bool:
        """
        Update wishlist entry
        
        Args:
            email: Email address
            update_data: Data to update
            
        Returns:
            bool: True if updated successfully, False otherwise
        """
        update_data['updated_at'] = datetime.now(timezone.utc)
        result = self.collection.update_one(
            {'email': email},
            {'$set': update_data}
        )
        return result.modified_count > 0
    
    def delete_wishlist_entry(self, email: str) -> bool:
        """
        Delete wishlist entry
        
        Args:
            email: Email address
            
        Returns:
            bool: True if deleted successfully, False otherwise
        """
        result = self.collection.delete_one({'email': email})
        return result.deleted_count > 0
