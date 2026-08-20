# -*- coding: utf-8 -*-
from odoo import http

# class FitsSequenceExpenses(http.Controller):
#     @http.route('/fits_sequence_expenses/fits_sequence_expenses/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_sequence_expenses/fits_sequence_expenses/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_sequence_expenses.listing', {
#             'root': '/fits_sequence_expenses/fits_sequence_expenses',
#             'objects': http.request.env['fits_sequence_expenses.fits_sequence_expenses'].search([]),
#         })

#     @http.route('/fits_sequence_expenses/fits_sequence_expenses/objects/<model("fits_sequence_expenses.fits_sequence_expenses"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_sequence_expenses.object', {
#             'object': obj
#         })