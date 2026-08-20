from odoo import api, fields, models, _
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT,float_is_zero
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    project_description= fields.Text('Project Description', required=False)

    
    
    
    
    