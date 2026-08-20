# -*- coding: utf-8 -*-

import time
from odoo import api, models, _
from odoo.exceptions import UserError


class FitsReportBalanceSheet(models.AbstractModel):
    _name = 'report.fits_get_accounting_report_bs.balance_sheet_report'
    _description = 'Balance Sheet Report'
    _inherit = 'report.abstract_report'
    _template = 'fits_get_accounting_report_bs.balance_sheet_report'

    @api.model
    def render_html(self, docids, data=None):
        if not data:
            data = {}

        # Get data from JavaScript or direct data
        js_data = data.get('js_data', {})
        source_data = js_data if js_data else data

        # Prepare document arguments
        docargs = {
            'data': source_data,
            'months': source_data.get('months', []),
            'asset_accounts': source_data.get('asset_accounts', []),
            'liability_accounts': source_data.get('liability_accounts', []),
            'equity_accounts': source_data.get('equity_accounts', []),
            'asset_totals': source_data.get('asset_totals', {}),
            'liability_totals': source_data.get('liability_totals', {}),
            'equity_totals': source_data.get('equity_totals', {}),
            'asset_total': source_data.get('asset_total', 0.0),
            'liability_total': source_data.get('liability_total', 0.0),
            'equity_total': source_data.get('equity_total', 0.0),
            'balance_totals': source_data.get('balance_totals', {}),
            'balance_total': source_data.get('balance_total', 0.0),
            'company': self.env.user.company_id,
        }

        # Render report
        return self.env['report'].render('fits_get_accounting_report_bs.balance_sheet_report', docargs)
