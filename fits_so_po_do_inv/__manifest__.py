# -*- coding: utf-8 -*-
{
    "name": "Project Description in SO-PO-DO-Invoice",
    "version": "1.01",
    "author": "Fits! Team - by PT. Fujicon Priangan Perdana",
    "license": "",
    "category": "Project",
    "website": "http://fujicon-japan.com",
    "depends": ["sale","account","purchase","stock"],
    "data": [
             'views/sale_order_view.xml',
             'views/invoice_view.xml',
             'views/stock_picking_view.xml',
             'views/purchase_view.xml'  
             ],
    'installable': True,
    'auto_install': False,
}