"""
GST Billing Software - Main Application
Using Python CustomTkinter for modern desktop GUI.
Beginner-friendly, well-organized code!
FULLY FUNCTIONAL - All panels working with full CRUD operations!
CONSISTENT LAYOUT - Uniform input widths, spacing, and alignment throughout!
"""

import sys
import os

# When running from source, make sure imports resolve from the app folder.
# Inside a packaged .app the working directory is not the app folder.
if not getattr(sys, 'frozen', False):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from tkinter import filedialog, messagebox
import datetime
from io import BytesIO
from PIL import Image, ImageTk

from config.settings import APP_NAME, VERSION
from database.db_manager import DBManager, get_default_db_path
from database.init_db import initialize_database
from logic.company import CompanyManager
from logic.customer import CustomerManager
from logic.product import ProductManager
from logic.invoice import InvoiceManager
from pdf_generator import PDFInvoiceGenerator


class GSTBillingApp(ctk.CTk):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        
        self.title(f"{APP_NAME} v{VERSION}")
        self.geometry("1400x850")
        self.minsize(1200, 750)
        
        ctk.set_appearance_mode("light")
        self.color_primary = "#2E86AB"
        self.color_secondary = "#A23B72"
        self.color_success = "#52b788"
        self.color_danger = "#e74c3c"
        self.color_warning = "#ffa800"
        
        # Make sure the SQLite schema exists in the writable data folder.
        initialize_database(get_default_db_path(), verbose=False)

        self.company_manager = CompanyManager()
        self.customer_manager = CustomerManager()
        self.product_manager = ProductManager()
        self.invoice_manager = InvoiceManager()
        
        # Track current invoice items during creation
        self.current_invoice_items = []
        self.current_invoice_customer_id = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # ================ SIDEBAR ================
        self.sidebar = ctk.CTkFrame(self, fg_color="#f5f5f5", width=260)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.sidebar.grid_rowconfigure(7, weight=1)
        
        ctk.CTkLabel(self.sidebar, text="📊 GST Billing", 
                     font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, pady=20, sticky="ew")
        
        self.nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Company Details", self.show_company_details),
            ("Customers", self.show_customers_management),
            ("Products", self.show_products_management),
            ("Create Invoice", self.show_invoice_creation),
            ("View Invoices", self.show_invoices_list)
        ]
        
        for i, (text, cmd) in enumerate(self.nav_buttons, start=1):
            btn = ctk.CTkButton(self.sidebar, text=text, 
                               command=cmd, height=45, width=200,
                               fg_color=self.color_primary, text_color="white",
                               font=ctk.CTkFont(size=15, weight="bold"))
            btn.grid(row=i, column=0, padx=25, pady=8, sticky="ew")
        
        ctk.CTkButton(self.sidebar, text="Exit App", 
                     command=self.quit, height=45, width=200,
                     fg_color=self.color_danger, text_color="white",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(row=8, column=0, pady=(20, 10), sticky="ew")
        
        # ================ MAIN CONTENT ================
        self.main_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        self.show_dashboard()
    
    def _clear_main(self):
        """Clear all widgets from main frame and reset grid weights.

        Grid row/column weights stay on the frame even after the widgets are
        destroyed.  Without this reset, an old screen (for example the
        dashboard) can leave an empty expanding row behind and squeeze the
        next screen, hiding buttons below the visible area.
        """
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        for row in range(30):
            self.main_frame.grid_rowconfigure(row, weight=0, minsize=0)
        for col in range(12):
            self.main_frame.grid_columnconfigure(col, weight=0, minsize=0)
    
    def _refresh_current_screen(self):
        """Refresh the currently displayed screen."""
        pass

 
# ============================================================
# DASHBOARD SCREEN
# ============================================================
 
    def show_dashboard(self):
        """Show dashboard with overview statistics."""
        self._clear_main()
        
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(2, weight=1)
        
        title = ctk.CTkLabel(self.main_frame, 
                            text="👋 Welcome to GST Billing Software!",
                            font=ctk.CTkFont(size=26, weight="bold"))
        title.grid(row=0, column=0, padx=30, pady=(30, 20), sticky="w")
        
        stats = self._get_dashboard_stats()
        
        cards_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        cards_frame.grid(row=1, column=0, sticky="ew", padx=30, pady=10)
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        cards_frame.grid_columnconfigure(2, weight=1)
        cards_frame.grid_columnconfigure(3, weight=1)
        
        self.create_stat_card(cards_frame, "Total Invoices", 
                             str(stats['invoice_count']), self.color_primary, row=0, col=0)
        self.create_stat_card(cards_frame, "Total Revenue", 
                             f"₹{stats['total_amount']:,.0f}", self.color_secondary, row=0, col=1)
        self.create_stat_card(cards_frame, "Total Products", 
                             str(stats['product_count']), self.color_success, row=0, col=2)
        self.create_stat_card(cards_frame, "Total Customers", 
                             str(stats['customer_count']), self.color_warning, row=0, col=3)
        
        recent_frame = ctk.CTkFrame(self.main_frame, fg_color="#f9f9f9")
        recent_frame.grid(row=2, column=0, sticky="nsew", padx=30, pady=(20, 30))
        recent_frame.grid_columnconfigure(0, weight=1)
        recent_frame.grid_columnconfigure(1, weight=1)
        
        recent_label = ctk.CTkLabel(recent_frame, text="Recent Invoices", 
                                    font=ctk.CTkFont(size=18, weight="bold"))
        recent_label.grid(row=0, column=0, columnspan=2, pady=(20, 15), sticky="w", padx=20)
        
        recent_invoices = stats.get('recent_invoices', [])
        if recent_invoices:
            for i, inv in enumerate(recent_invoices[:6]):
                total = f"₹{inv['total_amount']:,.2f}"
                status_text = inv.get('payment_status', 'Unpaid')
                status_color = self.color_success if status_text == 'Paid' else self.color_warning
                
                inv_card = ctk.CTkFrame(recent_frame, fg_color="white")
                inv_card.grid(row=i//2 + 1, column=i%2, padx=10, pady=10, sticky="ew")
                
                inv_text = f"{inv['invoice_number']}\nCustomer: {inv.get('customer_name', 'Cash')}\nTotal: {total}\nStatus: {status_text}"
                ctk.CTkLabel(inv_card, text=inv_text, 
                            font=ctk.CTkFont(size=13), justify="left").grid(pady=15)
        else:
            ctk.CTkLabel(recent_frame, text="No invoices created yet!", 
                        font=ctk.CTkFont(size=14)).grid(row=1, column=0, columnspan=2, pady=50)
    
    def _get_dashboard_stats(self):
        try:
            invoices = self.invoice_manager.get_all_invoices()
            products = self.product_manager.get_all_products()
            customers = self.customer_manager.get_all_customers()
            return {
                'invoice_count': len(invoices),
                'total_amount': sum(inv['total_amount'] for inv in invoices if inv.get('payment_status') == 'Paid'),
                'product_count': len(products),
                'customer_count': len(customers),
                'recent_invoices': invoices[:6]
            }
        except:
            return {'invoice_count': 0, 'total_amount': 0, 'product_count': 0, 'customer_count': 0, 'recent_invoices': []}
    
    def create_stat_card(self, parent, title, value, color, row, col):
        card = ctk.CTkFrame(parent, fg_color="#f9f9f9", border_width=1, border_color="#e0e0e0")
        card.grid(row=row, column=col, padx=8, pady=10, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, pady=(20, 5))
        ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=32, weight="bold")).grid(row=1, column=0, pady=(0, 20))
        bar = ctk.CTkFrame(card, fg_color=color, height=6)
        bar.grid(row=2, column=0, sticky="ew", pady=(0, 20), padx=20)
 

