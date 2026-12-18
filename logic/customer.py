"""
Customer Management - Handle customer operations.
Beginner-friendly code!
"""
from database.db_manager import DBManager


class CustomerManager:
    """Manage customer information."""
    
    def __init__(self):
        self.db = DBManager()
    
    def get_all_customers(self):
        """Get all customers."""
        return self.db.get_all_customers()
    
    def get_customer(self, customer_id):
        """Get a specific customer."""
        return self.db.get_customer(customer_id)
    
    def add_customer(self, data):
        """Add a new customer."""
        return self.db.add_customer(data)
    
    def update_customer(self, data):
        """Update existing customer."""
        if 'id' not in data:
            data['id'] = data.get('existing_id')
        return self.db.update_customer(data)
    
    def delete_customer(self, customer_id):
        """Delete a customer."""
        return self.db.delete_customer(customer_id)
    
    def search_customers(self, search_term):
        """Search customers by name or GSTIN."""
        return self.db.search_customers(search_term)
