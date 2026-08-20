# -*- coding: utf-8 -*-
from odoo import http

# class Fieldbpjs(http.Controller):
#     @http.route('/fits_addons_field/fits_addons_field/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_addons_field/fits_addons_field/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_addons_field.listing', {
#             'root': '/fits_addons_field/fits_addons_field',
#             'objects': http.request.env['fits_addons_field.fits_addons_field'].search([]),
#         })

#     @http.route('/fits_addons_field/fits_addons_field/objects/<model("fits_addons_field.fits_addons_field"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_addons_field.object', {
#             'object': obj
#         })