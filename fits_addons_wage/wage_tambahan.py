from odoo import fields,api,models
      
    
class wage_tambahan(models.Model):
    _inherit='hr.contract'  #hr.contract_form_view
    
    #wage1 = fields.Float('Wage', digits=(16, 2), required=True, help="Gaji pokok employee")
    wage2 = fields.Float('Allowance', digits=(16, 2), required=True, help="Tunjangan employee")
    advantages = fields.Text('Advantages')