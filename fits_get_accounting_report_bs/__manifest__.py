# -*- coding: utf-8 -*-
{
    'name': "FITS Balance Sheet Report",

    'summary': """
        Custom Balance Sheet Report with Monthly Comparison""",

    'description': """
        Custom Balance Sheet Report with Monthly Comparison
        - Shows monthly comparison in view and XLSX report
        - Customizable date range
        - Export to Excel
    """,

    'author': "FITS",
    'website': "http://www.fits.co.id",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/10.0/odoo/addons/base/module/module_data.xml
    # for the full list
    'category': 'Accounting',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'report_xlsx', 'fits_get_accounting_report'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/templates.xml',
        'wizard/balance_sheet_view.xml',
        'report/report_balance_sheet.xml',
    ],
    'qweb': [
        'static/src/xml/fits_balance_sheet.xml',
    ],
}