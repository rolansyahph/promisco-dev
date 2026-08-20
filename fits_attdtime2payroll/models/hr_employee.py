# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from random import choice
from string import digits
from datetime import datetime, timedelta
from odoo import models, fields, api, exceptions, _, SUPERUSER_ID


class HrEmployee(models.Model):
    _inherit = "hr.employee"
    _description = "Employee"

   
    @api.multi
    def attendance_manual_site(self, next_action, entered_pin=None):
        print '=======bismillah manual site========='
        self.ensure_one()
        if self.env['res.users'].browse(SUPERUSER_ID).has_group('hr_attendance.group_hr_attendance_use_pin') and (self.user_id and self.user_id.id != self._uid or not self.user_id):
            if entered_pin != self.pin:
                return {'warning': _('Wrong PIN')}
        return self.attendance_action_site(next_action)

    
    @api.multi
    def attendance_action_site(self, next_action):
        print '=======bismillah action site========='
        """ Changes the attendance of the employee.
            Returns an action to the check in/out message,
            next_action defines which menu the check in/out message should return to. ("My Attendances" or "Kiosk Mode")
        """
        self.ensure_one()
        action_message = self.env.ref('hr_attendance.hr_attendance_action_greeting_message').read()[0]
        action_message['previous_attendance_change_date'] = self.last_attendance_id and (self.last_attendance_id.check_out or self.last_attendance_id.check_in) or False
        if action_message['previous_attendance_change_date']:
            action_message['previous_attendance_change_date'] = \
                fields.Datetime.to_string(fields.Datetime.context_timestamp(self, fields.Datetime.from_string(action_message['previous_attendance_change_date'])))
        action_message['employee_name'] = self.name
        action_message['next_action'] = next_action

        if self.user_id:
            modified_attendance = self.sudo(self.user_id.id).attendance_action_change_site()
        else:
            modified_attendance = self.sudo().attendance_action_change_site()
        action_message['attendance'] = modified_attendance.read()[0]
        return {'action': action_message}

   
    @api.multi
    def attendance_action_change_site(self):
        print '=======bismillah change site========='
        """ Check In/Check Out action
            Check In: create a new attendance record
            Check Out: modify check_out field of appropriate attendance record
        """
        if len(self) > 1:
            raise exceptions.UserError(_('Cannot perform check in or check out on multiple employees.'))
        action_date = fields.Datetime.now()

        if self.attendance_state != 'checked_in':
            vals = {
                'employee_id': self.id,
                'check_in': action_date,
                'site_office': True,
            }
            return self.env['hr.attendance'].create(vals)
        else:
            attendance = self.env['hr.attendance'].search([('employee_id', '=', self.id), ('check_out', '=', False)], limit=1)
            if attendance:
                attendance.check_out = action_date
            else:
                raise exceptions.UserError(_('Cannot perform check out on %(empl_name)s, could not find corresponding check in. '
                    'Your attendances have probably been modified manually by human resources.') % {'empl_name': self.name, })
            return attendance

class HrContract(models.Model):
    _inherit = 'hr.contract'

    koef_lembur1 = fields.Float('Koefisien Lembur 1', compute='_compute_koefisien', store=True)
    koef_lembur2 = fields.Float('Koefisien Lembur 2',compute='_compute_koefisien', store=True)

    @api.depends('wage')
    def _compute_koefisien(self) :
        for x in self :
            x.koef_lembur1 = (x.wage/160) * 1.25
            x.koef_lembur2 = x.koef_lembur1 * 1.5

