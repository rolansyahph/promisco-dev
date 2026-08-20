# -*- coding: utf-8 -*-
{
    'name': "Field BPJS & Asuransi",

    'summary': """
    1. Menambah field tunjangan BPJS
    2. Menambah field tunjangan asuransi
        """,

    'description': """
        Long description of module's purpose
    """,

    'author': "Fits! Team - by PT. Fujicon Priangan Perdana",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/12.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','hr_contract','hr','sale_timesheet','hr_payroll','fits_attdtime2payroll'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'views/hr_contracts_bpjs.xml',
        'views/fits_inherit_hr_account_views.xml',
        'views/fits_inherit_hr_payslip_potabsen_views.xml',
        'views/fits_inherit_report_potabsen_views.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
