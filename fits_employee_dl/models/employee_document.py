# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions

class EmployeeDocument(models.Model):
    _name = 'employee.document'
    _description = 'Employee Documents'


    name = fields.Char(string='Document Name', required=True, copy=False)
    description = fields.Text(string='Description', copy=False)
    employee_id = fields.Many2one('hr.employee', string='Employee', copy=False)
    document = fields.Binary(string='Document File')
