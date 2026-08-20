# -*- coding: utf-8 -*-
from odoo import http

# class FitsImportAttandance(http.Controller):
#     @http.route('/fits_import_attandance/fits_import_attandance/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_import_attandance/fits_import_attandance/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_import_attandance.listing', {
#             'root': '/fits_import_attandance/fits_import_attandance',
#             'objects': http.request.env['fits_import_attandance.fits_import_attandance'].search([]),
#         })

#     @http.route('/fits_import_attandance/fits_import_attandance/objects/<model("fits_import_attandance.fits_import_attandance"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_import_attandance.object', {
#             'object': obj
#         })