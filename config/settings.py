"""
Application settings and configuration constants.
This is a beginner-friendly, single-file configuration module.
"""
import os

# Application name
APP_NAME = "GST Billing Software"
VERSION = "1.0.0"

# Database settings
DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'gst_database.db')

# Company default information
DEFAULT_COMPANY_NAME = "My Company"
DEFAULT_GSTIN = ""
DEFAULT_ADDRESS = ""
DEFAULT_PHONE = ""
DEFAULT_EMAIL = ""

# Theme colors (modern blue and white)
PRIMARY_COLOR = "#2E86AB"
SECONDARY_COLOR = "#A23B72"
DARK_BG = "#1c1c1c"
LIGHT_BG = "#f5f5f5"
