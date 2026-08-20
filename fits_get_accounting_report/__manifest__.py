# -*- coding: utf-8 -*-
{
    'name': "fits_get_accounting_report",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/10.0/odoo/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.2',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr_expense', 'account', 'purchase', 'report'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'data/account_sequence_data.xml',
        'views/fits_expense_views.xml',
        'views/fits_account_views.xml',
        'views/fits_purchase_views.xml',
        'views/fits_invoice_views.xml',
        'views/fits_payment_views.xml',
        'views/assets.xml',
        'wizard/general_ledger_view.xml',
        'views/general_ledger_view.xml',
        'report/report_general_ledger.xml',
        'reports/report_general_ledger_xlsx.xml',
    ],
    'qweb': [
        'static/src/xml/fits_general_ledger.xml',
    ],
}