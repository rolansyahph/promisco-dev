# -*- coding: utf-8 -*-
from odoo import http

# class FitsLocationAttendance(http.Controller):
#     @http.route('/fits_location_attendance/fits_location_attendance/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_location_attendance/fits_location_attendance/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_location_attendance.listing', {
#             'root': '/fits_location_attendance/fits_location_attendance',
#             'objects': http.request.env['fits_location_attendance.fits_location_attendance'].search([]),
#         })

#     @http.route('/fits_location_attendance/fits_location_attendance/objects/<model("fits_location_attendance.fits_location_attendance"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_location_attendance.object', {
#             'object': obj
#         })