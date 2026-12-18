"""
Database Manager - Handles all SQLite database operations.
All database queries are organized by table for easy understanding!
Includes full CRUD (Create, Read, Update, Delete) operations.
"""

import sqlite3
import os
import sys

APP_SUPPORT_FOLDER = "GST Billing"
DATABASE_FILENAME = "gst_database.db"


def get_default_db_path():
    """Return the writable location of the SQLite database.

    - Source checkout: database/gst_database.db next to this file.
    - Packaged .app:  ~/Library/Application Support/GST Billing/gst_database.db
      (the .app bundle itself is read-only).
    - GST_BILLING_DB_PATH can override the location.
    """
    override = os.environ.get("GST_BILLING_DB_PATH")
    if override:
        return os.path.expanduser(override)

    if getattr(sys, "frozen", False):
        if sys.platform.startswith("win"):
            appdata = os.environ.get("APPDATA") or os.path.join(
                os.path.expanduser("~"), "AppData", "Roaming"
            )
            support_dir = os.path.join(appdata, APP_SUPPORT_FOLDER)
        elif sys.platform == "darwin":
            support_dir = os.path.join(
                os.path.expanduser("~"), "Library", "Application Support",
                APP_SUPPORT_FOLDER
            )
        else:
            support_dir = os.path.join(
                os.path.expanduser("~"), ".local", "share", APP_SUPPORT_FOLDER
            )
        os.makedirs(support_dir, exist_ok=True)
        return os.path.join(support_dir, DATABASE_FILENAME)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(base_dir)
    return os.path.join(parent_dir, "database", DATABASE_FILENAME)


