# -*- coding: utf-8 -*-
from odoo import http

# class FitsSoPoDoInv(http.Controller):
#     @http.route('/fits_so_po_do_inv/fits_so_po_do_inv/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_so_po_do_inv/fits_so_po_do_inv/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_so_po_do_inv.listing', {
#             'root': '/fits_so_po_do_inv/fits_so_po_do_inv',
#             'objects': http.request.env['fits_so_po_do_inv.fits_so_po_do_inv'].search([]),
#         })

#     @http.route('/fits_so_po_do_inv/fits_so_po_do_inv/objects/<model("fits_so_po_do_inv.fits_so_po_do_inv"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_so_po_do_inv.object', {
#             'object': obj
#         })