# ============================================================
# COMPANY DETAILS SCREEN
# ============================================================
 
    def show_company_details(self):
        """Show company details form."""
        self._clear_main()
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

        content = ctk.CTkScrollableFrame(self.main_frame, fg_color="transparent")
        content.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(content, text="Company Details",
                     font=ctk.CTkFont(size=26, weight="bold")).grid(
                         row=0, column=0, pady=(10, 20), sticky="w", padx=10)

        form_frame = ctk.CTkFrame(content, fg_color="#f9f9f9")
        form_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        form_frame.grid_columnconfigure(0, weight=0)
        form_frame.grid_columnconfigure(1, weight=1)

        current_data = self.company_manager.get_company_data() or {}

        fields = [
            ("Company Name *", "name"),
            ("GSTIN", "gstin"),
            ("Address", "address"),
            ("Phone", "phone"),
            ("Email", "email"),
        ]

        entries = {}
        for row_idx, (label_text, field) in enumerate(fields):
            ctk.CTkLabel(form_frame, text=label_text,
                         font=ctk.CTkFont(size=14, weight="bold")).grid(
                             row=row_idx, column=0, sticky="w", padx=(25, 15), pady=10)
            entry = ctk.CTkEntry(form_frame, font=ctk.CTkFont(size=13))
            entry.grid(row=row_idx, column=1, padx=(0, 25), pady=10, sticky="ew")
            entry.insert(0, current_data.get(field, '') or '')
            entries[field] = entry

        # Bottom action row: logo upload on the left, Save button on the right.
        # Both are always visible without scrolling at 1200x750 and above.
        actions = ctk.CTkFrame(form_frame, fg_color="transparent")
        actions.grid(row=len(fields), column=0, columnspan=2,
                     sticky="ew", padx=25, pady=(15, 25))
        actions.grid_columnconfigure(1, weight=1)

        logo_frame = ctk.CTkFrame(actions, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(logo_frame, text="Company Logo:",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=(0, 12))

        def upload_logo():
            file_path = filedialog.askopenfilename(
                title="Select Logo Image",
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
            )
            if file_path:
                try:
                    with open(file_path, 'rb') as f:
                        img_data = f.read()
                    self.company_manager.set_logo(img_data)
                    messagebox.showinfo("Success", "Logo uploaded successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to upload logo: {e}")

        ctk.CTkButton(logo_frame, text="📷 Upload Logo", command=upload_logo,
                      height=45, width=170,
                      font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")

        def save_company():
            if not entries['name'].get().strip():
                messagebox.showerror("Error", "Company name is required!")
                return

            result = self.company_manager.update_company({
                'name': entries['name'].get().strip(),
                'gstin': entries['gstin'].get().strip(),
                'address': entries['address'].get().strip(),
                'phone': entries['phone'].get().strip(),
                'email': entries['email'].get().strip()
            })
            if result:
                messagebox.showinfo("Success", "Company details saved successfully!")
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Failed to save company details!")

        ctk.CTkButton(actions, text="💾 Save Company Details",
                      command=save_company, fg_color=self.color_primary,
                      height=50, width=260,
                      font=ctk.CTkFont(size=15, weight="bold")).grid(
                          row=0, column=1, sticky="e")

        
 

# ============================================================
# CUSTOMER MANAGEMENT SCREEN
# ============================================================
 
    def show_customers_management(self):
        """Show customer management with full CRUD."""
        self._clear_main()
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.main_frame, text="👥 Customer Management", 
                     font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="#f9f9f9")
        self.main_frame.grid_rowconfigure(1, weight=0)
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        search_entry = ctk.CTkEntry(search_frame, width=400, placeholder_text="Search by name, GSTIN, or phone...")
        search_entry.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        search_frame.grid_columnconfigure(0, weight=1)
        
        def do_search():
            term = search_entry.get().strip()
            if term:
                customers = self.customer_manager.search_customers(term)
            else:
                customers = self.customer_manager.get_all_customers()
            display_customers(customers)
        
        ctk.CTkButton(search_frame, text="🔍 Search", width=100, command=do_search).grid(row=0, column=1, padx=(10, 10), pady=10)
        
        list_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="white")
        self.main_frame.grid_rowconfigure(2, weight=1)
        list_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        list_frame.grid_columnconfigure(0, weight=1)
        
        btn_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        add_btn = ctk.CTkButton(btn_frame, text="+ Add New Customer", 
                               command=self.add_new_customer_dialog, height=45, fg_color=self.color_success,
                               font=ctk.CTkFont(size=14, weight="bold"))
        add_btn.pack(side="left", padx=(0, 10))
        
        refresh_btn = ctk.CTkButton(btn_frame, text="🔄 Refresh", 
                                   command=lambda: display_customers(None), height=45,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        refresh_btn.pack(side="left")
        
        def display_customers(customers=None):
            for widget in list_frame.winfo_children():
                widget.destroy()
            
            if customers is None:
                customers = self.customer_manager.get_all_customers()
            
            if not customers:
                ctk.CTkLabel(list_frame, text="No customers found!", 
                            font=ctk.CTkFont(size=14)).grid(row=0, column=0, pady=50)
                return
            
            header_frame = ctk.CTkFrame(list_frame, fg_color="#e0e0e0")
            header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
            header_frame.grid_columnconfigure(0, weight=1)
            header_frame.grid_columnconfigure(1, weight=1)
            header_frame.grid_columnconfigure(2, weight=1)
            header_frame.grid_columnconfigure(3, weight=1)
            
            ctk.CTkLabel(header_frame, text="Name", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, padx=10, pady=5)
            ctk.CTkLabel(header_frame, text="Phone", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=1, padx=10, pady=5)
            ctk.CTkLabel(header_frame, text="GSTIN", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=2, padx=10, pady=5)
            ctk.CTkLabel(header_frame, text="Actions", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=3, padx=10, pady=5)
            
            for i, c in enumerate(customers):
                row = ctk.CTkFrame(list_frame, fg_color="#f9f9f9" if i % 2 == 0 else "white")
                row.grid(row=i+1, column=0, sticky="ew", padx=10, pady=3)
                row.grid_columnconfigure(0, weight=1)
                row.grid_columnconfigure(1, weight=1)
                row.grid_columnconfigure(2, weight=1)
                row.grid_columnconfigure(3, weight=1)
                
                ctk.CTkLabel(row, text=c['name'], font=ctk.CTkFont(size=13)).grid(row=0, column=0, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=c.get('phone', '-'), font=ctk.CTkFont(size=13)).grid(row=0, column=1, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=c.get('gstin', '-'), font=ctk.CTkFont(size=13)).grid(row=0, column=2, sticky="w", padx=10, pady=8)
                
                action_frame = ctk.CTkFrame(row, fg_color="transparent")
                action_frame.grid(row=0, column=3, padx=10, pady=5)
                
                ctk.CTkButton(action_frame, text="✏️", width=30, height=25,
                             command=lambda cid=c['id']: self.edit_customer_dialog(cid)).pack(side="left", padx=2)
                ctk.CTkButton(action_frame, text="🗑️", width=30, height=25,
                             command=lambda cid=c['id']: self.delete_customer_record(cid),
                             fg_color=self.color_danger).pack(side="left", padx=2)
        
        display_customers()
    
    def add_new_customer_dialog(self):
        """Show add new customer dialog."""
        dialog = ctk.CTkToplevel(self.main_frame)
        dialog.title("Add New Customer")
        dialog.geometry("520x470")
        dialog.minsize(500, 450)
        dialog.transient(self.main_frame)
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(dialog, text="Add New Customer", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, columnspan=2, pady=(20, 10))
        
        form = ctk.CTkFrame(dialog)
        form.grid(row=1, column=0, columnspan=2, padx=20, pady=10)
        form.grid_columnconfigure(1, weight=1)
        
        fields = [
            ("Name *", "name"),
            ("GSTIN", "gstin"),
            ("Address", "address"),
            ("Phone", "phone"),
            ("Email", "email")
        ]
        
        entries = {}
        for i, (label_text, field) in enumerate(fields):
            ctk.CTkLabel(form, text=label_text, font=ctk.CTkFont(size=13, weight="bold")).grid(row=i, column=0, sticky="w", padx=10, pady=8)
            entry = ctk.CTkEntry(form, font=ctk.CTkFont(size=13), width=280)
            entry.grid(row=i, column=1, padx=(10, 10), pady=8, sticky="ew")
            entries[field] = entry
        
        def save_customer():
            if not entries['name'].get():
                messagebox.showerror("Error", "Customer name is required!")
                return
            
            data = {field: entries[field].get().strip() for _, field in fields}
            result = self.customer_manager.add_customer(data)
            
            if result.get('success'):
                messagebox.showinfo("Success", "Customer added successfully!")
                dialog.destroy()
                self.show_customers_management()
            else:
                messagebox.showerror("Error", f"Failed to add customer: {result.get('error', 'Unknown error')}")
        
        ctk.CTkButton(dialog, text="💾 Save Customer", command=save_customer, 
                     fg_color=self.color_success, height=45, width=200,
                     font=ctk.CTkFont(size=14, weight="bold")).grid(row=2, column=0, columnspan=2, pady=(20, 10))
    
    def edit_customer_dialog(self, customer_id):
        """Show edit customer dialog."""
        customer = self.customer_manager.get_customer(customer_id)
        if not customer:
            messagebox.showerror("Error", "Customer not found!")
            return
        
        dialog = ctk.CTkToplevel(self.main_frame)
        dialog.title("Edit Customer")
        dialog.geometry("520x470")
        dialog.minsize(500, 450)
        dialog.transient(self.main_frame)
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(dialog, text="Edit Customer", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, columnspan=2, pady=(20, 10))
        
        form = ctk.CTkFrame(dialog)
        form.grid(row=1, column=0, columnspan=2, padx=20, pady=10)
        form.grid_columnconfigure(1, weight=1)
        
        fields = [
            ("Name *", "name"),
            ("GSTIN", "gstin"),
            ("Address", "address"),
            ("Phone", "phone"),
            ("Email", "email")
        ]
        
        entries = {}
        for i, (label_text, field) in enumerate(fields):
            ctk.CTkLabel(form, text=label_text, font=ctk.CTkFont(size=13, weight="bold")).grid(row=i, column=0, sticky="w", padx=10, pady=8)
            entry = ctk.CTkEntry(form, font=ctk.CTkFont(size=13), width=280)
            entry.insert(0, customer.get(field, '') or '')
            entry.grid(row=i, column=1, padx=(10, 10), pady=8, sticky="ew")
            entries[field] = entry
        
        def save_customer():
            if not entries['name'].get():
                messagebox.showerror("Error", "Customer name is required!")
                return
            
            data = {field: entries[field].get().strip() for _, field in fields}
            data['id'] = customer_id
            result = self.customer_manager.update_customer(data)
            
            if result.get('success'):
                messagebox.showinfo("Success", "Customer updated successfully!")
                dialog.destroy()
                self.show_customers_management()
            else:
                messagebox.showerror("Error", f"Failed to update customer: {result.get('error', 'Unknown error')}")
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=2, pady=(20, 10))
        
        ctk.CTkButton(btn_frame, text="💾 Save Changes", command=save_customer, 
                     fg_color=self.color_success, height=45, width=150,
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="❌ Cancel", command=dialog.destroy, height=45, width=120,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=10)
    
    def delete_customer_record(self, customer_id):
        """Delete a customer record."""
        customer = self.customer_manager.get_customer(customer_id)
        if not customer:
            messagebox.showerror("Error", "Customer not found!")
            return
        
        result = messagebox.askyesno("Delete Customer", 
                                     f"Are you sure you want to delete customer '{customer['name']}'?\n\n"
                                     "This will also delete all associated invoices!")
        if result:
            res = self.customer_manager.delete_customer(customer_id)
            if res.get('success'):
                messagebox.showinfo("Success", "Customer deleted successfully!")
                self.show_customers_management()
            else:
                messagebox.showerror("Error", res.get('error', 'Failed to delete customer'))


