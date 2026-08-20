# -*- coding: utf-8 -*-

import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class MassAnalyticCost2(models.TransientModel):
    _name = 'asa.mass.analytic.cost2'
    _description = "Wizard - Update Analytic Amount by Timesheet Cost 2"

    @api.multi
    def analytic_update_cost2(self):
        active_ids = self._context.get('active_ids') or []
        lines = self.env['account.analytic.line'].browse(active_ids).exists()
        if not lines:
            return {'type': 'ir.actions.act_window_close'}

        employees = self.env['hr.employee']
        cost_by_user_id = {}

        for user in lines.mapped('user_id'):
            if not user:
                continue

            emp = employees.search([
                ('user_id', '=', user.id),
                ('company_id', '=', user.company_id.id),
            ], limit=1)
            if not emp:
                emp = employees.search([('user_id', '=', user.id)], limit=1).sudo()

            cost_by_user_id[user.id] = emp.timesheet_cost_2 if emp else 0.0

        for line in lines:
            try:
                user = line.user_id
                if not user:
                    continue

                unit_amount = line.unit_amount or 0.0
                cost = cost_by_user_id.get(user.id, 0.0) or 0.0
                line.write({'amount': -unit_amount * cost})
            except Exception:
                _logger.exception(
                    "Failed updating amount by timesheet_cost_2 for line id=%s",
                    line.id,
                )

        return {'type': 'ir.actions.act_window_close'}
