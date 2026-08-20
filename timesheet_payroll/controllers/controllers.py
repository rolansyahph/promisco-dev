# -*- coding: utf-8 -*-
from odoo import http

# class FitsTimesheetPayrollV12(http.Controller):
#     @http.route('/timesheet_payroll/timesheet_payroll/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/timesheet_payroll/timesheet_payroll/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('timesheet_payroll.listing', {
#             'root': '/timesheet_payroll/timesheet_payroll',
#             'objects': http.request.env['timesheet_payroll.timesheet_payroll'].search([]),
#         })

#     @http.route('/timesheet_payroll/timesheet_payroll/objects/<model("timesheet_payroll.timesheet_payroll"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('timesheet_payroll.object', {
#             'object': obj
#         })