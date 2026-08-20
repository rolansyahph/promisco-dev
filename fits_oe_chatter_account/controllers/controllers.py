# -*- coding: utf-8 -*-
from odoo import http

# class FitsOeChatterAccount(http.Controller):
#     @http.route('/fits_oe_chatter_account/fits_oe_chatter_account/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_oe_chatter_account/fits_oe_chatter_account/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_oe_chatter_account.listing', {
#             'root': '/fits_oe_chatter_account/fits_oe_chatter_account',
#             'objects': http.request.env['fits_oe_chatter_account.fits_oe_chatter_account'].search([]),
#         })

#     @http.route('/fits_oe_chatter_account/fits_oe_chatter_account/objects/<model("fits_oe_chatter_account.fits_oe_chatter_account"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_oe_chatter_account.object', {
#             'object': obj
#         })