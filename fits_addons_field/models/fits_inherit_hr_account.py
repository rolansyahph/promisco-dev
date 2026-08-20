# -*- coding: utf-8 -*-
from odoo import api, fields, models



class HREmployee(models.Model):
    _inherit = 'hr.employee'

    timesheet_cost_2 = fields.Float("Timesheet Cost")



class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    def _get_timesheet_cost(self, values):
        values = values if values is not None else {}
        if values.get('project_id') or self.project_id:
            # Kalau amount sudah di-set manual, jangan diutak-atik
            if values.get('amount'):
                return {}

            unit_amount = values.get('unit_amount', 0.0) or self.unit_amount
            user_id = values.get('user_id') or self.user_id.id or self._default_user()
            user = self.env['res.users'].browse([user_id])

            emp = self.env['hr.employee'].search([
                ('user_id', '=', user_id),
                ('company_id', '=', user.company_id.id)
            ], limit=1)

            if not emp:
                emp = self.env['hr.employee'].search([
                    ('user_id', '=', user_id),
                ], limit=1).sudo()

            cost = emp and emp.timesheet_cost_2 or 0.0

            uom = (emp or user).company_id.project_time_mode_id

            return {
                'amount': -unit_amount * cost,
                'product_uom_id': uom.id,
                'account_id': values.get('account_id') or self.account_id.id or emp.account_id.id,
            }
        return {}
