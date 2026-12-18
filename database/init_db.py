"""
Database initialization script.
Creates the SQLite database with all required tables.
DOES NOT delete existing data - preserves all saved records!
"""

import sqlite3
import os

try:
    from database.db_manager import get_default_db_path
except ImportError:  # allows: python3 database/init_db.py
    from db_manager import get_default_db_path


def initialize_database(database_path=None, verbose=True):
    """
    Initialize the SQLite database with all required tables.
    Only creates tables if they don't exist - never deletes existing data!
    
    Tables created:
    1. company - Stores company information
    2. customers - Stores customer details
    3. products - Stores product details with GST rates
    4. invoices - Stores invoice master records
    5. invoice_items - Stores items in each invoice
    """
    
    # Get database path (project folder in development,
    # Application Support when running as a packaged .app)
    DATABASE_PATH = database_path or get_default_db_path()
    
    if verbose:
        print(f"Database path: {DATABASE_PATH}")
    
    # Create connection and ensure directory exists
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # CREATE TABLES (IF NOT EXISTS - preserves existing data!)
    
    # 1. Company table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS company (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL DEFAULT 'My Company',
            gstin TEXT,
            address TEXT,
            email TEXT,
            phone TEXT,
            logo BLOB,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. Customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gstin TEXT,
            address TEXT,
            email TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 3. Products table - with product_code, hsn_sac, stock fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            product_code TEXT,
            hsn_sac TEXT,
            description TEXT,
            rate REAL NOT NULL DEFAULT 0.0,
            tax_type TEXT DEFAULT 'CGST',
            cgst_rate REAL DEFAULT 6.0,
            sgst_rate REAL DEFAULT 6.0,
            igst_rate REAL DEFAULT 12.0,
            stock REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 4. Invoices table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            customer_id INTEGER,
            date DATE NOT NULL,
            subtotal REAL NOT NULL DEFAULT 0.0,
            cgst_total REAL DEFAULT 0.0,
            sgst_total REAL DEFAULT 0.0,
            igst_total REAL DEFAULT 0.0,
            total_amount REAL NOT NULL DEFAULT 0.0,
            payment_status TEXT DEFAULT 'Unpaid',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    
    # 5. Invoice Items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            name TEXT,
            product_code TEXT,
            hsn_sac TEXT,
            description TEXT,
            quantity REAL NOT NULL DEFAULT 1.0,
            rate REAL NOT NULL DEFAULT 0.0,
            discount REAL DEFAULT 0.0,
            tax_type TEXT DEFAULT 'CGST',
            cgst_rate REAL DEFAULT 6.0,
            sgst_rate REAL DEFAULT 6.0,
            igst_rate REAL DEFAULT 12.0,
            subtotal REAL NOT NULL DEFAULT 0.0,
            tax_amount REAL DEFAULT 0.0,
            total REAL NOT NULL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (invoice_id) REFERENCES invoices(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    
    # Insert default company data only if table is empty (never overwrite!)
    cursor.execute("SELECT COUNT(*) FROM company")
    count = cursor.fetchone()[0]
    if count == 0:
        cursor.execute("INSERT INTO company (name) VALUES (?)", ('My Company',))
    
    # Migration: Add missing columns to existing products table if needed
    try:
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='products'")
        table_info = cursor.fetchone()
        if table_info:
            sql = table_info[0]
            if 'product_code' not in sql:
                cursor.execute("ALTER TABLE products ADD COLUMN product_code TEXT")
            if 'hsn_sac' not in sql:
                cursor.execute("ALTER TABLE products ADD COLUMN hsn_sac TEXT")
            if 'stock' not in sql:
                cursor.execute("ALTER TABLE products ADD COLUMN stock REAL DEFAULT 0.0")
    except Exception as e:
        print(f"Migration note: {e}")

    # Migration: keep manual item details (name/code/HSN) on existing databases
    try:
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='invoice_items'")
        table_info = cursor.fetchone()
        if table_info:
            sql = table_info[0]
            if 'name' not in sql:
                cursor.execute("ALTER TABLE invoice_items ADD COLUMN name TEXT")
            if 'product_code' not in sql:
                cursor.execute("ALTER TABLE invoice_items ADD COLUMN product_code TEXT")
            if 'hsn_sac' not in sql:
                cursor.execute("ALTER TABLE invoice_items ADD COLUMN hsn_sac TEXT")
            if 'description' not in sql:
                cursor.execute("ALTER TABLE invoice_items ADD COLUMN description TEXT")
    except Exception as e:
        print(f"Migration note: {e}")
    
    conn.commit()
    conn.close()
    
    if verbose:
        print(f"✓ Database initialized successfully at: {DATABASE_PATH}")
        print("✓ Tables ready: company, customers, products, invoices, invoice_items")
        print()


if __name__ == "__main__":
    initialize_database()
    print("Database initialization complete!")
