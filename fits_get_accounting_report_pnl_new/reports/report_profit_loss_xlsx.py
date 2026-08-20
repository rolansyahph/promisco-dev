# -*- coding: utf-8 -*-

from odoo.addons.report_xlsx.report.report_xlsx import ReportXlsx
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)

DATE_DICT = {
    '%m/%d/%Y' : 'mm/dd/yyyy',
    '%Y/%m/%d' : 'yyyy/mm/dd',
    '%m/%d/%y' : 'mm/dd/yy',
    '%d/%m/%Y' : 'dd/mm/yyyy',
    '%d/%m/%y' : 'dd/mm/yy',
    '%d-%m-%Y' : 'dd-mm-yyyy',
    '%d-%m-%y' : 'dd-mm-yy',
    '%m-%d-%Y' : 'mm-dd-yyyy',
    '%m-%d-%y' : 'mm-dd-yy',
    '%Y-%m-%d' : 'yyyy-mm-dd',
    '%f/%e/%Y' : 'm/d/yyyy',
    '%f/%e/%y' : 'm/d/yy',
    '%e/%f/%Y' : 'd/m/yyyy',
    '%e/%f/%y' : 'd/m/yy',
    '%f-%e-%Y' : 'm-d-yyyy',
    '%f-%e-%y' : 'm-d-yy',
    '%e-%f-%Y' : 'd-m-yyyy',
    '%e-%f-%y' : 'd-m-yy'
}

