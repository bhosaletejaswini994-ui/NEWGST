# GST Billing Software

A beginner-friendly GST Billing Software built with Python, CustomTkinter, and SQLite.

## 📋 Features

1. **Professional Dashboard** - Sidebar navigation with statistics cards
2. **Company Details** - Manage company name, GSTIN, address, phone, email, and logo
3. **Customer Management** - Add, search, and manage customers
4. **Product Management** - Add products with CGST/SGST/IGST tax rates
5. **GST Invoice Creation** - Automatic CGST, SGST, and IGST calculations
6. **PDF Invoice Generation** - Professional invoice PDFs using reportlab
7. **Save & View Invoices** - SQLite database for persistent storage
8. **Search & Manage** - Search invoices by number or customer name

## 🛠️ Technologies

- Python 3.12+
- CustomTkinter 6.0.0 (modern GUI)
- SQLite (database)
- Pillow (image handling)
- ReportLab (PDF generation)

## 📁 Project Structure

```
gst_billing_app/
├── main.py                    # Main application entry point
├── requirements.txt           # Python dependencies
├── run.sh                     # Shell script to run the app
├── build_macos_dmg.sh         # Builds the .app and DMG
├── README.md                  # This file
├── build/
│   └── make_icon.py           # Generates the macOS app icon
├── config/
│   └── settings.py            # Application settings
├── database/
│   ├── init_db.py             # Database initialization
│   ├── db_manager.py          # Database operations
│   └── gst_database.db        # SQLite database file (development)
├── logic/
│   ├── company.py             # Company management logic
│   ├── customer.py            # Customer management logic
│   ├── product.py             # Product management logic
│   └── invoice.py             # Invoice creation logic
├── pdf_generator.py           # PDF invoice generator
└── ui/
    └── __init__.py            # UI package
```

## 🚀 How to Run

### Option 1: macOS App (recommended)

Use the installer `dist/GST Billing.dmg`:

1. Double-click the DMG.
2. Drag **GST Billing** onto the **Applications** shortcut.
3. Open **GST Billing** from Applications.
4. If macOS blocks the first launch, right-click the app → **Open** → **Open**.

This build is for Apple Silicon Macs (arm64). Your data is stored outside the
app in `~/Library/Application Support/GST Billing/gst_database.db`, so updating
or reinstalling the app does not delete it. PDF invoices go to
`~/Desktop/Invoices`.

To rebuild the app and DMG after code changes:

```bash
cd "/Users/tejaswinibhosale/Portfolio Website/gst_billing_app"
./build_macos_dmg.sh
```

Output: `dist/GST Billing.app` and `dist/GST Billing.dmg`.

Quick packaged-app check (database, invoice totals, PDF engine):

```bash
"dist/GST Billing.app/Contents/MacOS/GST Billing" --self-test
```

### Windows

Download the Windows ZIP from the repository's **Releases** page, extract it,
and run `GST Billing.exe` from the extracted `GST Billing` folder. No Python
installation is required.

To run from source on Windows:

```bat
run.bat
```

or:

```bat
pip install -r requirements.txt
python main.py
```

Windows data locations:
- Database: `%APPDATA%\GST Billing\gst_database.db`
- PDF invoices: `%USERPROFILE%\Desktop\Invoices`

The Windows release is built automatically by GitHub Actions
(`.github/workflows/build-windows.yml`) whenever a tag ending in `-windows`
(such as `v1.0.0-windows`) is pushed.

Releases: https://github.com/bhosaletejaswini994-ui/NEWGST/releases

### Option 2: Terminal

```bash
cd "/Users/tejaswinibhosale/Portfolio Website/gst_billing_app"
python3 main.py
```

### Option 3: Shell Script (macOS)

Double-click `run.sh` or run:

```bash
chmod +x run.sh
./run.sh
```

### Option 4: Install Dependencies First

```bash
pip3 install customtkinter Pillow reportlab
python3 main.py
```

## 🎯 How to Use

### Step 1: Company Details
Click "Company Details" in the sidebar:
- Enter company name, GSTIN, address, phone, email
- Upload company logo (optional)
- Click "Save Company Details"

### Step 2: Add Products
Click "Products" in the sidebar:
- Enter product name, description, rate
- Select tax type: CGST/SGST (6%) or IGST (12%)
- Click "Save Product"

### Step 3: Add Customers
Click "Customers" in the sidebar:
- Enter customer name, GSTIN, address, phone, email
- Click "Save Customer"

### Step 4: Create Invoice
Click "Create Invoice" in the sidebar:
- Type the customer details (or leave the name blank for a cash sale)
- Enter invoice date
- Type each item's name, product code, HSN/SAC, quantity, rate, discount,
  GST type and CGST/SGST/IGST rates
- Click "Add Item to Invoice"
- Click "Save Invoice"

### Step 5: View Invoices
Click "View Invoices" in the sidebar:
- See all created invoices
- Search by invoice number or customer name

## 🎨 Interface Design

- **Theme**: Modern blue (#2E86AB) and white
- **Layout**: Blue sidebar on left, white content area on right
- **Navigation**: 6 buttons for different sections

## 📊 Database Schema

Tables:
- `company` - Company information
- `customers` - Customer details
- `products` - Product details with GST rates
- `invoices` - Invoice master records
- `invoice_items` - Items in each invoice

## 📄 Invoice Numbering

Format: `INV-YYYY-NNN` (e.g., INV-2024-001, INV-2024-002)

## 🔧 Requirements

- macOS with Python 3.12
- CustomTkinter
- Pillow
- ReportLab

Install with:
```bash
pip3 install -r requirements.txt
```

## 👨‍💻 Development

This is beginner-friendly code with clear comments and organized structure. Each module handles a specific concern:
- `config/settings.py` - Configuration constants
- `database/` - SQLite database operations
- `logic/` - Business logic for each entity
- `main.py` - GUI application with CustomTkinter
- `pdf_generator.py` - PDF report generation
