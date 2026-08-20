#-*- coding: utf-8 -*-
from odoo import api, fields, models, _
from datetime import datetime, timedelta, date

class LogFingerPrint(models.Model):
    _name = "log.attandance.finger"
    _description = "Log Attandance Finger Print"
    _order = 'tgl DESC'
    
   
    
    no_induk =  fields.Char("Employee Number")
    nama_karyawan =  fields.Many2one('hr.employee', string="Employee")
    nama_karyawan_char =  fields.Char(string="Employee Char")
    #hari = fields.Selection([('Sen', 'Senin'),('Sel', 'Selasa'), ('Rab', 'Rabu'), ('Kam', 'Kamis'),
                                       #('Jum', "Jum'at"), ('Sab', 'Sabtu'), ('Mg', 'Minggu')], string='Hari')
    tgl =  fields.Date("Date")
    #workday = fields.Selection([('K', 'Kerja'),('L', 'Libur')], string='Kerja/Libur')
    jam_masuk = fields.Char(string='Clock In')
    jam_keluar = fields.Char(string='Clock Out')
   
   
class Attendence(models.Model):
    _inherit = 'hr.attendance'
    
    tgl_att = fields.Date(string='date')




