# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from datetime import datetime, timedelta
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT
import requests

class Attendence(models.Model):
    _inherit = 'hr.attendance'
    
    
    
    location = fields.Char(string='Location')
    ip = fields.Char(string='IP')
    lat = fields.Char(string='Lat')
    long = fields.Char(string='Long') 
    
    
    @api.model
    def create(self, vals):
#         url = 'http://ip-api.com/json/'
#         r = requests.get(url)
#         js = r.json()
#         city = js['city']
#         regionname = js['regionName']
#         country = js['country']
#         address = city + ', ' + regionname + ', ' + country
#         ip = js['query']
#         lat = js['lat']
#         lon = js['lon']
#         vals['location'] = address
#         vals['ip'] = ip
#         vals['lat'] = lat
#         vals['long'] = lon
        
        # Dengan ipinfo.io
        
        url = 'http://ipinfo.io/json'
        r = requests.get(url)
        js = r.json()
        # city = js['city']
        regionname = js['region']
        country = js['country']
        # address = city + ', ' + regionname + ', ' + country
        address = regionname + ', ' + country
        ip = js['ip']
        latlong = js['loc']
        split_lat = latlong.split(",")
        vals['location'] = address
        vals['ip'] = ip
        vals['lat'] = split_lat[0]
        vals['long'] = split_lat[1]
        return super(Attendence, self).create(vals)
    
       
      
    
