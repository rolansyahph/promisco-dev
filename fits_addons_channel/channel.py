from odoo import fields,api,models, _
from datetime import date
from datetime import time
from datetime import datetime
      
    
class ChannelGroup(models.Model):
    _inherit='mail.channel'
    _rec_name ='name'
    
    group_name = fields.Many2one('wa.group.todotoday' , string= "Group WA for Project" , 
                                 change_default=True,index=True, track_visibility='always')