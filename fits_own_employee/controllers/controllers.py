# -*- coding: utf-8 -*-
from odoo import http

# class FitsOwnEmployee(http.Controller):
#     @http.route('/fits_own_employee/fits_own_employee/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_own_employee/fits_own_employee/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_own_employee.listing', {
#             'root': '/fits_own_employee/fits_own_employee',
#             'objects': http.request.env['fits_own_employee.fits_own_employee'].search([]),
#         })

#     @http.route('/fits_own_employee/fits_own_employee/objects/<model("fits_own_employee.fits_own_employee"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_own_employee.object', {
#             'object': obj
#         })