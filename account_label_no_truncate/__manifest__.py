# -*- coding: utf-8 -*-
{
    'name': "Account Invoice Line Label - No Truncate",
    'summary': """
        Removes the 64-character truncation applied to the journal item Label
        when an invoice is validated""",
    'description': """
By default, Odoo builds the journal item (account.move.line) "Label" from the
invoice line description but cuts it to 64 characters
(see invoice_line_move_line_get() in account/models/account_invoice.py).

This module overrides that method so the full invoice line description
(first line only, same as core) is kept without the 64-character limit.
    """,
    'author': 'Fujicon',
    'category': 'Accounting & Finance',
    'version': '1.0',
    'depends': ['account'],
    'data': [],
}
