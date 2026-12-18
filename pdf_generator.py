"""
PDF Invoice Generator - Create professional invoice PDFs.
Using reportlab library for PDF generation.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm, inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph, Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class PDFInvoiceGenerator:
    """Generate professional invoice PDFs."""
    
    def __init__(self, invoice_data):
        """
        Initialize with invoice data.
        
        Args:
            invoice_data: Dictionary containing all invoice information
        """
        self.invoice = invoice_data
        
        # Get company info
        company = self.invoice.get('company', {})
        self.company_name = company.get('name', '')
        self.company_gstin = company.get('gstin', '')
        self.company_address = company.get('address', '')
        self.company_phone = company.get('phone', '')
        self.company_email = company.get('email', '')
        self.company_logo = company.get('logo', None)
        
        # Create styles
        self.styles = getSampleStyleSheet()
        
        # Custom styles for invoice
        self.title_style = ParagraphStyle(
            'InvoiceTitle',
            fontName='Helvetica-Bold',
            fontSize=24,
            spaceAfter=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2E86AB')
        )
        
        self.subtitle_style = ParagraphStyle(
            'Subtitle',
            fontName='Helvetica',
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#666666')
        )
        
        self.header_style = ParagraphStyle(
            'Header',
            fontName='Helvetica-Bold',
            fontSize=12,
            textColor=colors.white
        )
        
        self.normal_style = ParagraphStyle(
            'Normal',
            fontName='Helvetica',
            fontSize=10,
            leading=14
        )
        
        self.bold_style = ParagraphStyle(
            'Bold',
            fontName='Helvetica-Bold',
            fontSize=10,
            leading=14
        )
        
        self.right_style = ParagraphStyle(
            'Right',
            fontName='Helvetica',
            fontSize=10,
            alignment=TA_RIGHT
        )
        
        self.total_style = ParagraphStyle(
            'Total',
            fontName='Helvetica-Bold',
            fontSize=12,
            alignment=TA_RIGHT
        )
    
    def generate_pdf(self, output_path):
        """
        Generate PDF invoice.
        
        Args:
            output_path: Full path where PDF should be saved
        
        Returns:
            True on success, False on failure
        """
        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                    rightMargin=2*cm, leftMargin=2*cm,
                                    topMargin=2*cm, bottomMargin=2*cm)
            elements = []
            
            # Add Invoice Header
            self._add_invoice_header(elements)
            elements.append(Spacer(1, 20))
            
            # Add Company Details and Customer Info side by side
            self._add_company_customer_info(elements)
            elements.append(Spacer(1, 20))
            
            # Add Invoice Details Table
            self._add_invoice_details_table(elements)
            elements.append(Spacer(1, 20))
            
            # Add Totals Section
            self._add_totals_section(elements)
            elements.append(Spacer(1, 20))
            
            # Add Notes
            if self.invoice.get('notes'):
                self._add_notes(elements)
                elements.append(Spacer(1, 15))
            
            # Add footer
            self._add_footer(elements)
            
            # Build PDF
            doc.build(elements)
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _add_invoice_header(self, elements):
        """Add invoice header with title and invoice number."""
        # Company Name
        if self.company_name:
            text = f"<b>{self.company_name}</b>"
            if self.company_gstin:
                text += f"<br/>GSTIN: {self.company_gstin}"
            elements.append(Paragraph(text, self.title_style))
        
        if self.company_address:
            elements.append(Paragraph(self.company_address, self.subtitle_style))
        
        elements.append(Spacer(1, 10))
        
        # Invoice Title and Number
        header_data = [
            [Paragraph("TAX INVOICE", ParagraphStyle(
                'InvoiceDocTitle',
                fontName='Helvetica-Bold',
                fontSize=18,
                alignment=TA_CENTER,
                textColor=colors.white
            )), ""]
        ]
        
        header_table = Table(header_data, colWidths=[8*cm, 8*cm])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#2E86AB')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ]))
        elements.append(header_table)
        elements.append(Spacer(1, 10))
        
        # Invoice No and Date row
        info_data = [
            [f"<b>Invoice No:</b> {self.invoice.get('invoice_number', 'N/A')}", 
             f"<b>Date:</b> {self.invoice.get('date', '')}"],
            [f"<b>Payment Status:</b> {self.invoice.get('payment_status', 'Unpaid')}", ""]
        ]
        
        info_table = Table(info_data, colWidths=[8*cm, 8*cm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LINEBELOW', (0, -1), (-1, -1), 1, colors.HexColor('#e0e0e0')),
        ]))
        elements.append(info_table)
    
    def _add_company_customer_info(self, elements):
        """Add company and customer information side by side."""
        # Company (From) section
        company_data = [
            [Paragraph("FROM", ParagraphStyle(
                'FromHeader',
                fontName='Helvetica-Bold',
                fontSize=10,
                textColor=colors.HexColor('#2E86AB')
            ))],
            [self.company_name or 'My Company'],
            [f"GSTIN: {self.company_gstin}" if self.company_gstin else 'GSTIN: Not Provided'],
            [self.company_address or 'Address Not Provided'],
            [f"Phone: {self.company_phone}" if self.company_phone else 'Phone: Not Provided'],
            [f"Email: {self.company_email}" if self.company_email else 'Email: Not Provided'],
        ]
        
        company_table = Table(company_data, colWidths=[8*cm])
        company_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        # Customer (To) section
        customer_name = self.invoice.get('customer_name', 'Cash Customer')
        customer_gstin = self.invoice.get('customer_gstin', '-')
        customer_address = self.invoice.get('customer_address', '-')
        customer_phone = self.invoice.get('customer_phone', '-')
        customer_email = self.invoice.get('customer_email', '-')
        
        customer_data = [
            [Paragraph("TO", ParagraphStyle(
                'ToHeader',
                fontName='Helvetica-Bold',
                fontSize=10,
                textColor=colors.HexColor('#2E86AB')
            ))],
            [customer_name],
            [f"GSTIN: {customer_gstin}"],
            [customer_address],
            [f"Phone: {customer_phone}"],
            [f"Email: {customer_email}"],
        ]
        
        customer_table = Table(customer_data, colWidths=[8*cm])
        customer_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        # Combine side by side
        combined = Table([[company_table, customer_table]], colWidths=[9*cm, 9*cm])
        combined.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))
        elements.append(combined)
    
    def _add_invoice_details_table(self, elements):
        """Add invoice items table."""
        items = self.invoice.get('items', [])
        
        if not items:
            elements.append(Paragraph("No items in invoice.", self.normal_style))
            return
        
        # Table header
        header_data = [
            ['Description', 'HSN/SAC', 'Qty', 'Rate (Rs.)', 'Discount', 'Tax Type', 'Amount', 'Total']
        ]

        # Style for wrapping long product names inside the table
        item_style = ParagraphStyle(
            'ItemDescription',
            fontName='Helvetica',
            fontSize=8,
            leading=10,
        )

        # Data rows
        for item in items:
            name = item.get('name', '') or '-'
            code = item.get('product_code', '')
            if code:
                name = f"{name} ({code})"

            header_data.append([
                Paragraph(name, item_style),
                item.get('hsn_sac', '-') or '-',
                f"{item.get('quantity', 0):g}",
                f"{item.get('rate', 0):.2f}",
                f"{item.get('discount', 0):.2f}",
                item.get('tax_type', 'CGST'),
                f"{item.get('subtotal', 0):.2f}",
                f"{item.get('total', 0):.2f}"
            ])

        invoice_table = Table(header_data, colWidths=[
            4.6*cm, 1.6*cm, 0.9*cm, 1.7*cm, 1.6*cm, 2.0*cm, 1.8*cm, 1.8*cm
        ])
        invoice_table.hAlign = 'CENTER'
        
        # Style
        style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ('ALIGN', (0, 1), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ]
        invoice_table.setStyle(TableStyle(style_commands))
        elements.append(invoice_table)
    
    def _add_totals_section(self, elements):
        """Add totals section."""
        subtotal = self.invoice.get('subtotal', 0)
        cgst_total = self.invoice.get('cgst_total', 0)
        sgst_total = self.invoice.get('sgst_total', 0)
        igst_total = self.invoice.get('igst_total', 0)
        total = self.invoice.get('total_amount', 0)
        
        totals_data = [
            ['Subtotal', f'Rs. {subtotal:,.2f}'],
            ['CGST', f'Rs. {cgst_total:,.2f}'],
            ['SGST', f'Rs. {sgst_total:,.2f}'],
            ['IGST', f'Rs. {igst_total:,.2f}'],
            ['Grand Total', f'Rs. {total:,.2f}'],
        ]
        
        totals_table = Table(totals_data, colWidths=[5*cm, 4*cm])
        totals_table.hAlign = 'RIGHT'
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.HexColor('#2E86AB')),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0f0f0')),
        ]))
        elements.append(totals_table)
        
        # Amount in words
        words = self._number_to_words(int(total))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(f"<b>Amount in Words:</b> {words}", self.normal_style))
    
    def _add_notes(self, elements):
        """Add notes section."""
        notes_data = [
            [Paragraph("Notes", ParagraphStyle(
                'NotesHeader',
                fontName='Helvetica-Bold',
                fontSize=10,
                textColor=colors.HexColor('#2E86AB')
            ))],
            [self.invoice.get('notes', '')]
        ]
        
        notes_table = Table(notes_data, colWidths=[17*cm])
        notes_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#2E86AB')),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e8f4fd')),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ]))
        elements.append(notes_table)
    
    def _add_footer(self, elements):
        """Add footer."""
        elements.append(Spacer(1, 30))
        footer_text = "Thank you for your business! | This is a computer-generated invoice."
        footer_style = ParagraphStyle(
            'Footer',
            fontName='Helvetica-Oblique',
            fontSize=9,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#888888')
        )
        elements.append(Paragraph(footer_text, footer_style))
    
    def _number_to_words(self, number):
        """Convert number to words (Indian numbering system)."""
        ones = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine']
        teens = ['Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 
                 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen']
        tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 
                'Seventy', 'Eighty', 'Ninety']
        
        if number == 0:
            return 'Zero Rupees Only'
        
        def convert_hundreds(n):
            if n == 0:
                return ''
            elif n < 10:
                return ones[n]
            elif n < 20:
                return teens[n - 10]
            elif n < 100:
                ten = tens[n // 10]
                one = ones[n % 10] if n % 10 != 0 else ''
                return f"{ten} {one}".strip()
            else:
                hundred = ones[n // 100]
                rest = convert_hundreds(n % 100)
                if rest:
                    return f"{hundred} Hundred {rest}"
                return f"{hundred} Hundred"
        
        crore = number // 10000000
        lakh = (number % 10000000) // 100000
        thousand = (number % 100000) // 1000
        remainder = number % 1000
        
        parts = []
        
        if crore:
            parts.append(f"{convert_hundreds(crore)} Crore")
        if lakh:
            parts.append(f"{convert_hundreds(lakh)} Lakh")
        if thousand:
            parts.append(f"{convert_hundreds(thousand)} Thousand")
        if remainder:
            parts.append(f"{convert_hundreds(remainder)}")
        
        result = " and ".join(parts)
        return f"{result} Rupees Only"