# ============================================================
# PRODUCTS MANAGEMENT SCREEN
# ============================================================
 
    def show_products_management(self):
        """Show product management with full CRUD."""
        self._clear_main()
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.main_frame, text="📦 Product Management", 
                     font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="#f9f9f9")
        self.main_frame.grid_rowconfigure(1, weight=0)
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        search_entry = ctk.CTkEntry(search_frame, width=400, placeholder_text="Search by name, product code, or HSN...")
        search_entry.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        search_frame.grid_columnconfigure(0, weight=1)
        
        def do_search():
            term = search_entry.get().strip()
            if term:
                products = self.product_manager.search_products(term)
            else:
                products = self.product_manager.get_all_products()
            display_products(products)
        
        ctk.CTkButton(search_frame, text="🔍 Search", width=100, command=do_search).grid(row=0, column=1, padx=(10, 10), pady=10)
        
        list_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="white")
        self.main_frame.grid_rowconfigure(2, weight=1)
        list_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        list_frame.grid_columnconfigure(0, weight=1)
        
        btn_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        add_btn = ctk.CTkButton(btn_frame, text="+ Add New Product", 
                               command=self.add_new_product_dialog, height=45, fg_color=self.color_success,
                               font=ctk.CTkFont(size=14, weight="bold"))
        add_btn.pack(side="left", padx=(0, 10))
        
        refresh_btn = ctk.CTkButton(btn_frame, text="🔄 Refresh", 
                                   command=lambda: display_products(None), height=45,
                                   font=ctk.CTkFont(size=14, weight="bold"))
        refresh_btn.pack(side="left")
        
        def display_products(products=None):
            for widget in list_frame.winfo_children():
                widget.destroy()
            
            if products is None:
                products = self.product_manager.get_all_products()
            
            if not products:
                ctk.CTkLabel(list_frame, text="No products found!", 
                            font=ctk.CTkFont(size=14)).grid(row=0, column=0, pady=50)
                return
            
            header_frame = ctk.CTkFrame(list_frame, fg_color="#e0e0e0")
            header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
            header_frame.grid_columnconfigure(0, weight=2)
            header_frame.grid_columnconfigure(1, weight=1)
            header_frame.grid_columnconfigure(2, weight=1)
            header_frame.grid_columnconfigure(3, weight=1)
            header_frame.grid_columnconfigure(4, weight=1)
            header_frame.grid_columnconfigure(5, weight=1)
            
            headers = ["Name", "HSN/SAC", "Price (₹)", "Tax Type", "Stock", "Actions"]
            for j, h in enumerate(headers):
                ctk.CTkLabel(header_frame, text=h, font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=j, padx=10, pady=5)
            
            for i, p in enumerate(products):
                row = ctk.CTkFrame(list_frame, fg_color="#f9f9f9" if i % 2 == 0 else "white")
                row.grid(row=i+1, column=0, sticky="ew", padx=10, pady=3)
                row.grid_columnconfigure(0, weight=2)
                row.grid_columnconfigure(1, weight=1)
                row.grid_columnconfigure(2, weight=1)
                row.grid_columnconfigure(3, weight=1)
                row.grid_columnconfigure(4, weight=1)
                row.grid_columnconfigure(5, weight=1)
                
                ctk.CTkLabel(row, text=p['name'], font=ctk.CTkFont(size=13)).grid(row=0, column=0, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=p.get('hsn_sac', '-'), font=ctk.CTkFont(size=13)).grid(row=0, column=1, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=f"₹{p['rate']:.2f}", font=ctk.CTkFont(size=13)).grid(row=0, column=2, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=p.get('tax_type', 'CGST'), font=ctk.CTkFont(size=13)).grid(row=0, column=3, sticky="w", padx=10, pady=8)
                ctk.CTkLabel(row, text=str(p.get('stock', 0)), font=ctk.CTkFont(size=13)).grid(row=0, column=4, sticky="w", padx=10, pady=8)
                
                action_frame = ctk.CTkFrame(row, fg_color="transparent")
                action_frame.grid(row=0, column=5, padx=10, pady=5)
                
                ctk.CTkButton(action_frame, text="✏️", width=30, height=25,
                             command=lambda pid=p['id']: self.edit_product_dialog(pid)).pack(side="left", padx=2)
                ctk.CTkButton(action_frame, text="🗑️", width=30, height=25,
                             command=lambda pid=p['id']: self.delete_product_record(pid),
                             fg_color=self.color_danger).pack(side="left", padx=2)
        
        display_products()
    
    def add_new_product_dialog(self):
        """Show add new product dialog."""
        dialog = ctk.CTkToplevel(self.main_frame)
        dialog.title("Add New Product")
        dialog.geometry("620x640")
        dialog.minsize(580, 620)
        dialog.transient(self.main_frame)
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(dialog, text="Add New Product", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, columnspan=2, pady=(20, 10))
        
        form = ctk.CTkFrame(dialog)
        form.grid(row=1, column=0, columnspan=2, padx=20, pady=10)
        form.grid_columnconfigure(1, weight=1)
        
        fields = [
            ("Product Name *", "name"),
            ("Product Code", "product_code"),
            ("HSN/SAC Code", "hsn_sac"),
            ("Description", "description"),
            ("Price (₹) *", "rate"),
            ("CGST Rate (%)", "cgst_rate"),
            ("SGST Rate (%)", "sgst_rate"),
            ("IGST Rate (%)", "igst_rate"),
            ("Stock Quantity", "stock")
        ]
        
        entries = {}
        for i, (label_text, field) in enumerate(fields):
            ctk.CTkLabel(form, text=label_text, font=ctk.CTkFont(size=13, weight="bold")).grid(row=i, column=0, sticky="w", padx=10, pady=6)
            entry = ctk.CTkEntry(form, font=ctk.CTkFont(size=13), width=280)
            entry.grid(row=i, column=1, padx=(10, 10), pady=6, sticky="ew")
            entries[field] = entry
        
        entries['cgst_rate'].insert(0, "6.0")
        entries['sgst_rate'].insert(0, "6.0")
        entries['igst_rate'].insert(0, "12.0")
        entries['stock'].insert(0, "0")
        entries['rate'].insert(0, "0.0")
        
        ctk.CTkLabel(form, text="Tax Type", font=ctk.CTkFont(size=13, weight="bold")).grid(row=len(fields), column=0, sticky="w", padx=10, pady=6)
        tax_var = ctk.StringVar(value="CGST")
        tax_frame = ctk.CTkFrame(form, fg_color="transparent")
        tax_frame.grid(row=len(fields), column=1, sticky="w", padx=(10, 10), pady=6)
        ctk.CTkRadioButton(tax_frame, variable=tax_var, value="CGST", text="CGST/SGST", font=ctk.CTkFont(size=13)).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(tax_frame, variable=tax_var, value="IGST", text="IGST", font=ctk.CTkFont(size=13)).pack(side="left")
        
        def save_product():
            if not entries['name'].get():
                messagebox.showerror("Error", "Product name is required!")
                return
            
            try:
                rate = float(entries['rate'].get())
                cgst_rate = float(entries['cgst_rate'].get())
                sgst_rate = float(entries['sgst_rate'].get())
                igst_rate = float(entries['igst_rate'].get())
                stock = float(entries['stock'].get())
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers!")
                return
            
            tax_type = tax_var.get()
            
            data = {
                'name': entries['name'].get(),
                'product_code': entries['product_code'].get(),
                'hsn_sac': entries['hsn_sac'].get(),
                'description': entries['description'].get(),
                'rate': rate,
                'tax_type': tax_type,
                'cgst_rate': cgst_rate,
                'sgst_rate': sgst_rate,
                'igst_rate': igst_rate,
                'stock': stock
            }
            
            result = self.product_manager.add_product(data)
            
            if result.get('success'):
                messagebox.showinfo("Success", "Product added successfully!")
                dialog.destroy()
                self.show_products_management()
            else:
                messagebox.showerror("Error", f"Failed to add product: {result.get('error', 'Unknown error')}")
        
        ctk.CTkButton(dialog, text="💾 Save Product", command=save_product, 
                     fg_color=self.color_success, height=45, width=200,
                     font=ctk.CTkFont(size=14, weight="bold")).grid(row=len(fields)+1, column=0, columnspan=2, pady=(20, 10))
    
    def edit_product_dialog(self, product_id):
        """Show edit product dialog."""
        product = self.product_manager.get_product(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found!")
            return
        
        dialog = ctk.CTkToplevel(self.main_frame)
        dialog.title("Edit Product")
        dialog.geometry("620x640")
        dialog.minsize(580, 620)
        dialog.transient(self.main_frame)
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(dialog, text="Edit Product", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, columnspan=2, pady=(20, 10))
        
        form = ctk.CTkFrame(dialog)
        form.grid(row=1, column=0, columnspan=2, padx=20, pady=10)
        form.grid_columnconfigure(1, weight=1)
        
        fields = [
            ("Product Name *", "name"),
            ("Product Code", "product_code"),
            ("HSN/SAC Code", "hsn_sac"),
            ("Description", "description"),
            ("Price (₹) *", "rate"),
            ("CGST Rate (%)", "cgst_rate"),
            ("SGST Rate (%)", "sgst_rate"),
            ("IGST Rate (%)", "igst_rate"),
            ("Stock Quantity", "stock")
        ]
        
        entries = {}
        for i, (label_text, field) in enumerate(fields):
            ctk.CTkLabel(form, text=label_text, font=ctk.CTkFont(size=13, weight="bold")).grid(row=i, column=0, sticky="w", padx=10, pady=6)
            entry = ctk.CTkEntry(form, font=ctk.CTkFont(size=13), width=280)
            entry.insert(0, str(product.get(field, '') or ''))
            entry.grid(row=i, column=1, padx=(10, 10), pady=6, sticky="ew")
            entries[field] = entry
        
        ctk.CTkLabel(form, text="Tax Type", font=ctk.CTkFont(size=13, weight="bold")).grid(row=len(fields), column=0, sticky="w", padx=10, pady=6)
        tax_var = ctk.StringVar(value=product.get('tax_type', 'CGST'))
        tax_frame = ctk.CTkFrame(form, fg_color="transparent")
        tax_frame.grid(row=len(fields), column=1, sticky="w", padx=(10, 10), pady=6)
        ctk.CTkRadioButton(tax_frame, variable=tax_var, value="CGST", text="CGST/SGST", font=ctk.CTkFont(size=13)).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(tax_frame, variable=tax_var, value="IGST", text="IGST", font=ctk.CTkFont(size=13)).pack(side="left")
        
        def save_product():
            if not entries['name'].get():
                messagebox.showerror("Error", "Product name is required!")
                return
            
            try:
                rate = float(entries['rate'].get())
                cgst_rate = float(entries['cgst_rate'].get())
                sgst_rate = float(entries['sgst_rate'].get())
                igst_rate = float(entries['igst_rate'].get())
                stock = float(entries['stock'].get())
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers!")
                return
            
            tax_type = tax_var.get()
            
            data = {
                'name': entries['name'].get(),
                'product_code': entries['product_code'].get(),
                'hsn_sac': entries['hsn_sac'].get(),
                'description': entries['description'].get(),
                'rate': rate,
                'tax_type': tax_type,
                'cgst_rate': cgst_rate,
                'sgst_rate': sgst_rate,
                'igst_rate': igst_rate,
                'stock': stock,
                'id': product_id
            }
            
            result = self.product_manager.update_product(data)
            
            if result.get('success'):
                messagebox.showinfo("Success", "Product updated successfully!")
                dialog.destroy()
                self.show_products_management()
            else:
                messagebox.showerror("Error", f"Failed to update product: {result.get('error', 'Unknown error')}")
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=(20, 10))
        
        ctk.CTkButton(btn_frame, text="💾 Save Changes", command=save_product, 
                     fg_color=self.color_success, height=45, width=150,
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="❌ Cancel", command=dialog.destroy, height=40, width=100,
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=10)
    
    def delete_product_record(self, product_id):
        """Delete a product record."""
        product = self.product_manager.get_product(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found!")
            return
        
        result = messagebox.askyesno("Delete Product", 
                                     f"Are you sure you want to delete product '{product['name']}'?")
        if result:
            res = self.product_manager.delete_product(product_id)
            if res.get('success'):
                messagebox.showinfo("Success", "Product deleted successfully!")
                self.show_products_management()
            else:
                messagebox.showerror("Error", res.get('error', 'Failed to delete product'))


# ============================================================
# INVOICE CREATION SCREEN
# ============================================================
 
    def show_invoice_creation(self):
        """Show invoice creation screen with manual entry fields."""
        self._clear_main()
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(2, weight=1)

        self.current_invoice_items = []
        self.current_invoice_customer_id = None

        # ---- Header with Save button on the right (always visible) ----
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="📄 Create New Invoice",
                     font=ctk.CTkFont(size=26, weight="bold")).grid(
                         row=0, column=0, sticky="w")

        ctk.CTkButton(header, text="💾 Save Invoice", command=self._save_invoice,
                      height=45, fg_color=self.color_success, width=200,
                      font=ctk.CTkFont(size=14, weight="bold")).grid(
                          row=0, column=1, sticky="e")

        # ---- Customer details (manual entry) ----
        customer_frame = ctk.CTkFrame(self.main_frame, fg_color="#f9f9f9")
        customer_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        customer_frame.grid_columnconfigure(1, weight=1)
        customer_frame.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(customer_frame, text="Customer Details",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(
                         row=0, column=0, columnspan=4, sticky="w", padx=20, pady=(10, 5))

        label_font = ctk.CTkFont(size=13, weight="bold")
        entry_font = ctk.CTkFont(size=13)

        ctk.CTkLabel(customer_frame, text="Customer Name:", font=label_font).grid(
            row=1, column=0, sticky="w", padx=(20, 10), pady=5)
        self.cust_name_entry = ctk.CTkEntry(customer_frame, font=entry_font,
                                            placeholder_text="Enter customer name")
        self.cust_name_entry.grid(row=1, column=1, padx=(0, 20), pady=5, sticky="ew")

        ctk.CTkLabel(customer_frame, text="GSTIN:", font=label_font).grid(
            row=1, column=2, sticky="w", padx=(10, 10), pady=5)
        self.cust_gstin_entry = ctk.CTkEntry(customer_frame, font=entry_font,
                                             placeholder_text="GSTIN (optional)")
        self.cust_gstin_entry.grid(row=1, column=3, padx=(0, 20), pady=5, sticky="ew")

        ctk.CTkLabel(customer_frame, text="Address:", font=label_font).grid(
            row=2, column=0, sticky="w", padx=(20, 10), pady=5)
        self.cust_addr_entry = ctk.CTkEntry(customer_frame, font=entry_font,
                                            placeholder_text="Customer address")
        self.cust_addr_entry.grid(row=2, column=1, padx=(0, 20), pady=5, sticky="ew")

        ctk.CTkLabel(customer_frame, text="Phone:", font=label_font).grid(
            row=2, column=2, sticky="w", padx=(10, 10), pady=5)
        self.cust_phone_entry = ctk.CTkEntry(customer_frame, font=entry_font,
                                             placeholder_text="Phone number")
        self.cust_phone_entry.grid(row=2, column=3, padx=(0, 20), pady=5, sticky="ew")

        ctk.CTkLabel(customer_frame, text="Email:", font=label_font).grid(
            row=3, column=0, sticky="w", padx=(20, 10), pady=5)
        self.cust_email_entry = ctk.CTkEntry(customer_frame, font=entry_font,
                                             placeholder_text="Email address")
        self.cust_email_entry.grid(row=3, column=1, padx=(0, 20), pady=5, sticky="ew")

        today = datetime.date.today().strftime('%Y-%m-%d')
        ctk.CTkLabel(customer_frame, text="Invoice Date:", font=label_font).grid(
            row=3, column=2, sticky="w", padx=(10, 10), pady=5)
        self.date_entry = ctk.CTkEntry(customer_frame, font=entry_font)
        self.date_entry.insert(0, today)
        self.date_entry.grid(row=3, column=3, padx=(0, 20), pady=5, sticky="ew")

        # ---- Items section: fixed entry form, scrollable table, totals ----
        items_section = ctk.CTkFrame(self.main_frame, fg_color="white")
        items_section.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        items_section.grid_columnconfigure(0, weight=1)
        items_section.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(items_section, text="Add Items to Invoice",
                     font=ctk.CTkFont(size=18, weight="bold")).grid(
                         row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        item_form = ctk.CTkFrame(items_section, fg_color="#f9f9f9")
        item_form.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        item_form.grid_columnconfigure(0, weight=0)
        item_form.grid_columnconfigure(1, weight=1)
        item_form.grid_columnconfigure(2, weight=0)
        item_form.grid_columnconfigure(3, weight=1)

        item_label_font = ctk.CTkFont(size=13, weight="bold")

        def add_field(row, col, label_text, placeholder="", default=""):
            ctk.CTkLabel(item_form, text=label_text, font=item_label_font).grid(
                row=row, column=col, sticky="w", padx=(15, 10), pady=7)
            entry = ctk.CTkEntry(item_form, font=entry_font,
                                 placeholder_text=placeholder)
            entry.grid(row=row, column=col + 1, padx=(0, 20), pady=7, sticky="ew")
            if default:
                entry.insert(0, default)
            return entry

        self.item_name_entry = add_field(0, 0, "Product Name *", "Enter product name")
        self.item_code_entry = add_field(0, 2, "Product Code", "e.g., P-101")
        self.item_hsn_entry = add_field(1, 0, "HSN/SAC Code", "e.g., 9983")
        self.item_desc_entry = add_field(1, 2, "Description", "Item description")
        self.item_qty_entry = add_field(2, 0, "Quantity", "", "1")
        self.item_rate_entry = add_field(2, 2, "Rate (₹)", "", "0.0")
        self.item_disc_entry = add_field(3, 0, "Discount (₹)", "", "0")
        self.item_cgst_entry = add_field(4, 0, "CGST %", "", "6.0")
        self.item_sgst_entry = add_field(4, 2, "SGST %", "", "6.0")
        self.item_igst_entry = add_field(5, 0, "IGST %", "", "12.0")

        ctk.CTkLabel(item_form, text="GST Type", font=item_label_font).grid(
            row=3, column=2, sticky="w", padx=(15, 10), pady=7)
        self.gst_type_var = ctk.StringVar(value="CGST + SGST")
        ctk.CTkOptionMenu(item_form, variable=self.gst_type_var,
                          values=["CGST + SGST", "IGST"],
                          font=entry_font).grid(
                              row=3, column=3, padx=(0, 20), pady=7, sticky="ew")

        ctk.CTkButton(item_form, text="➕ Add Item to Invoice",
                      command=self._add_item_to_current_invoice,
                      fg_color=self.color_primary, height=45, width=240,
                      font=ctk.CTkFont(size=14, weight="bold")).grid(
                          row=5, column=3, padx=(0, 20), pady=7, sticky="e")

        ctk.CTkLabel(items_section, text="Invoice Items",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(
                         row=2, column=0, sticky="w", padx=10, pady=(0, 5))

        self.items_table_frame = ctk.CTkScrollableFrame(
            items_section, fg_color="#f9f9f9", height=140)
        self.items_table_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 5))
        self.items_table_frame.grid_columnconfigure(0, weight=1)

        totals_frame = ctk.CTkFrame(items_section, fg_color="#eaf4fa")
        totals_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))
        totals_frame.grid_columnconfigure(0, weight=1)
        self.totals_label = ctk.CTkLabel(
            totals_frame, text="", font=ctk.CTkFont(size=14, weight="bold"),
            anchor="e", justify="right")
        self.totals_label.grid(row=0, column=0, sticky="e", padx=15, pady=10)

        self._refresh_items_table()

    def _refresh_items_table(self):
        """Draw the current invoice items and update the totals bar."""
        if not hasattr(self, 'items_table_frame'):
            return

        for widget in self.items_table_frame.winfo_children():
            widget.destroy()

        items = self.current_invoice_items
        if not items:
            ctk.CTkLabel(
                self.items_table_frame,
                text="No items added yet. Fill the form above and click 'Add Item'.",
                font=ctk.CTkFont(size=13)).grid(row=0, column=0, pady=25)
            self._update_invoice_totals()
            return

        headers = ["#", "Product", "HSN/SAC", "Qty", "Rate (₹)",
                   "Discount (₹)", "GST", "Total (₹)", ""]
        weights = [0, 2, 1, 0, 1, 1, 1, 1, 0]
        for col, weight in enumerate(weights):
            self.items_table_frame.grid_columnconfigure(col, weight=weight)

        for col, text in enumerate(headers):
            ctk.CTkLabel(self.items_table_frame, text=text,
                         font=ctk.CTkFont(size=12, weight="bold")).grid(
                             row=0, column=col, padx=6, pady=(8, 5),
                             sticky="w" if col < 2 else "e")

        for idx, item in enumerate(items):
            bg = "white" if idx % 2 == 0 else "#f2f2f2"
            name = item.get('name', '') or ''
            if len(name) > 42:
                name = name[:39] + "..."
            values = [
                str(idx + 1),
                name,
                item.get('hsn_sac', '-') or '-',
                f"{item.get('quantity', 0):g}",
                f"{item.get('rate', 0):,.2f}",
                f"{item.get('discount', 0):,.2f}",
                item.get('tax_type', 'CGST + SGST'),
                f"{item.get('total', 0):,.2f}",
            ]
            for col, value in enumerate(values):
                ctk.CTkLabel(self.items_table_frame, text=value,
                             font=ctk.CTkFont(size=12), fg_color=bg,
                             anchor="w" if col < 2 else "e").grid(
                                 row=idx + 1, column=col, padx=6, pady=6,
                                 sticky="w" if col < 2 else "e")
            ctk.CTkButton(self.items_table_frame, text="✕", width=28, height=24,
                          fg_color=self.color_danger,
                          command=lambda i=idx: self._remove_invoice_item(i)).grid(
                              row=idx + 1, column=8, padx=6, pady=4)

        self._update_invoice_totals()

    def _remove_invoice_item(self, index):
        """Remove one item from the invoice being created."""
        if 0 <= index < len(self.current_invoice_items):
            self.current_invoice_items.pop(index)
            self._refresh_items_table()

    def _update_invoice_totals(self):
        """Recalculate and display subtotal, GST breakup and grand total."""
        subtotal = cgst = sgst = igst = 0.0
        for item in self.current_invoice_items:
            item_subtotal = item.get('subtotal', 0)
            subtotal += item_subtotal
            if item.get('tax_type') == 'IGST':
                igst += item_subtotal * item.get('igst_rate', 0) / 100
            else:
                cgst += item_subtotal * item.get('cgst_rate', 0) / 100
                sgst += item_subtotal * item.get('sgst_rate', 0) / 100

        grand_total = subtotal + cgst + sgst + igst
        if hasattr(self, 'totals_label'):
            self.totals_label.configure(
                text=(f"Subtotal: ₹{subtotal:,.2f}    "
                      f"CGST: ₹{cgst:,.2f}    SGST: ₹{sgst:,.2f}    "
                      f"IGST: ₹{igst:,.2f}    Grand Total: ₹{grand_total:,.2f}"))

    
    def _add_item_to_current_invoice(self):
        """Add item to current invoice items list using manual entry fields."""
        product_name = self.item_name_entry.get().strip()
        if not product_name:
            messagebox.showerror("Error", "Product name is required!")
            return
        
        try:
            qty = float(self.item_qty_entry.get()) if self.item_qty_entry.get() else 1.0
            rate = float(self.item_rate_entry.get()) if self.item_rate_entry.get() else 0.0
            discount = float(self.item_disc_entry.get()) if self.item_disc_entry.get() else 0
            cgst_rate = float(self.item_cgst_entry.get()) if self.item_cgst_entry.get() else 6.0
            sgst_rate = float(self.item_sgst_entry.get()) if self.item_sgst_entry.get() else 6.0
            igst_rate = float(self.item_igst_entry.get()) if self.item_igst_entry.get() else 12.0
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
            return
        
        product_code = self.item_code_entry.get().strip()
        hsn_sac = self.item_hsn_entry.get().strip()
        description = self.item_desc_entry.get().strip()
        gst_type = self.gst_type_var.get()

        subtotal = (rate * qty) - discount
        if subtotal < 0:
            messagebox.showerror("Error", "Discount cannot be more than the item amount!")
            return

        if gst_type == 'IGST':
            tax_amount = subtotal * igst_rate / 100
        else:
            # Intra-state sale: CGST and SGST are both charged
            tax_amount = subtotal * (cgst_rate + sgst_rate) / 100

        total = subtotal + tax_amount

        item = {
            'product_id': 0,
            'name': product_name,
            'product_code': product_code,
            'description': description,
            'hsn_sac': hsn_sac,
            'quantity': qty,
            'rate': rate,
            'discount': discount,
            'tax_type': gst_type,
            'cgst_rate': cgst_rate,
            'sgst_rate': sgst_rate,
            'igst_rate': igst_rate,
            'subtotal': subtotal,
            'tax_amount': tax_amount,
            'total': total
        }
        
        self.current_invoice_items.append(item)
        self._refresh_items_table()
        
        self.item_name_entry.delete(0, 'end')
        self.item_code_entry.delete(0, 'end')
        self.item_hsn_entry.delete(0, 'end')
        self.item_desc_entry.delete(0, 'end')
        self.item_qty_entry.delete(0, 'end')
        self.item_qty_entry.insert(0, "1")
        self.item_rate_entry.delete(0, 'end')
        self.item_rate_entry.insert(0, "0.0")
        self.item_disc_entry.delete(0, 'end')
        self.item_disc_entry.insert(0, "0")
        self.item_cgst_entry.delete(0, 'end')
        self.item_cgst_entry.insert(0, "6.0")
        self.item_sgst_entry.delete(0, 'end')
        self.item_sgst_entry.insert(0, "6.0")
        self.item_igst_entry.delete(0, 'end')
        self.item_igst_entry.insert(0, "12.0")
        self.gst_type_var.set("CGST + SGST")
    
    def _save_invoice(self):
        """Save the current invoice to database with customer details."""
        if not self.current_invoice_items:
            messagebox.showerror("Error", "Please add at least one item to the invoice!")
            return
        
        cust_name = self.cust_name_entry.get().strip()
        cust_gstin = self.cust_gstin_entry.get().strip() or None
        cust_address = self.cust_addr_entry.get().strip() or None
        cust_phone = self.cust_phone_entry.get().strip() or None
        cust_email = self.cust_email_entry.get().strip() or None
        
        customer_id = None
        if cust_name:
            existing_customers = self.customer_manager.get_all_customers()
            for c in existing_customers:
                if c['name'] == cust_name:
                    customer_id = c['id']
                    break
            
            if customer_id is None:
                result = self.customer_manager.add_customer({
                    'name': cust_name,
                    'gstin': cust_gstin or '',
                    'address': cust_address or '',
                    'phone': cust_phone or '',
                    'email': cust_email or ''
                })
                if result.get('success'):
                    customer_id = result['id']
        
        invoice_date = self.date_entry.get().strip() or datetime.date.today().strftime('%Y-%m-%d')
        grand_total = sum(i['total'] for i in self.current_invoice_items)

        invoice_id = self.invoice_manager.create_invoice(
            customer_id=customer_id,
            items=self.current_invoice_items,
            date=invoice_date
        )

        if invoice_id:
            saved_invoice = self.invoice_manager.get_invoice(invoice_id) or {}
            invoice_number = saved_invoice.get('invoice_number', '')

            messagebox.showinfo("Invoice Saved Successfully!",
                               f"Invoice No: {invoice_number}\n"
                               f"Customer: {cust_name if cust_name else 'Cash Customer'}\n"
                               f"Total: ₹{grand_total:,.2f}\n\n"
                               "Invoice has been saved to the database!")
            self.current_invoice_items = []
            self.current_invoice_customer_id = None
            self._refresh_items_table()
            
            # Clear all customer fields
            self.cust_name_entry.delete(0, 'end')
            self.cust_gstin_entry.delete(0, 'end')
            self.cust_addr_entry.delete(0, 'end')
            self.cust_phone_entry.delete(0, 'end')
            self.cust_email_entry.delete(0, 'end')
            self.date_entry.delete(0, 'end')
            self.date_entry.insert(0, datetime.date.today().strftime('%Y-%m-%d'))
            
            # Stay on Create Invoice screen - user can add more invoices
        else:
            messagebox.showerror("Error", "Failed to save invoice!")

 

