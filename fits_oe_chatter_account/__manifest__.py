# -*- coding: utf-8 -*-
{
    'name': "fits_oe_chatter_account",

    'summary': """
        Addons for log message journal entries
    """,

    'description': """
        Addons for log message journal entries
    """,

    'author': "By FITS - Fujicon Priangan Perdana",
    'website': "http://www.fujicon-japan.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/10.0/odoo/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['account', 'base'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}