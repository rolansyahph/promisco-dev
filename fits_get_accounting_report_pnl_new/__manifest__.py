# -*- coding: utf-8 -*-
{
    'name': "FITS Profit and Loss Report",

    'summary': """
        Custom Profit and Loss Report with Monthly Comparison""",

    'description': """
        Custom Profit and Loss Report with Monthly Comparison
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
        'wizard/profit_loss_view.xml',
        'reports/report_profit_loss.xml',
    ],
    'qweb': [
        'static/src/xml/fits_profit_loss_new.xml',
    ],
    'installable': True,
    'application': False,
}
