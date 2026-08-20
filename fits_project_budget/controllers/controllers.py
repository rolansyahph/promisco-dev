# -*- coding: utf-8 -*-
from odoo import http

# class FitsProjectBudget(http.Controller):
#     @http.route('/fits_project_budget/fits_project_budget/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fits_project_budget/fits_project_budget/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('fits_project_budget.listing', {
#             'root': '/fits_project_budget/fits_project_budget',
#             'objects': http.request.env['fits_project_budget.fits_project_budget'].search([]),
#         })

#     @http.route('/fits_project_budget/fits_project_budget/objects/<model("fits_project_budget.fits_project_budget"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fits_project_budget.object', {
#             'object': obj
#         })