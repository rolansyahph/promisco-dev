# -*- coding: utf-8 -*-

from odoo import api, fields, models, _

class HrExpenseSheet(models.Model):
    _inherit = "hr.expense.sheet"
    
    journal_id = fields.Many2one('account.journal', string='Expense Journal', states={'done': [('readonly', True)], 'post': [('readonly', True)]},
        default=lambda self: self.env['ir.model.data'].xmlid_to_object('hr_expense.hr_expense_account_journal') or self.env['account.journal'].search([('type', '=', 'purchase'),
                                                                                                                                                       ('company_id', '=', self.env.user.company_id.id)], limit=1),
        help="The journal used when the expense is done.")

class HrExpense(models.Model):
    _inherit = "hr.expense"
    
    @api.depends('advance_expense_id', 'advance_expense_id.total_amount')
    def _compute_advance_expense_id(self):
        for rec in self:
            amount = 0.0
            amount = rec.advance_expense_id.total_amount
            rec.advance_amount = amount
    
    advance_expense_id = fields.Many2one(
        'advance.expense.line', 
        string='Expense Advance', 
        copy=False
    )
    advance_amount = fields.Float(
        string='Advance Amount', 
        compute='_compute_advance_expense_id', 
        store=True
    )
    advance_currency_id = fields.Many2one(
        'res.currency', 
        string='Expense Advance Currency', 
        related='advance_expense_id.currency_id',
        store=True,
    )
    
    @api.multi
    def submit_expenses(self): # Override Odoo method.
        result = super(HrExpense, self).submit_expenses()
        for rec in self:
            if rec.advance_expense_id:
                rec.advance_expense_id.reambursment = True
        return result
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