class DBManager:
    """
    Database manager class that handles all SQLite operations.
    Use the method names to understand what they do!
    All methods include proper error handling.
    """
    
    def __init__(self):
        self.db_path = None
    
    def get_db_path(self):
        """Get database path."""
        if self.db_path is None:
            self.db_path = get_default_db_path()
        return self.db_path
    
    def get_connection(self):
        """Get a database connection with row_factory for dict-like access."""
        conn = sqlite3.connect(self.get_db_path())
        conn.row_factory = sqlite3.Row
        return conn
    
    # ==================== COMPANY OPERATIONS ====================
    
    def get_company(self):
        """Get company details."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM company LIMIT 1")
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"Error getting company: {e}")
            return None
    
    def update_company(self, data):
        """Update company details."""
        try:
            if 'id' not in data:
                data['id'] = 1
            conn = self.get_connection()
            cursor = conn.cursor()
            fields = [k for k in data.keys() if k != 'id']
            placeholders = [f"{k}?" for k in fields]
            query = f"UPDATE company SET {', '.join([f'{f}=?' for f in fields])} WHERE id = ?"
            cursor.execute(query, [data[f] for f in fields] + [data.get('id')])
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating company: {e}")
            return False
    
    def set_logo(self, image_bytes):
        """Set/Update company logo."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE company SET logo = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1", (image_bytes,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error setting logo: {e}")
            return False
    
    # ==================== CUSTOMER OPERATIONS ====================
    
    def get_all_customers(self):
        """Get all customers."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers ORDER BY name")
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error getting customers: {e}")
            return []
    
    def get_customer(self, customer_id):
        """Get a specific customer by ID."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"Error getting customer: {e}")
            return None
    
    def add_customer(self, data):
        """Add a new customer."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            fields = [k for k in data.keys() if k not in ['id', 'created_at']]
            placeholders = ', '.join(['?'] * len(fields))
            query = f"INSERT INTO customers ({', '.join(fields)}) VALUES ({placeholders})"
            cursor.execute(query, list(data.values()))
            conn.commit()
            customer_id = cursor.lastrowid
            conn.close()
            return {'id': customer_id, 'success': True}
        except Exception as e:
            print(f"Error adding customer: {e}")
            return {'success': False, 'error': str(e)}
    
    def update_customer(self, data):
        """Update existing customer details."""
        try:
            if 'id' not in data:
                return {'success': False, 'error': 'No customer ID provided'}
            conn = self.get_connection()
            cursor = conn.cursor()
            fields = [k for k in data.keys() if k not in ['id', 'created_at']]
            placeholders = ', '.join([f"{k}=?" for k in fields])
            query = f"UPDATE customers SET {placeholders} WHERE id = ?"
            cursor.execute(query, [data[f] for f in fields] + [data.get('id')])
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            print(f"Error updating customer: {e}")
            return {'success': False, 'error': str(e)}
    
    def delete_customer(self, customer_id):
        """Delete a customer."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            # Check if customer has invoices first
            cursor.execute("SELECT COUNT(*) FROM invoices WHERE customer_id = ?", (customer_id,))
            count = cursor.fetchone()[0]
            if count > 0:
                conn.close()
                return {'success': False, 'error': f'Cannot delete customer with {count} associated invoice(s)'}
            cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            print(f"Error deleting customer: {e}")
            return {'success': False, 'error': str(e)}
    
    def search_customers(self, search_term):
        """Search customers by name or GSTIN."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            query = "SELECT * FROM customers WHERE name LIKE ? OR gstin LIKE ? OR phone LIKE ? ORDER BY name"
            cursor.execute(query, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error searching customers: {e}")
            return []
    
    # ==================== PRODUCT OPERATIONS ====================
    
    def get_all_products(self):
        """Get all products."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products ORDER BY name")
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error getting products: {e}")
            return []
    
    def get_product(self, product_id):
        """Get a specific product by ID."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cursor.fetchone()
            conn.close()
            return dict(row) if row else None
        except Exception as e:
            print(f"Error getting product: {e}")
            return None
    
    def add_product(self, data):
        """Add a new product."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            fields = [k for k in data.keys() if k not in ['id', 'created_at']]
            placeholders = ', '.join(['?'] * len(fields))
            query = f"INSERT INTO products ({', '.join(fields)}) VALUES ({placeholders})"
            cursor.execute(query, list(data.values()))
            conn.commit()
            product_id = cursor.lastrowid
            conn.close()
            return {'id': product_id, 'success': True}
        except Exception as e:
            print(f"Error adding product: {e}")
            return {'success': False, 'error': str(e)}
    
    def update_product(self, data):
        """Update existing product details."""
        try:
            if 'id' not in data:
                return {'success': False, 'error': 'No product ID provided'}
            conn = self.get_connection()
            cursor = conn.cursor()
            fields = [k for k in data.keys() if k not in ['id', 'created_at']]
            placeholders = ', '.join([f"{k}=?" for k in fields])
            query = f"UPDATE products SET {placeholders} WHERE id = ?"
            cursor.execute(query, [data[f] for f in fields] + [data.get('id')])
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            print(f"Error updating product: {e}")
            return {'success': False, 'error': str(e)}
    
    def delete_product(self, product_id):
        """Delete a product."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            # Check if product has invoice items
            cursor.execute("SELECT COUNT(*) FROM invoice_items WHERE product_id = ?", (product_id,))
            count = cursor.fetchone()[0]
            if count > 0:
                conn.close()
                return {'success': False, 'error': f'Cannot delete product with {count} associated invoice item(s)'}
            cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            print(f"Error deleting product: {e}")
            return {'success': False, 'error': str(e)}
    
    def search_products(self, search_term):
        """Search products by name, product_code, or HSN/SAC."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            query = "SELECT * FROM products WHERE name LIKE ? OR product_code LIKE ? OR hsn_sac LIKE ? ORDER BY name"
            cursor.execute(query, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error searching products: {e}")
            return []
    
    # ==================== INVOICE OPERATIONS ====================
    
    def generate_invoice_number(self):
        """Generate next invoice number (INV-YYYY-001, INV-YYYY-002, etc.)"""
        import datetime
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            year = datetime.datetime.now().year

            # Use the highest number already used this year.  Counting rows
            # would reuse numbers after an invoice is deleted.
            cursor.execute(
                "SELECT invoice_number FROM invoices WHERE invoice_number LIKE ?",
                (f"INV-{year}-%",)
            )
            highest = 0
            for (number,) in cursor.fetchall():
                try:
                    highest = max(highest, int(str(number).split('-')[-1]))
                except (ValueError, TypeError):
                    continue
            conn.close()

            return f"INV-{year}-{highest + 1:03d}"
        except Exception as e:
            print(f"Error generating invoice number: {e}")
            import datetime
            return f"INV-{datetime.datetime.now().year}-001"
    
    def create_invoice(self, data):
        """
        Create a new invoice with items.
        
        Args:
            data: Dictionary with keys:
                - invoice_number: Auto-generated invoice number
                - customer_id: Customer ID (None for cash sales)
                - date: Invoice date (YYYY-MM-DD)
                - items: List of item dictionaries
                - payment_status: 'Unpaid', 'Paid', or 'Partially Paid'
                - notes: Additional notes
        
        Returns:
            Invoice ID on success, None on failure
        """
        import datetime
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Generate and save invoice header
        invoice_data = {
            'invoice_number': data.get('invoice_number'),
            'customer_id': data.get('customer_id'),
            'date': data.get('date', datetime.datetime.now().strftime('%Y-%m-%d')),
            'subtotal': 0.0,
            'cgst_total': 0.0,
            'sgst_total': 0.0,
            'igst_total': 0.0,
            'total_amount': 0.0,
            'payment_status': data.get('payment_status', 'Unpaid'),
            'notes': data.get('notes', '')
        }
        
        try:
            # Insert invoice header
            cursor.execute('''
                INSERT INTO invoices (invoice_number, customer_id, date, subtotal, cgst_total, 
                                      sgst_total, igst_total, total_amount, payment_status, notes)
                VALUES (?, ?, ?, 0, 0, 0, 0, 0, ?, ?)
            ''', (invoice_data['invoice_number'], invoice_data['customer_id'], 
                  invoice_data['date'], invoice_data['payment_status'], invoice_data['notes']))
            
            invoice_id = cursor.lastrowid
            
            # Insert invoice items and calculate totals
            subtotal = 0.0
            cgst_total = 0.0
            sgst_total = 0.0
            igst_total = 0.0
            
            for item in data.get('items', []):
                # Amount before tax
                discount = item.get('discount', 0) or 0
                item_subtotal = (item.get('rate', 0) * item.get('quantity', 0)) - discount
                if item_subtotal < 0:
                    item_subtotal = 0

                tax_type = item.get('tax_type', 'CGST')
                cgst_rate_pct = item.get('cgst_rate', 6.0) or 0
                sgst_rate_pct = item.get('sgst_rate', 6.0) or 0
                igst_rate_pct = item.get('igst_rate', 12.0) or 0

                # Work out the GST breakup from the item's own tax type
                if tax_type == 'IGST':
                    item_cgst = 0.0
                    item_sgst = 0.0
                    item_igst = item_subtotal * igst_rate_pct / 100
                elif tax_type == 'SGST':
                    item_cgst = 0.0
                    item_sgst = item_subtotal * sgst_rate_pct / 100
                    item_igst = 0.0
                else:
                    # Intra-state sale: CGST + SGST
                    item_cgst = item_subtotal * cgst_rate_pct / 100
                    item_sgst = item_subtotal * sgst_rate_pct / 100
                    item_igst = 0.0

                tax_amount = item_cgst + item_sgst + item_igst
                item_total = item_subtotal + tax_amount

                # Insert invoice item (keeps the manually typed item details)
                cursor.execute('''
                    INSERT INTO invoice_items (invoice_id, product_id, name, product_code,
                                               hsn_sac, description, quantity, rate, discount,
                                               tax_type, cgst_rate, sgst_rate, igst_rate,
                                               subtotal, tax_amount, total)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (invoice_id, item.get('product_id') or 0,
                      item.get('name', '') or '', item.get('product_code', '') or '',
                      item.get('hsn_sac', '') or '', item.get('description', '') or '',
                      item.get('quantity', 0), item.get('rate', 0), discount,
                      tax_type, cgst_rate_pct, sgst_rate_pct, igst_rate_pct,
                      item_subtotal, tax_amount, item_total))

                # Update invoice totals
                subtotal += item_subtotal
                cgst_total += item_cgst
                sgst_total += item_sgst
                igst_total += item_igst
            
            total_amount = subtotal + cgst_total + sgst_total + igst_total
            
            # Update invoice with calculated totals
            cursor.execute('''
                UPDATE invoices SET subtotal = ?, cgst_total = ?, sgst_total = ?, igst_total = ?,
                                   total_amount = ? WHERE id = ?
            ''', (subtotal, cgst_total, sgst_total, igst_total, total_amount, invoice_id))
            
            conn.commit()
            return invoice_id
            
        except Exception as e:
            print(f"Error creating invoice: {e}")
            conn.rollback()
            return None
    
    def get_invoice(self, invoice_id):
        """Get a specific invoice with its items."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get header
            cursor.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
            row = cursor.fetchone()
            
            if not row:
                conn.close()
                return None
            
            invoice_data = dict(row)
            
            # Get items
            cursor.execute("SELECT * FROM invoice_items WHERE invoice_id = ? ORDER BY id", (invoice_id,))
            items = [dict(r) for r in cursor.fetchall()]
            
            # Get customer details if exists
            if invoice_data.get('customer_id'):
                cursor.execute("SELECT name, gstin, address, phone, email FROM customers WHERE id = ?", 
                              (invoice_data['customer_id'],))
                cust_row = cursor.fetchone()
                if cust_row:
                    invoice_data['customer_name'] = cust_row['name']
                    invoice_data['customer_gstin'] = cust_row['gstin']
                    invoice_data['customer_address'] = cust_row['address']
                    invoice_data['customer_phone'] = cust_row['phone']
                    invoice_data['customer_email'] = cust_row['email']
            
            conn.close()
            
            invoice_data['items'] = items
            return invoice_data
        except Exception as e:
            print(f"Error getting invoice: {e}")
            return None
    
    def get_all_invoices(self):
        """Get all invoices with customer names."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get all invoices
            cursor.execute("""
                SELECT i.*, c.name as customer_name, c.gstin as customer_gstin
                FROM invoices i
                LEFT JOIN customers c ON i.customer_id = c.id
                ORDER BY i.id DESC
            """)
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error getting invoices: {e}")
            return []
    
    def search_invoices(self, search_term):
        """Search invoices by number or customer name."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = """
                SELECT i.*, c.name as customer_name, c.gstin as customer_gstin
                FROM invoices i
                LEFT JOIN customers c ON i.customer_id = c.id
                WHERE i.invoice_number LIKE ? OR c.name LIKE ? OR c.gstin LIKE ?
                ORDER BY i.id DESC
            """
            
            cursor.execute(query, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error searching invoices: {e}")
            return []
    
    def delete_invoice(self, invoice_id):
        """Delete an invoice and its items."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            # Delete items first (foreign key)
            cursor.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
            cursor.execute("DELETE FROM invoices WHERE id = ?", (invoice_id,))
            conn.commit()
            conn.close()
            return {'success': True}
        except Exception as e:
            print(f"Error deleting invoice: {e}")
            return {'success': False, 'error': str(e)}
