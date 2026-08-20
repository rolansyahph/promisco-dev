# -*- coding: utf-8 -*-
from odoo import http

# class FitsOvertimeValidate(http.Controller):
#     @http.route('/fits_overtime_validate/fits_overtime_validate/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_overtime_validate/fits_overtime_validate/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_overtime_validate.listing', {
#             'root': '/fits_overtime_validate/fits_overtime_validate',
#             'objects': http.request.env['fits_overtime_validate.fits_overtime_validate'].search([]),
#         })

#     @http.route('/fits_overtime_validate/fits_overtime_validate/objects/<model("fits_overtime_validate.fits_overtime_validate"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_overtime_validate.object', {
#             'object': obj
#         })