# -*- coding: utf-8 -*-

import logging
from odoo import models, api

_logger = logging.getLogger(__name__)


class MassAnalytic(models.TransientModel):
    _name = 'asa.mass.analytic'
    _description = "Wizard - Analytic Overtime"

    @api.multi
    def analytic_update(self):
        analytic = self._context.get('active_ids')
        analytic_ids = self.env['account.analytic.line'].browse(analytic)
        for aa in analytic_ids:
            try:
                aa.write({'amount': aa.amount * -1})
            except:
                pass

