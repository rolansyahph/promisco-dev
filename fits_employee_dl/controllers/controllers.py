# -*- coding: utf-8 -*-
from odoo import http

# class FitsEmployeeDl(http.Controller):
#     @http.route('/fits_employee_dl/fits_employee_dl/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_employee_dl/fits_employee_dl/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_employee_dl.listing', {
#             'root': '/fits_employee_dl/fits_employee_dl',
#             'objects': http.request.env['fits_employee_dl.fits_employee_dl'].search([]),
#         })

#     @http.route('/fits_employee_dl/fits_employee_dl/objects/<model("fits_employee_dl.fits_employee_dl"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_employee_dl.object', {
#             'object': obj
#         })