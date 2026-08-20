from odoo import api, fields, models

class hr_contracts_bpjs(models.Model):
    _name = 'hr.contract'
    _inherit = 'hr.contract'

    #field tunjangan bpjs
    tjgn_bpjs = fields.Float('BPJS Allowance', digits=(16, 2), help="Tunjangan BPJS")
    # field tunjangan asuransi
    asuransi = fields.Float('Assurance Allowance', digits=(16, 2), help="Tunjangan Asuransi")