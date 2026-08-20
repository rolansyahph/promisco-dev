# -*- coding: utf-8 -*-
from odoo import api, fields, models



class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    # Field computed
    potongan_absensi = fields.Float(
        string='Potongan Absensi',
        compute='_compute_potongan_absensi',
        store=True
    )
    
    @api.depends('lambat_15', 'lambat_lebih_15', 'contract_id.wage2')
    def _compute_potongan_absensi(self):
        for slip in self:
            # Inisialisasi nilai default 0 jika field tidak terisi
            lambat_15 = slip.lambat_15 or 0
            lambat_lebih_15 = slip.lambat_lebih_15 or 0

            if slip.contract_id and slip.contract_id.wage2:
                # A = wage2 / 21
                A = slip.contract_id.wage2 / 21
                
                # B = lambat_15 * (A * 0.2)
                B = lambat_15 * (A * 0.2)
                
                # C = lambat_lebih_15 * A
                C = lambat_lebih_15 * A
                
                # D = B + C
                slip.potongan_absensi = B + C
            else:
                slip.potongan_absensi = 0.0




