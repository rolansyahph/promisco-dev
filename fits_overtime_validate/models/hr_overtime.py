# -*- coding: utf-8 -*-

import time
from datetime import datetime, timedelta

from openerp import models, fields, api, exceptions, _
import openerp.addons.decimal_precision as dp
from openerp.exceptions import except_orm, Warning, RedirectWarning, ValidationError



class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    overtime_id = fields.Many2one('hr.overtime', 'Overtime Employee')
    

class HrOvertime(models.Model):
    _inherit = 'hr.overtime'
    
    analytic_account_id = fields.Many2one('account.analytic.account', string='Project Name', required=True)
    project_id = fields.Many2one('project.project', string='Project')
    task_id = fields.Many2one('project.task', string='Task')
    amount_ot = fields.Float('Amount', readonly=True)
    hari = fields.Char('Hari', compute='_compute_hari')
    att = fields.Float('Attendance', compute='_compute_att')
    tm_sheet = fields.Float('Timesheet', compute='_compute_att')
    todo = fields.Char(string="To do Today Status", compute='_compute_att')
    flag_status = fields.Selection(selection=[('read', 'Read'), ('update', 'Update')],
                                string='Status Update', readonly=True)
    status = fields.Char('Status', compute='_compute_status')
    
            
    
    @api.one
    @api.depends('date_from')
    def _compute_amount_update(self) :
        object_koef = self.env['ot.koefisien'].search([])
        
        if not object_koef :
            raise exceptions.ValidationError(("Koefisien overtime not found please setting first koefisien overtime "))
            
        if self.employee_id.timesheet_cost == 0.0 :
            raise exceptions.ValidationError(("Timesheet Cost %s not in settings or should not be 0 \nCheck Employee HR Settings") % (self.employee_id.name))
        
        if not self.employee_id.calendar_id :
            raise exceptions.ValidationError(("Working Time Employee %s is empty") % (self.employee_id.name))
        
        tgl_ot = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S")+ timedelta(hours=7)
        date_ot = tgl_ot.strftime('%Y-%m-%d')
        year_ot = tgl_ot.strftime('%Y')
        year = int(year_ot)
        calendar= self.env['resource.calendar.attendance'].search([('calendar_id','=',self.employee_id.calendar_id.id)])
        holiday_obj=self.env['hr.holidays.public.line'].search([('year_id.year','=', year)])
        tgl_holiday = []
        for h in holiday_obj :
            tgl_holiday.append(h.date)
            if date_ot in tgl_holiday :
                print '============holiday=========111111'
                obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hl')])
                durasi = self.number_of_hours
                cost = self.employee_id.timesheet_cost
                for k in obj_koef :
                    if durasi <= k.jam_1 :
                        amount = durasi * k.koef_1 * cost
                        self.amount_ot = amount
                        print '======amount1====', amount
                    elif durasi <= k.jam_2 :
                        selisih_ot = durasi - k.jam_1
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = selisih_ot * k.koef_2 * cost
                        tot_amount = amount1 + amount2
                        self.amount_ot = tot_amount
                        print '========amount2======', tot_amount
                    elif durasi <= k.jam_3 :
                        selisih_ot = durasi - (k.jam_1+k.jam_2)
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = k.jam_2 * k.koef_2 * cost
                        amount3 = selisih_ot * k.koef_3 * cost
                        tot_amount = amount1+amount2+amount3
                        self.amount_ot = tot_amount
                        print '========amount3======', tot_amount
                    elif durasi <= k.jam_4 :
                        selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = k.jam_2 * k.koef_2 * cost
                        amount3 = k.jam_3 * k.koef_3 * cost
                        amount4 = selisih_ot * k.koef_4 * cost
                        tot_amount = amount1+amount2+amount3+amount4
                        self.amount_ot = tot_amount
                        print '========amount4======', tot_amount
                    else :
                        tot_amount = 0
                        self.amount_ot = tot_amount
                        print '========amount5======', tot_amount
            else :
                day_calendar = []
                for day in calendar :
                    day_calendar.append(day.dayofweek)
                    hari_hari = list(set(day_calendar))
                    if self.hari in hari_hari :
                        print '============biasa========='
                        obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hb')])
                        durasi = self.number_of_hours
                        cost = self.employee_id.timesheet_cost
                        for k in obj_koef :
                            if durasi <= k.jam_1 :
                                amount = durasi * k.koef_1 * cost
                                self.amount_ot = amount
                                print '======amount1 biasa====', amount
                            elif durasi <= k.jam_2 :
                                selisih_ot = durasi - k.jam_1
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = selisih_ot * k.koef_2 * cost
                                tot_amount = amount1 + amount2
                                self.amount_ot = tot_amount
                                print '========amount2 biasa======', tot_amount
                            elif durasi <= k.jam_3 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = selisih_ot * k.koef_3 * cost
                                tot_amount = amount1+amount2+amount3
                                self.amount_ot = tot_amount
                                print '========amount3 biasa======', tot_amount
                            elif durasi <= k.jam_4 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = k.jam_3 * k.koef_3 * cost
                                amount4 = selisih_ot * k.koef_4 * cost
                                tot_amount = amount1+amount2+amount3+amount4
                                self.amount_ot = tot_amount
                                print '========amount4 biasa======', tot_amount
                            else :
                                tot_amount = 0
                                self.amount_ot = tot_amount
                                print '========amount5 biasa======', tot_amount
                    else :
                        print '============holiday=========2222=============='
                        obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hl')])
                        durasi = self.number_of_hours
                        cost = self.employee_id.timesheet_cost
                        for k in obj_koef :
                            if durasi <= k.jam_1 :
                                amount = durasi * k.koef_1 * cost
                                self.amount_ot = amount
                                print '======amount1====', amount
                            elif durasi <= k.jam_2 :
                                selisih_ot = durasi - k.jam_1
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = selisih_ot * k.koef_2 * cost
                                tot_amount = amount1 + amount2
                                self.amount_ot = tot_amount
                                print '========amount2======', tot_amount
                            elif durasi <= k.jam_3 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = selisih_ot * k.koef_3 * cost
                                tot_amount = amount1+amount2+amount3
                                self.amount_ot = tot_amount
                                print '========amount3======', tot_amount
                            elif durasi <= k.jam_4 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = k.jam_3 * k.koef_3 * cost
                                amount4 = selisih_ot * k.koef_4 * cost
                                tot_amount = amount1+amount2+amount3+amount4
                                self.amount_ot = tot_amount
                                print '========amount4======', tot_amount
                            else :
                                tot_amount = 0
                                self.amount_ot = tot_amount
                                print '========amount5======', tot_amount
                        
        amount_analytic = self.amount_ot * -1
        analytic_line = self.env['account.analytic.line']
        analytic_line.create({
                                'name':self.notes or '-',
                                'account_id': self.analytic_account_id.id,
                                'overtime_id': self.id,
                                'date': self.date_from,
                                'amount': amount_analytic,
                                'unit_amount': self.number_of_hours, 
                                'user_id' : self.user_id.id
                                })
        self.write({'flag_status':'read'})
        print '===================flag dar amount===============', self.flag_status, self.user_id.id
    
    
    @api.one
    @api.depends('flag_status')
    def _compute_status(self) :
        if self.flag_status :
            self.status = self.flag_status
            if self.status == 'update' :
                self._compute_amount_update()
            if self.status == 'read':
                return
    
    @api.onchange('analytic_account_id')
    def onchange_analytic(self):
        if self.analytic_account_id :
            pid = self.env['project.project'].search([('name','=', self.analytic_account_id.name)])
            self.project_id = pid.id
            self.task_id = False
        if not self.project_id :
            self.task_id = False
    
    
    
    @api.onchange('date_from')
    def onchange_start_date(self):
        date_ago = datetime.now() - timedelta(days=4)
        ago = date_ago.strftime('%Y-%m-%d')
        date_next = datetime.now() + timedelta(days=4)
        next_day = date_next.strftime('%Y-%m-%d')
        #if self.date_from :
            #if self.date_from < ago or self.date_from > next_day :
                #return {'value':{'date_from' : datetime.now()},'warning':{'title':'Peringatan','message':'Input lebih dari H-4 atau H+4 tidak diperbolehkan.Check kembali tanggal request.'}}
        
        if self.date_to and self.date_from:   
            date_start = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S")
            date_end = datetime.strptime(self.date_to, "%Y-%m-%d %H:%M:%S")
            diff_hours = date_end - date_start
            self.number_of_hours = (diff_hours.seconds / 3600.00) + (diff_hours.days * 24.00)
        else:
            self.number_of_hours = 0.0
            
            
    @api.one
    def _compute_att(self) :
        date_from_ot = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
        tgl_mulai_ot = date_from_ot.strftime('%Y-%m-%d')
        date_to_ot = datetime.strptime(self.date_to, "%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
        tgl_selesai_ot = date_to_ot.strftime('%Y-%m-%d')
        obj_sheet = self.env['hr_timesheet_sheet.sheet'].search([('employee_id','=',self.employee_id.id), ('date_from','<=',tgl_mulai_ot),
                                                                 ('date_to','>=',tgl_selesai_ot)])
    
        for sheet in obj_sheet :
            obj_timesheet = self.env['hr_timesheet_sheet.sheet.day'].search([('sheet_id','=',sheet.id),('name','=',tgl_mulai_ot)])
            for o in obj_timesheet:
                self.att = o.total_attendance
                self.tm_sheet = o.total_timesheet
                
        message_obj=self.env['mail.message'].search([('model','=', 'project.task'),('author_id.name','=',self.employee_id.user_id.name),
                                                     ('date','>=',tgl_mulai_ot)])
    
                
        #to_do = self.env['todo.today'].search([('employee','=', self.employee_id.id),('date','=', tgl_mulai_ot)])
        
        if message_obj :
            self.todo = 'Yes'
        else :
            self.todo = 'No'
       
            
    @api.one
    @api.depends('date_from')
    def _compute_hari(self) :
        date_ot = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
        hari_ot = date_ot.strftime('%A')
        if hari_ot == 'Monday':
            self.hari = '0'
        elif hari_ot == 'Tuesday':
            self.hari = '1'
        elif hari_ot == 'Wednesday':
            self.hari = '2'
        elif hari_ot == 'Thursday':
            self.hari = '3'
        elif hari_ot == 'Friday':
            self.hari = '4'
        elif hari_ot == 'Saturday':
            self.hari = '5'
        elif hari_ot == 'Sunday':
            self.hari = '6'    
        else :
            self.hari = 'uncategories'
            
    @api.one
    @api.depends('date_from')
    def _compute_amount(self) :
        object_koef = self.env['ot.koefisien'].search([])
        
        if not object_koef :
            raise exceptions.ValidationError(("Koefisien overtime not found please setting first koefisien overtime "))
            
        if self.employee_id.timesheet_cost == 0.0 :
            raise exceptions.ValidationError(("Timesheet Cost %s not in settings or should not be 0 \nCheck Employee HR Settings") % (self.employee_id.name))
        
        if not self.employee_id.calendar_id :
            raise exceptions.ValidationError(("Working Time Employee %s is empty") % (self.employee_id.name))
        
        tgl_ot = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S")+ timedelta(hours=7)
        date_ot = tgl_ot.strftime('%Y-%m-%d')
        year_ot = tgl_ot.strftime('%Y')
        year = int(year_ot)
        calendar= self.env['resource.calendar.attendance'].search([('calendar_id','=',self.employee_id.calendar_id.id)])
        holiday_obj=self.env['hr.holidays.public.line'].search([('year_id.year','=', year)])
        tgl_holiday = []
        for h in holiday_obj :
            tgl_holiday.append(h.date)
            if date_ot in tgl_holiday :
                print '============holiday========='
                obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hl')])
                durasi = self.number_of_hours
                cost = self.employee_id.timesheet_cost
                for k in obj_koef :
                    if durasi <= k.jam_1 :
                        amount = durasi * k.koef_1 * cost
                        self.amount_ot = amount
                        print '======amount1====', amount
                    elif durasi <= k.jam_2 :
                        selisih_ot = durasi - k.jam_1
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = selisih_ot * k.koef_2 * cost
                        tot_amount = amount1 + amount2
                        self.amount_ot = tot_amount
                        print '========amount2======', tot_amount
                    elif durasi <= k.jam_3 :
                        selisih_ot = durasi - (k.jam_1+k.jam_2)
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = k.jam_2 * k.koef_2 * cost
                        amount3 = selisih_ot * k.koef_3 * cost
                        tot_amount = amount1+amount2+amount3
                        self.amount_ot = tot_amount
                        print '========amount3======', tot_amount
                    elif durasi <= k.jam_4 :
                        selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                        amount1 = k.jam_1 * k.koef_1 * cost
                        amount2 = k.jam_2 * k.koef_2 * cost
                        amount3 = k.jam_3 * k.koef_3 * cost
                        amount4 = selisih_ot * k.koef_4 * cost
                        tot_amount = amount1+amount2+amount3+amount4
                        self.amount_ot = tot_amount
                        print '========amount4======', tot_amount
                    else :
                        tot_amount = 0
                        self.amount_ot = tot_amount
                        print '========amount5======', tot_amount
            else :
                day_calendar = []
                for day in calendar :
                    day_calendar.append(day.dayofweek)
                    hari_hari = list(set(day_calendar))
                    if self.hari in hari_hari :
                        print '============biasa========='
                        obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hb')])
                        durasi = self.number_of_hours
                        cost = self.employee_id.timesheet_cost
                        for k in obj_koef :
                            if durasi <= k.jam_1 :
                                amount = durasi * k.koef_1 * cost
                                self.amount_ot = amount
                                print '======amount1 biasa====', amount
                            elif durasi <= k.jam_2 :
                                selisih_ot = durasi - k.jam_1
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = selisih_ot * k.koef_2 * cost
                                tot_amount = amount1 + amount2
                                self.amount_ot = tot_amount
                                print '========amount2 biasa======', tot_amount
                            elif durasi <= k.jam_3 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = selisih_ot * k.koef_3 * cost
                                tot_amount = amount1+amount2+amount3
                                self.amount_ot = tot_amount
                                print '========amount3 biasa======', tot_amount
                            elif durasi <= k.jam_4 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = k.jam_3 * k.koef_3 * cost
                                amount4 = selisih_ot * k.koef_4 * cost
                                tot_amount = amount1+amount2+amount3+amount4
                                self.amount_ot = tot_amount
                                print '========amount4 biasa======', tot_amount
                            else :
                                tot_amount = 0
                                self.amount_ot = tot_amount
                                print '========amount5 biasa======', tot_amount
                    else :
                        print '============holiday========='
                        obj_koef = self.env['ot.koefisien'].search([('categ_ot','=','hl')])
                        durasi = self.number_of_hours
                        cost = self.employee_id.timesheet_cost
                        for k in obj_koef :
                            if durasi <= k.jam_1 :
                                amount = durasi * k.koef_1 * cost
                                self.amount_ot = amount
                                print '======amount1====', amount
                            elif durasi <= k.jam_2 :
                                selisih_ot = durasi - k.jam_1
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = selisih_ot * k.koef_2 * cost
                                tot_amount = amount1 + amount2
                                self.amount_ot = tot_amount
                                print '========amount2======', tot_amount
                            elif durasi <= k.jam_3 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = selisih_ot * k.koef_3 * cost
                                tot_amount = amount1+amount2+amount3
                                self.amount_ot = tot_amount
                                print '========amount3======', tot_amount
                            elif durasi <= k.jam_4 :
                                selisih_ot = durasi - (k.jam_1+k.jam_2+k.jam_3)
                                amount1 = k.jam_1 * k.koef_1 * cost
                                amount2 = k.jam_2 * k.koef_2 * cost
                                amount3 = k.jam_3 * k.koef_3 * cost
                                amount4 = selisih_ot * k.koef_4 * cost
                                tot_amount = amount1+amount2+amount3+amount4
                                self.amount_ot = tot_amount
                                print '========amount4======', tot_amount
                            else :
                                tot_amount = 0
                                self.amount_ot = tot_amount
                                print '========amount5======', tot_amount
                        
        amount_analytic = self.amount_ot * -1
        analytic_line = self.env['account.analytic.line']
        analytic_line.create({
                                'name':self.notes,
                                'account_id': self.analytic_account_id.id,
                                'overtime_id': self.id,
                                'date': self.date_from,
                                'amount': amount_analytic,
                                'unit_amount': self.number_of_hours,
             					'user_id' : self.user_id.id 
                                })


    @api.multi
    def create_analytic_account_line(self):
        analytic_line = self.env['account.analytic.line']
        analytic_line.create({
                                'name':self.notes,
                                'account_id': self.analytic_account_id.id,
                                'overtime_id': self.id,
                                'date': self.date_from,
                                'amount': (self.amount_lembur1+self.amount_lembur2) * -1,
                                'unit_amount': self.jumlah_lembur1+self.jumlah_lembur2,
                                'user_id' : self.user_id.id 
                                })


    @api.multi
    def hr_approval(self):
        self.write({'state':'approve_by_hr', 'approve_hr_manager_id': self.env.user.id, 'hr_approve_date': time.strftime('%Y-%m-%d')})
        #self._compute_amount()
        self.create_analytic_account_line()
        return True
    
    
    @api.multi
    def ot_refuse(self):
        obj_emp = self.env['hr.employee']
        ids2 = obj_emp.search([('user_id', '=', self._uid)], limit=1)
        manager = ids2 or False
        self.write({'state': 'refuse', 'manager_id':  manager and manager.id or False})
        analytic_line = self.env['account.analytic.line'].search([('overtime_id', '=', self.id)])
        for o in analytic_line :
            o.unlink()
        return True
    
    @api.multi
    def set_to_draft(self):
        self.write({
            'state': 'draft',
            'approve_date': False,
            'hr_approve_date': False,
            'approve_hr_manager_id': False,
            'approve_dept_manager_id' : False
        })
        analytic_line = self.env['account.analytic.line'].search([('overtime_id', '=', self.id)])
        for o in analytic_line :
            o.unlink()
        return True
    
    
class HrOvertimeMultiple(models.Model):
    _inherit = 'hr.overtime.multiple'
    
    analytic_account_id = fields.Many2one('account.analytic.account', string='Project Name', required=True)
    
    @api.onchange('date_from')
    def onchange_start_date(self):
        date_ago = datetime.now() - timedelta(days=4)
        ago = date_ago.strftime('%Y-%m-%d')
        date_next = datetime.now() + timedelta(days=4)
        next_day = date_next.strftime('%Y-%m-%d')
        if self.date_from :
            if self.date_from < ago or self.date_from > next_day :
                return {'value':{'date_from' : datetime.now()},'warning':{'title':'Peringatan','message':'Input lebih dari H-4 atau H+4 tidak diperbolehkan.Check kembali tanggal request.'}}
        
        if self.date_to and self.date_from:
            date_start = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S")
            date_end = datetime.strptime(self.date_to, "%Y-%m-%d %H:%M:%S")
            diff_hours = date_end - date_start
            self.number_of_hours = (diff_hours.seconds / 3600.00) + (diff_hours.days * 24.00)
        else:
            self.number_of_hours = 0.0