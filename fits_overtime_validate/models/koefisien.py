from odoo import models, fields, api
from datetime import datetime, timedelta

class Koefisien(models.Model):
    _name = 'ot.koefisien'
    _description = "Koefisien Overtime"
    _rec_name = 'categ_ot'
    
    
    categ_ot = fields.Selection([
        ('hb', 'Work Day'),('hl', 'Holiday')
        ], string='Category Overtime', required = True)
    jam_1 = fields.Float('Hours 1')
    koef_1 = fields.Float('Koefisien 1')
    jam_2 = fields.Float('Hours 2')
    koef_2 = fields.Float('Koefisien 2')
    jam_3 = fields.Float('Hours 3')
    koef_3 = fields.Float('Koefisien 3')
    jam_4 = fields.Float('Hours 4')
    koef_4 = fields.Float('Koefisien 4')
    
    
#     koefisien_line_ids = fields.One2many('ot.koefisien.line', 'koefisien_id', string="Koefisien Overtime Line")
    
    
    
    
# class KoefisienLine(models.Model):
#     _name = 'ot.koefisien.line'
#     _description = "Koefisien Overtime Line"
#     
#     koefisien_id = fields.Many2one('ot.koefisien', ondelete='cascade', string="Koefisien Overtime", required=True)
#     start_jam = fields.Integer('Start Hours')
#     finish_jam = fields.Integer('Finish Hours')
#     durasi_jam = fields.Integer('Duration', readonly = False)
#     koef = fields.Integer('Koefisien')
#     
#     @api.onchange('start_jam')
#     def onchange_start_jam(self):        
#         if self.finish_jam and self.start_jam :   
#             self.durasi_jam = self.finish_jam - self.start_jam
#         else:
#             self.durasi_jam = 0
#             
#     @api.onchange('finish_jam')
#     def onchange_finish_jam(self):
#         if self.finish_jam and self.start_jam :   
#             self.durasi_jam = self.finish_jam - self.start_jam
#         else:
#             self.durasi_jam = 0
            
            
    