# ============================================================
# INVOICES LIST SCREEN
# ============================================================
 
    def show_invoices_list(self):
        """Show all invoices with view/delete/PDF options."""
        self._clear_main()
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.main_frame, text="📄 Invoice History", 
                     font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="#f9f9f9")
        self.main_frame.grid_rowconfigure(1, weight=0)
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        search_entry = ctk.CTkEntry(search_frame, width=400, placeholder_text="Search by invoice number or customer...")
        search_entry.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        search_frame.grid_columnconfigure(0, weight=1)
        
        def do_search():
            term = search_entry.get().strip()
            if term:
                invoices = self.invoice_manager.search_invoices(term)
            else:
                invoices = self.invoice_manager.get_all_invoices()
            display_invoices(invoices)
        
        ctk.CTkButton(search_frame, text="🔍 Search", width=100, command=do_search).grid(row=0, column=1, padx=(10, 10), pady=10)
        
        list_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="white")
        self.main_frame.grid_rowconfigure(2, weight=1)
        list_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 10))
        list_frame.grid_columnconfigure(0, weight=1)
        
        def display_invoices(invoices=None):
            for widget in list_frame.winfo_children():
                widget.destroy()
            
            if invoices is None:
                invoices = self.invoice_manager.get_all_invoices()
            
            if not invoices:
                ctk.CTkLabel(list_frame, text="No invoices found!", 
                            font=ctk.CTkFont(size=14)).grid(row=0, column=0, pady=50)
                return
            
            header_frame = ctk.CTkFrame(list_frame, fg_color="#e0e0e0")
            header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
            
            ctk.CTkLabel(header_frame, text="Invoice No", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Date", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=1, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Customer", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Total (₹)", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=3, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Status", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=4, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(header_frame, text="Actions", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=5, padx=10, pady=5, sticky="w")
            
            for i, inv in enumerate(invoices):
                row = ctk.CTkFrame(list_frame, fg_color="#f9f9f9" if i % 2 == 0 else "white")
                row.grid(row=i+1, column=0, sticky="ew", padx=10, pady=3)
                
                date = inv['date'] if inv['date'] else '-'
                cust = inv.get('customer_name', 'Cash')
                total = f"₹{inv['total_amount']:,.2f}"
                status = inv.get('payment_status', 'Unpaid')
                
                ctk.CTkLabel(row, text=inv['invoice_number'], font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=10, pady=8, sticky="w")
                ctk.CTkLabel(row, text=date, font=ctk.CTkFont(size=13)).grid(row=0, column=1, padx=10, pady=8, sticky="w")
                ctk.CTkLabel(row, text=cust, font=ctk.CTkFont(size=13)).grid(row=0, column=2, padx=10, pady=8, sticky="w")
                ctk.CTkLabel(row, text=total, font=ctk.CTkFont(size=13)).grid(row=0, column=3, padx=10, pady=8, sticky="w")
                
                status_color = self.color_success if status == 'Paid' else self.color_warning
                ctk.CTkLabel(row, text=status, font=ctk.CTkFont(size=13), text_color=status_color).grid(row=0, column=4, padx=10, pady=8, sticky="w")
                
                action_frame = ctk.CTkFrame(row, fg_color="transparent")
                action_frame.grid(row=0, column=5, padx=10, pady=5)
                
                ctk.CTkButton(action_frame, text="👁️", width=30, height=25,
                             command=lambda iid=inv['id']: self.view_invoice_details(iid)).pack(side="left", padx=2)
                ctk.CTkButton(action_frame, text="📄", width=30, height=25,
                             command=lambda iid=inv['id']: self.download_invoice_pdf(iid)).pack(side="left", padx=2)
                ctk.CTkButton(action_frame, text="🗑️", width=30, height=25,
                             command=lambda iid=inv['id']: self.delete_invoice_record(iid),
                             fg_color=self.color_danger).pack(side="left", padx=2)
        
        display_invoices()
    
    def view_invoice_details(self, invoice_id):
        """View complete invoice details."""
        invoice = self.invoice_manager.get_invoice(invoice_id)
        if not invoice:
            messagebox.showerror("Error", "Invoice not found!")
            return
        
        dialog = ctk.CTkToplevel(self.main_frame)
        dialog.title(f"Invoice Details - {invoice['invoice_number']}")
        dialog.geometry("720x640")
        dialog.minsize(680, 580)
        dialog.transient(self.main_frame)
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        
        company = self.company_manager.get_company_data() or {}
        
        ctk.CTkLabel(dialog, text="INVOICE", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, pady=(20, 5))
        ctk.CTkLabel(dialog, text=invoice['invoice_number'], font=ctk.CTkFont(size=16, weight="bold")).grid(row=1, column=0, pady=(0, 20))
        
        info_frame = ctk.CTkFrame(dialog, fg_color="#f9f9f9")
        info_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(info_frame, text="FROM:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", padx=15, pady=(10, 2))
        ctk.CTkLabel(info_frame, text=company.get('name', 'My Company'), font=ctk.CTkFont(size=13)).grid(row=1, column=0, sticky="w", padx=15)
        ctk.CTkLabel(info_frame, text=f"GSTIN: {company.get('gstin', '-')}", font=ctk.CTkFont(size=12)).grid(row=2, column=0, sticky="w", padx=15)
        ctk.CTkLabel(info_frame, text=company.get('address', '-'), font=ctk.CTkFont(size=12)).grid(row=3, column=0, sticky="w", padx=15, pady=(0, 10))
        
        ctk.CTkLabel(info_frame, text="TO:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=1, sticky="w", padx=15, pady=(10, 2))
        ctk.CTkLabel(info_frame, text=invoice.get('customer_name', 'Cash Customer'), font=ctk.CTkFont(size=13)).grid(row=1, column=1, sticky="w", padx=15)
        ctk.CTkLabel(info_frame, text=f"GSTIN: {invoice.get('customer_gstin', '-')}", font=ctk.CTkFont(size=12)).grid(row=2, column=1, sticky="w", padx=15)
        ctk.CTkLabel(info_frame, text=f"Date: {invoice['date']}", font=ctk.CTkFont(size=12)).grid(row=3, column=1, sticky="w", padx=15, pady=(0, 10))
        
        items_label = ctk.CTkLabel(dialog, text="ITEMS", font=ctk.CTkFont(size=16, weight="bold"))
        items_label.grid(row=3, column=0, sticky="w", padx=20, pady=(20, 5))
        
        items_frame = ctk.CTkScrollableFrame(dialog, fg_color="white", height=200)
        items_frame.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 10))
        dialog.grid_rowconfigure(4, weight=1)
        
        headers = ["Description", "HSN/SAC", "Qty", "Rate", "Tax", "Total"]
        column_weights = [3, 1, 1, 1, 1, 1]
        for j, (h, weight) in enumerate(zip(headers, column_weights)):
            items_frame.grid_columnconfigure(j, weight=weight)
            ctk.CTkLabel(items_frame, text=h, font=ctk.CTkFont(size=12, weight="bold")).grid(
                row=0, column=j, padx=10, pady=5, sticky="w" if j < 2 else "e")
        
        for i, item in enumerate(invoice.get('items', [])):
            ctk.CTkLabel(items_frame, text=item.get('name', ''), font=ctk.CTkFont(size=12)).grid(row=i+1, column=0, padx=10, pady=3, sticky="w")
            ctk.CTkLabel(items_frame, text=item.get('hsn_sac', '-'), font=ctk.CTkFont(size=12)).grid(row=i+1, column=1, padx=10, pady=3, sticky="w")
            ctk.CTkLabel(items_frame, text=str(item.get('quantity', 0)), font=ctk.CTkFont(size=12)).grid(row=i+1, column=2, padx=10, pady=3, sticky="w")
            ctk.CTkLabel(items_frame, text=f"₹{item.get('rate', 0):.2f}", font=ctk.CTkFont(size=12)).grid(row=i+1, column=3, padx=10, pady=3, sticky="w")
            ctk.CTkLabel(items_frame, text=item.get('tax_type', 'CGST'), font=ctk.CTkFont(size=12)).grid(row=i+1, column=4, padx=10, pady=3, sticky="w")
            ctk.CTkLabel(items_frame, text=f"₹{item.get('total', 0):.2f}", font=ctk.CTkFont(size=12)).grid(row=i+1, column=5, padx=10, pady=3, sticky="w")
        
        totals_frame = ctk.CTkFrame(dialog, fg_color="white")
        totals_frame.grid(row=5, column=0, sticky="ew", padx=20, pady=10)
        totals_frame.grid_columnconfigure(0, weight=1)
        
        subtotal = invoice.get('subtotal', 0)
        cgst = invoice.get('cgst_total', 0)
        sgst = invoice.get('sgst_total', 0)
        igst = invoice.get('igst_total', 0)
        total = invoice.get('total_amount', 0)
        
        ctk.CTkLabel(totals_frame, text=f"Subtotal: ₹{subtotal:.2f}", font=ctk.CTkFont(size=13)).grid(row=0, column=0, sticky="e", padx=20, pady=2)
        ctk.CTkLabel(totals_frame, text=f"CGST: ₹{cgst:.2f}", font=ctk.CTkFont(size=13)).grid(row=1, column=0, sticky="e", padx=20, pady=2)
        ctk.CTkLabel(totals_frame, text=f"SGST: ₹{sgst:.2f}", font=ctk.CTkFont(size=13)).grid(row=2, column=0, sticky="e", padx=20, pady=2)
        ctk.CTkLabel(totals_frame, text=f"IGST: ₹{igst:.2f}", font=ctk.CTkFont(size=13)).grid(row=3, column=0, sticky="e", padx=20, pady=2)
        ctk.CTkLabel(totals_frame, text=f"GRAND TOTAL: ₹{total:.2f}", font=ctk.CTkFont(size=16, weight="bold")).grid(row=4, column=0, sticky="e", padx=20, pady=10)
        
        ctk.CTkButton(dialog, text="Close", command=dialog.destroy, height=35).grid(row=6, column=0, pady=20)
    
    def _open_path(self, path):
        """Open a file with the operating system's default application."""
        try:
            if sys.platform == "darwin":
                os.system(f'open "{path}"')
            elif sys.platform.startswith("win"):
                os.startfile(path)
            else:
                os.system(f'xdg-open "{path}"')
        except Exception:
            pass

    def download_invoice_pdf(self, invoice_id):
        """Generate and download PDF for invoice."""
        invoice = self.invoice_manager.get_invoice(invoice_id)
        if not invoice:
            messagebox.showerror("Error", "Invoice not found!")
            return
        
        company = self.company_manager.get_company_data() or {}
        invoice['company'] = company
        
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        invoices_folder = os.path.join(desktop, "Invoices")
        os.makedirs(invoices_folder, exist_ok=True)
        
        pdf_filename = f"Invoice_{invoice['invoice_number']}.pdf"
        pdf_path = os.path.join(invoices_folder, pdf_filename)
        
        try:
            generator = PDFInvoiceGenerator(invoice)
            success = generator.generate_pdf(pdf_path)
            
            if success:
                messagebox.showinfo("PDF Generated", f"Invoice PDF saved to:\n{pdf_path}")
                self._open_path(pdf_path)
            else:
                messagebox.showerror("Error", "Failed to generate PDF!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {e}")
    
    def delete_invoice_record(self, invoice_id):
        """Delete an invoice record."""
        invoice = self.invoice_manager.get_invoice(invoice_id)
        if not invoice:
            messagebox.showerror("Error", "Invoice not found!")
            return
        
        result = messagebox.askyesno("Delete Invoice", 
                                     f"Are you sure you want to delete invoice '{invoice['invoice_number']}'?")
        if result:
            res = self.invoice_manager.delete_invoice(invoice_id)
            if res.get('success'):
                messagebox.showinfo("Success", "Invoice deleted successfully!")
                self.show_invoices_list()
            else:
                messagebox.showerror("Error", res.get('error', 'Failed to delete invoice'))


