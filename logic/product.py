"""
Product Management - Handle product operations.
Beginner-friendly code!
"""
from database.db_manager import DBManager


class ProductManager:
    """Manage product information with GST rates."""
    
    def __init__(self):
        self.db = DBManager()
    
    def get_all_products(self):
        """Get all products."""
        return self.db.get_all_products()
    
    def get_product(self, product_id):
        """Get a specific product."""
        return self.db.get_product(product_id)
    
    def add_product(self, data):
        """Add a new product with GST rates."""
        return self.db.add_product(data)
    
    def update_product(self, data):
        """Update existing product."""
        if 'id' not in data:
            data['id'] = data.get('existing_id')
        return self.db.update_product(data)
    
    def delete_product(self, product_id):
        """Delete a product."""
        return self.db.delete_product(product_id)
    
    def search_products(self, search_term):
        """Search products by name or description."""
        return self.db.search_products(search_term)
