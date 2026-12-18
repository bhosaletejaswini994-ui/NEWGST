"""
Invoice Management - Handle invoice creation with GST calculations.
Beginner-friendly code with clear comments!
"""
from database.db_manager import DBManager


class InvoiceManager:
    """Manage invoices and GST calculations."""
    
    def __init__(self):
        self.db = DBManager()
        # Default GST rates
        self.DEFAULT_CGST_RATE = 6.0
        self.DEFAULT_SGST_RATE = 6.0
        self.DEFAULT_IGST_RATE = 12.0
    
    def create_invoice(self, customer_id, items, date, payment_status='Unpaid', notes=''):
        """
        Create a new invoice.
        
        Args:
            customer_id: Customer ID (None for cash sales)
            items: List of invoice items (already calculated)
            date: Invoice date (YYYY-MM-DD format)
            payment_status: 'Unpaid', 'Paid', or 'Partially Paid'
            notes: Additional notes
        
        Returns:
            Invoice ID on success, None on failure
        """
        # Generate invoice number
        invoice_number = self.db.generate_invoice_number()
        
        # Prepare invoice data
        invoice_data = {
            'invoice_number': invoice_number,
            'customer_id': customer_id,
            'date': date,
            'items': items,
            'payment_status': payment_status,
            'notes': notes
        }
        
        try:
            return self.db.create_invoice(invoice_data)
        except Exception as e:
            print(f"Error creating invoice: {e}")
            return None
    
    def get_invoice(self, invoice_id):
        """Get a specific invoice with its items."""
        return self.db.get_invoice(invoice_id)
    
    def get_all_invoices(self):
        """Get all invoices with customer names."""
        return self.db.get_all_invoices()
    
    def search_invoices(self, search_term):
        """Search invoices by number or customer name."""
        return self.db.search_invoices(search_term)
    
    def delete_invoice(self, invoice_id):
        """Delete an invoice."""
        return self.db.delete_invoice(invoice_id)
