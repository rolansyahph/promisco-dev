# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions
from datetime import datetime, timedelta

class todotoday(models.Model):
    _name = 'todo.today'
    _inherit = ['mail.thread', 'ir.needaction_mixin']
    _description = "To do Today Report"
    _rec_name = 'date' 
    
    
    @api.model
    def _employee_get(self):
        ids = self.env['hr.employee'].search([('user_id', '=', self._uid)], limit=1)
        if ids:
            return ids
        

    
    employee_id = fields.Many2one('res.users','Employee',readonly = True, default=lambda self: self.env.user.id)
    date = fields.Date(string='Date', default=fields.Date.context_today, readonly=True)
    today_line_ids = fields.One2many('todo.today.line', 'todo_id', string="To do Today Line")
    timesheet_ids = fields.One2many('account.analytic.line', 'todo_id', string = "Timesheets")
    date_valid = fields.Date(string='Date')
    total_durasi = fields.Float(compute='_get_total_durasi', string=' Total Duration')
    employee = fields.Many2one('hr.employee', string="Employee", default=_employee_get)
    manager_id = fields.Many2one(string='Manager', store=True, related='employee.parent_id', readonly=True)
    coach_id = fields.Many2one(string='Coach', store=True, related='employee.coach_id', readonly=True)
    attendance = fields.Float(compute='_get_attendance', string="Attendance")
    att_state = fields.Selection(string="Attendance", compute='_get_status', selection=[('checked_out', "Checked out"), ('checked_in', "Checked in")])
    
    
#     @api.onchange('employee_id')
#     def onchange_employee_id(self):
#         if self.employee_id:
#             obj_employee = self.env['hr.employee'].search([('user_id', '=', self.employee_id.id)])
#             for x in obj_employee :
#                 self.manager_id = x.parent_id.id
#                 self.coach_id = x.coach_id.id
    
    
    @api.multi
    def _get_attendance(self):
        obj_sheet_day = self.env['hr_timesheet_sheet.sheet.day'].search([('sheet_id.employee_id','=',self.employee.id),
                                                ('name','=',self.date)])
        for att in obj_sheet_day :
            self.attendance = att.total_attendance

                
    @api.multi
    def _get_status(self):
        attendance = self.env['hr.attendance'].search([('employee_id', '=', self.employee.id), ('check_out', '=', False)], limit=1)
        if attendance:
            self.att_state = 'checked_in'
        else :
            self.att_state ='checked_out'

    
    @api.one
    @api.depends('today_line_ids.duration')
    def _get_total_durasi(self):
        for x in self:
            for line in x.today_line_ids :
                x.total_durasi += line.duration

    
    
    @api.onchange('date')
    def onchange_date(self):
        if self.date :
            todo_obj = self.env['todo.today'].search([('employee_id', '=', self.employee_id.id),
                                                     ('date', '=',self.date)])
        
            for d in todo_obj :
                if d.date == self.date:
                    return {'value':{'date_valid' : self.date},'warning':{'title':'Warning','message':"To do Today in today is created, You Can't create two To do Today in one Day "}}
    
    
    
    @api.constrains('date','date_valid')
    def _check_tgl(self):
        if self.date_valid :
            if self.date_valid == self.date:
                raise exceptions.ValidationError("To do Today in today is created, You Can't create two To do Today in one Day ")
                
    