class HrOvertime(models.Model):
    _inherit = 'hr.overtime'

    jumlah_lembur1 = fields.Float('Durasi Lembur 1', compute='_compute_durasi_lembur', store=True)
    jumlah_lembur2 = fields.Float('Durasi Lembur 2',compute='_compute_durasi_lembur', store=True)
    amount_lembur1 = fields.Float('Amount Lembur 1',compute='_compute_amount_lembur', store=True)
    amount_lembur2 = fields.Float('Amount Lembur 2',compute='_compute_amount_lembur', store=True)
    lembur_backup  = fields.Boolean('Backup')
    is_current_user_manager = fields.Boolean('Is Current User Manager', compute='_compute_is_current_user_manager')


    @api.one
    def _compute_is_current_user_manager(self):
        """Compute method to check if current logged in user is a manager"""
        current_employee = self.env['hr.employee'].search([('user_id', '=', self.env.user.id)], limit=1)
        self.is_current_user_manager = bool(current_employee and current_employee.manager)


    @api.one
    @api.depends('jumlah_lembur1','jumlah_lembur2')
    def _compute_amount_lembur(self) :
        self.amount_lembur1 = self.jumlah_lembur1 * self.employee_id.contract_id.koef_lembur1
        self.amount_lembur2 = self.jumlah_lembur2 * self.employee_id.contract_id.koef_lembur2

    @api.one
    @api.depends('date_from','date_to','lembur_backup')
    def _compute_durasi_lembur(self) :
        if self.lembur_backup == True :
            if self.date_from :
                self.jumlah_lembur2 = self.number_of_hours
            else:
                self.jumlah_lembur2 = 0.0
        else :
            if self.date_from :
                start_lembur = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
                mulai = start_lembur.strftime("%Y-%m-%d %H:%M:%S")
                batas_1 = start_lembur.strftime('%Y-%m-%d 16:30:00')
                awal_start = start_lembur.strftime('%Y-%m-%d 05:00:00')
                hari = start_lembur.strftime('%A')
            if hari == 'Saturday':
                self.jumlah_lembur1 = 0.0
                self.jumlah_lembur2 = self.number_of_hours
            elif hari == 'Sunday':
                self.jumlah_lembur1 = 0.0
                self.jumlah_lembur2 = self.number_of_hours
            else :
                if self.date_to :
                    tgl_ot = datetime.strptime(self.date_from, "%Y-%m-%d %H:%M:%S")+ timedelta(hours=7)
                    date_ot = tgl_ot.strftime('%Y-%m-%d')
                    holiday_line=self.env['hr.holidays.public.line'].search([('date','=', date_ot)], limit=1)
                    if holiday_line :
                        self.jumlah_lembur1 = 0.0
                        self.jumlah_lembur2 = self.number_of_hours
                    else :
                        end_lembur = datetime.strptime(self.date_to, "%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
                        akhir = end_lembur.strftime("%Y-%m-%d %H:%M:%S")
                        batas_2 = end_lembur.strftime('%Y-%m-%d 19:30:00')
                        awal_end = end_lembur.strftime('%Y-%m-%d 07:30:00')
                        durasi = 0

                        if mulai <= awal_start and akhir <= awal_end :
                            batas1_time = datetime.strptime(awal_start, "%Y-%m-%d %H:%M:%S")
                            durasi = end_lembur - batas1_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            self.jumlah_lembur1 = hours
                        elif mulai > awal_start and akhir <= awal_end :
                            self.jumlah_lembur1 = self.number_of_hours
                        elif mulai <= awal_start and akhir > awal_end :
                            batas1_time = datetime.strptime(awal_start, "%Y-%m-%d %H:%M:%S")
                            batas2_time = datetime.strptime(awal_end, "%Y-%m-%d %H:%M:%S")
                            durasi = batas2_time - batas1_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            self.jumlah_lembur1 = hours
                        elif mulai > awal_start and mulai <= awal_end and akhir > awal_end :
                            mulai_time = datetime.strptime(mulai, "%Y-%m-%d %H:%M:%S")
                            batas2_time = datetime.strptime(awal_end, "%Y-%m-%d %H:%M:%S")
                            durasi = batas2_time - mulai_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            self.jumlah_lembur1 = hours
                        elif mulai <= batas_1 and akhir <= batas_2 :
                            batas1_time = datetime.strptime(batas_1, "%Y-%m-%d %H:%M:%S")
                            durasi = end_lembur - batas1_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            self.jumlah_lembur1 = hours
                            self.jumlah_lembur2 = 0.0
                        elif mulai > batas_1 and akhir <= batas_2 :
                            self.jumlah_lembur1 = self.number_of_hours
                            self.jumlah_lembur2 = 0.0
                        elif mulai <= batas_1 and akhir > batas_2 :
                            akhir_time = datetime.strptime(akhir, "%Y-%m-%d %H:%M:%S")
                            batas1_time = datetime.strptime(batas_1, "%Y-%m-%d %H:%M:%S")
                            batas2_time = datetime.strptime(batas_2, "%Y-%m-%d %H:%M:%S")
                            durasi = batas2_time - batas1_time
                            full_durasi = akhir_time - batas1_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            full_hours = (full_durasi.seconds / 3600.00) + (full_durasi.days * 24.00) 
                            self.jumlah_lembur1 = hours
                            self.jumlah_lembur2 = full_hours - hours
                        elif mulai > batas_1 and mulai <= batas_2 and akhir > batas_2 :
                            mulai_time = datetime.strptime(mulai, "%Y-%m-%d %H:%M:%S")
                            batas2_time = datetime.strptime(batas_2, "%Y-%m-%d %H:%M:%S")
                            durasi = batas2_time - mulai_time
                            hours = (durasi.seconds / 3600.00) + (durasi.days * 24.00)
                            self.jumlah_lembur1 = hours
                            self.jumlah_lembur2 = self.number_of_hours - hours
                        elif mulai >= batas_2 :
                            self.jumlah_lembur1 = 0.0
                            self.jumlah_lembur2 = self.number_of_hours
                        else :
                            self.jumlah_lembur1 = 0.0
                            self.jumlah_lembur2 = 0.0
