# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from datetime import datetime, timedelta
from odoo.exceptions import UserError, ValidationError

class HrExpenseSheetCode(models.Model):
    _inherit = 'hr.expense.sheet'
    
    
    @api.model
    def _kode_get(self):
        if not self.kode:
            return self.env['ir.sequence'].next_by_code('hr.expense.sheet')
    
    date_expense = fields.Datetime(string='Date', required=False, readonly=False, index=True, copy=False, default=fields.Datetime.now)
    project_id = fields.Many2one('project.project', string='Project', required=False)
    type = fields.Selection([
            ('Opr','Operational'),
            ('Mtr','Material'),
            ('Alat','Alat'),('task','Task')
           ],  string='Type', default='Opr') 
    initial = fields.Char(string="Initial", required=False)
    kode = fields.Char(string ='Kode', default= _kode_get)
    nid = fields.Char(string='NID', store=True, related='employee_id.nid', readonly=True)
    
    
    
    
    @api.onchange('date_expense','type','initial')
    def project_id_onchange(self):
        if self.type == 'task':
            self.name = self.name
        else :
            date_exp = False
            x = 'ER-'
            no = self.kode
            if self.date_expense:
                date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
                date_str = date_exp.strftime('%Y.%m.%d')
                self.name = date_str+'/'+ no +'/'+x
            if self.date_expense and self.type :
                date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
                date_str = date_exp.strftime('%Y.%m.%d')
                jenis = self.type
                self.name = date_str+'/'+ jenis +'/'+no+'/'+ x
            if self.date_expense and self.type and self.initial :
                date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
                date_str = date_exp.strftime('%Y.%m.%d')
                jenis = self.type
                self.name = date_str+'/'+ jenis +'/'+no+'/'+ x + self.initial
#             if self.date_expense and self.project_id :
#                 date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
#                 date_str = date_exp.strftime('%Y.%m.%d')
#                 code = self.project_id.code
#                 if code :
#                     self.name = date_str+'/'+ x +'/'+ code
#                 else :
#                     self.name = date_str+'/'+ x
#             if self.date_expense and self.project_id and self.type :
#                 date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
#                 date_str = date_exp.strftime('%Y.%m.%d')
#                 code = self.project_id.code
#                 jenis = self.type
#                 if code :
#                     self.name = date_str+'/'+x+'/'+code+'/'+jenis
#                 else :
#                     self.name = date_str+'/'+x+'/'+jenis

            if not self.date_expense and not self.type and not self.initial :
                self.name = no +'/' + x
            
        
    
    
    @api.one
    @api.constrains('expense_line_ids', 'employee_id')
    def _check_employee(self):
        if self.employee_id.manager == False :
            employee_ids = self.expense_line_ids.mapped('employee_id')
            if len(employee_ids) > 1 or (len(employee_ids) == 1 and employee_ids != self.employee_id):
                raise ValidationError(_('You cannot add expense lines of another employee.'))
            
    @api.one
    def check_consistency(self):
        for rec in self:
            expense_lines = rec.expense_line_ids
            if not expense_lines:
                continue
            if rec.employee_id.manager == False :
                if any(expense.employee_id != rec.employee_id for expense in expense_lines):
                    raise UserError(_("Expenses must belong to the same Employee."))
            if any(expense.payment_mode != expense_lines[0].payment_mode for expense in expense_lines):
                raise UserError(_("Expenses must have been paid by the same entity (Company or employee)"))
    
    
    
#     @api.multi
#     def approve_expense_sheets(self):
#         if self.name == 'New':
#             seq = self.env['ir.sequence'].next_by_code('hr.expense.sheet')
#             date_exp = datetime.strptime(self.date_expense, "%Y-%m-%d %H:%M:%S")
#             date_str = date_exp.strftime('%Y.%m.%d')
#             project = self.expense_line_ids.analytic_account_id.name
#             print '================date===========', project
#             self.name = date_str +"/"+ project +"/"+seq
#         res = super(HrExpenseSheetCode, self).approve_expense_sheets() 
#         return res

#     @api.model
#     def create(self, vals):
#         if vals.get('name', 'New') == 'New':
#             seq = self.env['ir.sequence'].next_by_code('hr.expense.sheet')
#             now = datetime.datetime.now()
#             date_now = now.strftime('%Y/%m/%d')
#             project = self.expense_line_ids.analytic_account_id.name
#             print '================date===========', project
#             vals['name'] = date_now +"/"+ project +"/"+seq or 'New'
#         result = super(HrExpenseSheetCode, self).create(vals)
#         return result