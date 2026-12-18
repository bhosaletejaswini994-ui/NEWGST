"""
Company Management - Handle company details operations.
Easy to understand and beginner-friendly!
"""
from database.db_manager import DBManager


class CompanyManager:
    """Manage company information."""
    
    def __init__(self):
        self.db = DBManager()
    
    def get_company_data(self):
        """Get all company details."""
        return self.db.get_company()
    
    def update_company(self, data):
        """Update company details."""
        if 'id' not in data:
            data['id'] = 1
        return self.db.update_company(data)
    
    def set_logo(self, image_bytes):
        """Set/Update company logo."""
        return self.db.set_logo(image_bytes)