class FitsProfitLossXlsx(ReportXlsx):
    def _define_formats(self, workbook):
        """Define formats for the report"""
        self.format_title = workbook.add_format({
            'bold': True,
            'align': 'center',
            'font_size': 14,
            'bg_color': '#F2F2F2',
            'border': 1
        })
        self.format_header = workbook.add_format({
            'bold': True,
            'align': 'center',
            'bg_color': '#D3D3D3',
            'border': 1,
            'text_wrap': True,
        })
        self.format_header_center = workbook.add_format({
            'bold': True,
            'align': 'center',
            'bg_color': '#D3D3D3',
            'border': 1
        })
        self.format_header_right = workbook.add_format({
            'bold': True,
            'align': 'right',
            'bg_color': '#D3D3D3',
            'border': 1
        })
        self.format_bold = workbook.add_format({
            'bold': True,
            'align': 'left',
            'border': 1
        })
        self.format_bold_center = workbook.add_format({
            'bold': True,
            'align': 'center',
            'border': 1
        })
        self.format_bold_right = workbook.add_format({
            'bold': True,
            'align': 'right',
            'border': 1,
            'num_format': '#,##0.00'
        })
        self.format_right = workbook.add_format({
            'align': 'right',
            'border': 1
        })
        self.format_left = workbook.add_format({
            'align': 'left',
            'border': 1
        })
        self.format_center = workbook.add_format({
            'align': 'center',
            'border': 1
        })
        self.format_amount = workbook.add_format({
            'align': 'right',
            'border': 1,
            'num_format': '#,##0.00'
        })
        self.format_amount_bold = workbook.add_format({
            'bold': True,
            'align': 'right',
            'border': 1,
            'num_format': '#,##0.00',
            'bg_color': '#D9E1F2'
        })

        # Section header formats
        self.format_section_header = workbook.add_format({
            'bold': True,
            'align': 'left',
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1
        })

        # Total row format
        self.format_total_row = workbook.add_format({
            'bold': True,
            'align': 'left',
            'bg_color': '#D9E1F2',
            'border': 1
        })

        # Profit Loss row format
        self.format_profit_loss_row = workbook.add_format({
            'bold': True,
            'align': 'left',
            'bg_color': '#FFD966',
            'border': 1
        })

        # Profit Loss amount format
        self.format_profit_loss_amount = workbook.add_format({
            'bold': True,
            'align': 'right',
            'bg_color': '#FFD966',
            'border': 1,
            'num_format': '#,##0.00'
        })

    def _write_report_title(self, sheet, data):
        """Write report title"""
        company_name = self.env.user.company_id.name
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'Profit and Loss - ' + company_name, self.format_title)
        self.row_pos += 1

        # Add date range
        date_range = 'Period: ' + data['date_from'] + ' to ' + data['date_to']
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         date_range, self.format_header_center)
        self.row_pos += 2  # Add extra space

    def _write_table_header(self, sheet, data):
        """Write table header"""
        # Header row
        sheet.write(self.row_pos, 0, 'Account Code', self.format_header)
        sheet.write(self.row_pos, 1, 'Account Name', self.format_header)

        # Month columns
        col = 2
        for month in data['months']:
            sheet.write(self.row_pos, col, month, self.format_header)
            col += 1

        self.row_pos += 1

    def _write_income_section(self, sheet, data):
        """Write income section"""
        # Section header
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'INCOME', self.format_section_header)
        self.row_pos += 1

        # Income accounts
        for account in data['income_accounts']:
            sheet.write(self.row_pos, 0, account['code'], self.format_left)
            sheet.write(self.row_pos, 1, account['name'], self.format_left)

            # Monthly balances
            col = 2
            for month in data['months']:
                balance = account['monthly_balances'].get(month, 0.0)
                sheet.write(self.row_pos, col, balance, self.format_amount)
                col += 1

            self.row_pos += 1

        # Income total
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'Total Income', self.format_total_row)

        # Monthly totals
        col = 2
        for month in data['months']:
            total = data['income_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, total, self.format_amount_bold)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_expense_section(self, sheet, data):
        """Write expense section"""
        # Section header
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'EXPENSES', self.format_section_header)
        self.row_pos += 1

        # Expense accounts
        for account in data['expense_accounts']:
            sheet.write(self.row_pos, 0, account['code'], self.format_left)
            sheet.write(self.row_pos, 1, account['name'], self.format_left)

            # Monthly balances
            col = 2
            for month in data['months']:
                balance = account['monthly_balances'].get(month, 0.0)
                sheet.write(self.row_pos, col, balance, self.format_amount)
                col += 1

            self.row_pos += 1

        # Expense total
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'Total Expenses', self.format_total_row)

        # Monthly totals
        col = 2
        for month in data['months']:
            total = data['expense_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, total, self.format_amount_bold)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_profit_loss_section(self, sheet, data):
        """Write profit/loss section"""
        # Profit Loss row
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'NET PROFIT (LOSS)', self.format_profit_loss_row)

        # Monthly profit/loss
        col = 2
        for month in data['months']:
            profit_loss = data['profit_loss_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, profit_loss, self.format_profit_loss_amount)
            col += 1

        self.row_pos += 1

    def _set_column_width(self, sheet, data):
        """Set column width"""
        sheet.set_column(0, 0, 15)  # Account Code
        sheet.set_column(1, 1, 40)  # Account Name

        # Month columns
        for i in range(len(data['months'])):
            sheet.set_column(2 + i, 2 + i, 15)

    def generate_xlsx_report(self, workbook, data, objects):
        """Generate XLSX report"""
        import logging
        _logger = logging.getLogger(__name__)

        self.row_pos = 0

        # Log data received
        _logger.info("Data received: %s", data)

        # Get wizard
        if not objects:
            _logger.error("No objects found for XLSX report")
            # Coba ambil wizard dari data jika objects kosong
            if data and data.get('ids') and data.get('model') == 'fits.profit.loss':
                wizard_id = data['ids'][0]
                _logger.info("Trying to get wizard from data with ID: %s", wizard_id)
                objects = self.env['fits.profit.loss'].browse(wizard_id)
                if not objects.exists():
                    _logger.error("Wizard with ID %s not found", wizard_id)
                    return
            else:
                _logger.error("No wizard ID found in data")
                return

        # Log wizard ID
        _logger.info("Generating XLSX report for wizard ID: %s", objects.id)

        # Get report data
        report_data = objects.get_report_values()

        # Define formats
        self._define_formats(workbook)

        # Create worksheet
        sheet = workbook.add_worksheet('Profit and Loss')

        # Freeze panes (rows and columns)
        sheet.freeze_panes(4, 2)

        # Set column width
        self._set_column_width(sheet, report_data)

        # Write report title
        self._write_report_title(sheet, report_data)

        # Write table header
        self._write_table_header(sheet, report_data)

        # Write income section
        self._write_income_section(sheet, report_data)

        # Write expense section
        self._write_expense_section(sheet, report_data)

        # Write profit/loss section
        self._write_profit_loss_section(sheet, report_data)


# Register the report
FitsProfitLossXlsx('report.fits_get_accounting_report_pnl_new.profit_loss_xlsx', 'fits.profit.loss')
