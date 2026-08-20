from odoo import fields,api,models, _
from datetime import date
from datetime import time
from datetime import datetime
      
    
class Aset(models.Model):
    _inherit='asset.asset'  #asset.assets_form_view
    
    asset_number = fields.Char('Item Code/Reg', size=64)
    no_pol=fields.Char('Police Number')
    many_units=fields.Char('Number Of Units', default='1')
    item_type_id=fields.Many2one('item_type', string='Item Type')
    colour=fields.Char('Colour')
    machine_number=fields.Char('Number Machine')
    chassiss=fields.Char('Chassis Number')
    fill_in_the_slider=fields.Char('Slider')
    bpkb_no=fields.Char('BPKB No')
    year=fields.Char('Year')
    

class ItemType(models.Model): 
    _name='item_type'         
    
    name=fields.Char('Item Type')  
           
# class AsetCategory(models.Model):
#     _name='aset.category'
#     _rec_name='name'
#     
#     name=fields.Char('Nama Kategory')
 
#     category_id=fields.Many2one('aset.category', string='Category')
#     
#     calibration_history_ids=fields.One2many('aset.calibration_history', 'calibration_history_id')
#     
#     usage_history_ids=fields.One2many('aset.usage_history', 'usage_history_id')
#     
#     qr_code=fields.Binary(string='QR Code')
#     last_calibration_date=fields.Datetime('Tanggal Kalibrasi Terakhir')
#     next_calibration_date=fields.Datetime('Tanggal Kalibrasi Berikutnya')  
    
    
    