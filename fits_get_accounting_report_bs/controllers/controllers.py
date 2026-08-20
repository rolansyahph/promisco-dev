# -*- coding: utf-8 -*-
from odoo import http

# class FitsGetAccountingReportBs(http.Controller):
#     @http.route('/fits_get_accounting_report_bs/fits_get_accounting_report_bs/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_get_accounting_report_bs/fits_get_accounting_report_bs/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_get_accounting_report_bs.listing', {
#             'root': '/fits_get_accounting_report_bs/fits_get_accounting_report_bs',
#             'objects': http.request.env['fits_get_accounting_report_bs.fits_get_accounting_report_bs'].search([]),
#         })

#     @http.route('/fits_get_accounting_report_bs/fits_get_accounting_report_bs/objects/<model("fits_get_accounting_report_bs.fits_get_accounting_report_bs"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_get_accounting_report_bs.object', {
#             'object': obj
#         })