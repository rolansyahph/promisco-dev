from odoo import models, fields, api, _

class HrContract(models.Model):
    _inherit = 'hr.contract'
    
    zona_id = fields.Many2one('contract.zona','Zona',ondelete='cascade')
    grade   = fields.Selection([
                        ('4','4'),
                        ('5','5'),
                        ('6','6'),
                        ('7','7'),
                        ('8','8'),
                        ('9','9'),
                        ('10','10'),
                        ('11','11')],
                        string="Grade")
    
    

class ContractZona(models.Model):
    _name = "contract.zona"

    name        = fields.Char("Name",required=True)
    index_dasar = fields.Float("Index Dasar",digits=(4,4))