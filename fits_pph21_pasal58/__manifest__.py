# -*- coding: utf-8 -*-
{
    'name': "fits_pph21_pasal58",

    'summary': """
       Addons Pph21 Pasal 58
       """,

    'description': """
        Addons untuk perhitungan Pph21 Pasal 58
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['hr_payroll'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/payslip_kategori_ter_view.xml',
        'views/inherit_hr_payslip_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
