from odoo import api, fields, models, _
import odoo.addons.decimal_precision as dp
from odoo.exceptions import UserError
from datetime import datetime, timedelta
from odoo.tools import float_is_zero, float_compare, DEFAULT_SERVER_DATETIME_FORMAT

    
class SaleOrder(models.Model):
    _inherit = 'sale.order'

    project_description= fields.Text('Project Description', required=True)
    
    
    @api.multi
    def _prepare_invoice(self):
        res = super(SaleOrder, self)._prepare_invoice()
        res.update({'project_description': self.project_description})
        return res
    
    
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    
    @api.multi
    def _action_procurement_create(self):
        res = super(SaleOrderLine, self)._action_procurement_create()
        for order in self :
            for picking in order.order_id.picking_ids:
                picking_obj = self.env['stock.picking'].browse(picking.ids)
                picking_obj.write({'project_description': order.order_id.project_description})
   
        return res
        
        