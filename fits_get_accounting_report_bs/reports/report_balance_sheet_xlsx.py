# -*- coding: utf-8 -*-

from openerp.addons.report_xlsx.report.report_xlsx import ReportXlsx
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

class FitsBalanceSheetXlsx(ReportXlsx):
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

        # Balance row format
        self.format_balance_row = workbook.add_format({
            'bold': True,
            'align': 'left',
            'bg_color': '#A9D08E',
            'border': 1
        })

        # Balance amount format
        self.format_balance_amount = workbook.add_format({
            'bold': True,
            'align': 'right',
            'bg_color': '#A9D08E',
            'border': 1,
            'num_format': '#,##0.00'
        })

    def _write_report_title(self, sheet, data):
        """Write report title"""
        company_name = self.env.user.company_id.name
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'Balance Sheet - ' + company_name, self.format_title)
        self.row_pos += 1

        # Add date range
        date_range = 'Period: ' + data['date_from'] + ' to ' + data['date_to']
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         date_range, self.format_header_center)
        self.row_pos += 1

        # Add accumulated balance info
        accumulated_info = 'Accumulated Balance: ' + ('Yes' if data['show_accumulated_balance'] else 'No')
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         accumulated_info, self.format_header_center)
        self.row_pos += 1

        # Add recent months info if applicable
        if data['show_recent_months_only']:
            recent_months_info = 'Showing: Last ' + str(data['recent_months_count']) + ' Months'
            sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                             recent_months_info, self.format_header_center)
            self.row_pos += 1

        # Add extra space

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

    def _write_asset_section(self, sheet, data):
        """Write asset section"""
        # Section header
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'ASSETS', self.format_section_header)
        self.row_pos += 1

        # Asset accounts
        for account in data['asset_accounts']:
            sheet.write(self.row_pos, 0, account['code'], self.format_left)
            sheet.write(self.row_pos, 1, account['name'], self.format_left)

            # Monthly balances
            col = 2
            for month in data['months']:
                balance = account['monthly_balances'].get(month, 0.0)
                sheet.write(self.row_pos, col, balance, self.format_amount)
                col += 1

            self.row_pos += 1

        # Asset total
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'Total Assets', self.format_total_row)

        # Monthly totals
        col = 2
        for month in data['months']:
            total = data['asset_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, total, self.format_amount_bold)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_liability_section(self, sheet, data):
        """Write liability section"""
        # Section header
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'LIABILITIES', self.format_section_header)
        self.row_pos += 1

        # Liability accounts
        for account in data['liability_accounts']:
            sheet.write(self.row_pos, 0, account['code'], self.format_left)
            sheet.write(self.row_pos, 1, account['name'], self.format_left)

            # Monthly balances
            col = 2
            for month in data['months']:
                balance = account['monthly_balances'].get(month, 0.0)
                sheet.write(self.row_pos, col, balance, self.format_amount)
                col += 1

            self.row_pos += 1

        # Liability total
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'Total Liabilities', self.format_total_row)

        # Monthly totals
        col = 2
        for month in data['months']:
            total = data['liability_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, total, self.format_amount_bold)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_equity_section(self, sheet, data):
        """Write equity section"""
        # Section header
        sheet.merge_range(self.row_pos, 0, self.row_pos, len(data['months']) + 1,
                         'EQUITY', self.format_section_header)
        self.row_pos += 1

        # Equity accounts
        for account in data['equity_accounts']:
            sheet.write(self.row_pos, 0, account['code'], self.format_left)
            sheet.write(self.row_pos, 1, account['name'], self.format_left)

            # Monthly balances
            col = 2
            for month in data['months']:
                balance = account['monthly_balances'].get(month, 0.0)
                sheet.write(self.row_pos, col, balance, self.format_amount)
                col += 1

            self.row_pos += 1

        # Equity total
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'Total Equity', self.format_total_row)

        # Monthly totals
        col = 2
        for month in data['months']:
            total = data['equity_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, total, self.format_amount_bold)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_profit_loss_section(self, sheet, data):
        """Write profit/loss section"""
        # Profit Loss row
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'PROFIT (LOSS) TO REPORT', self.format_profit_loss_row)

        # Monthly profit/loss
        col = 2
        for month in data['months']:
            profit_loss = data['profit_loss_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, profit_loss, self.format_profit_loss_amount)
            col += 1

        self.row_pos += 2  # Add extra space

    def _write_balance_section(self, sheet, data):
        """Write balance section"""
        # Balance row
        sheet.merge_range(self.row_pos, 0, self.row_pos, 1, 'BALANCE', self.format_balance_row)

        # Monthly balances
        col = 2
        for month in data['months']:
            balance = data['balance_totals'].get(month, 0.0)
            sheet.write(self.row_pos, col, balance, self.format_balance_amount)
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
            if data and data.get('ids') and data.get('model') == 'fits.balance.sheet':
                wizard_id = data['ids'][0]
                _logger.info("Trying to get wizard from data with ID: %s", wizard_id)
                objects = self.env['fits.balance.sheet'].browse(wizard_id)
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
        sheet = workbook.add_worksheet('Balance Sheet')

        # Freeze panes (rows and columns)
        sheet.freeze_panes(4, 2)

        # Set column width
        self._set_column_width(sheet, report_data)

        # Write report title
        self._write_report_title(sheet, report_data)

        # Write table header
        self._write_table_header(sheet, report_data)

        # Write asset section
        self._write_asset_section(sheet, report_data)

        # Write liability section
        self._write_liability_section(sheet, report_data)

        # Write equity section
        self._write_equity_section(sheet, report_data)

        # Write profit/loss section
        self._write_profit_loss_section(sheet, report_data)

        # Write balance section
        self._write_balance_section(sheet, report_data)


# Register the report with the correct name for Odoo 10
FitsBalanceSheetXlsx('report.fits_get_accounting_report_bs.balance_sheet_xlsx', 'fits.balance.sheet')