def run_self_test():
    """Headless check used after packaging: DB + invoice + PDF."""
    import tempfile
    import shutil

    work_dir = tempfile.mkdtemp(prefix="gst-billing-self-test-")
    db_path = os.path.join(work_dir, "self_test.db")
    pdf_path = os.path.join(work_dir, "invoice.pdf")
    os.environ["GST_BILLING_DB_PATH"] = db_path

    try:
        initialize_database(db_path, verbose=False)

        customer_manager = CustomerManager()
        invoice_manager = InvoiceManager()

        result = customer_manager.add_customer({
            "name": "Self Test Customer",
            "gstin": "27AAAAA0000A1Z5",
            "address": "Test Address",
            "phone": "9999999999",
            "email": "test@example.com",
        })
        assert result.get("success"), result

        invoice_id = invoice_manager.create_invoice(
            customer_id=result["id"],
            items=[{
                "product_id": 0,
                "name": "Self Test Item",
                "product_code": "ST-1",
                "hsn_sac": "9983",
                "description": "Packaging check",
                "quantity": 2,
                "rate": 100,
                "discount": 0,
                "tax_type": "CGST + SGST",
                "cgst_rate": 6,
                "sgst_rate": 6,
                "igst_rate": 12,
                "subtotal": 200,
                "tax_amount": 24,
                "total": 224,
            }],
            date="2026-01-01",
        )
        assert invoice_id, "Invoice creation failed"

        invoice = invoice_manager.get_invoice(invoice_id)
        assert invoice["items"][0]["name"] == "Self Test Item"
        assert abs(invoice["total_amount"] - 224) < 0.01

        generator = PDFInvoiceGenerator(invoice)
        assert generator.generate_pdf(pdf_path), "PDF generation failed"
        assert os.path.getsize(pdf_path) > 1000

        print("SELF-TEST OK")
        print(f"  Database: {db_path}")
        print(f"  Invoice: {invoice['invoice_number']} total={invoice['total_amount']:.2f}")
        print(f"  PDF bytes: {os.path.getsize(pdf_path)}")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
        sys.exit(0)

    try:
        app = GSTBillingApp()
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)