from datetime import datetime, timezone
from pymongo import MongoClient
from bson.objectid import ObjectId
from typing import Optional, Dict, Any
from config import Config

class BrandModel:
    """MongoDB model for brands"""
    
    def __init__(self):
        self.client = MongoClient(Config.MONGO_URI)
        self.db = self.client[Config.DATABASE_NAME]
        self.collection = self.db.brands
        
        # Create indexes for better performance
        self.collection.create_index("email", unique=True)
        self.collection.create_index("company_name")
        self.collection.create_index("created_at")
    
    def create_brand(self, brand_data: Dict[str, Any]) -> str:
        """
        Create a new brand record
        
        Args:
            brand_data: Dictionary containing brand information
            
        Returns:
            str: The ID of the created record
        """
        brand_data.update({
            'created_at': datetime.now(timezone.utc)
        })
        
        result = self.collection.insert_one(brand_data)
        return str(result.inserted_id)
    
    def get_brand_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get brand by email
        
        Args:
            email: Email address
            
        Returns:
            Dict: Brand data or None if not found
        """
        brand = self.collection.find_one({'email': email})
        if brand:
            brand['_id'] = str(brand['_id'])
            return brand
        return None
    
    def get_all_brands(self) -> list:
        """
        Get all brands
        
        Returns:
            list: List of all brands
        """
        brands = self.collection.find().sort('created_at', -1)
        return [
            {**brand, '_id': str(brand['_id'])}
            for brand in brands
        ]
    
    def update_brand(self, email: str, update_data: Dict[str, Any]) -> bool:
        """
        Update brand information
        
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
    
    def delete_brand(self, email: str) -> bool:
        """
        Delete brand
        
        Args:
            email: Email address
            
        Returns:
            bool: True if deleted successfully, False otherwise
        """
        result = self.collection.delete_one({'email': email})
        return result.deleted_count > 0
