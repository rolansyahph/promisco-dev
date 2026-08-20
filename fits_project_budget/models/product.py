from odoo import models, fields, api

class Product(models.Model):
    _inherit = 'product.template'
    
    external_manpower = fields.Boolean('External Manpower')