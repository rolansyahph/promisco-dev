import calendar
import itertools
from odoo import models, fields, api
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

import time

import babel

from odoo import api, fields, models, tools, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.safe_eval import safe_eval

from odoo.addons import decimal_precision as dp




class Payslip(models.Model):
    _inherit = 'hr.payslip'

    # hours_timesheet = fields.Integer(string='Total Jam Timesheet',  states={'done': [('readonly', True)]},
    #                                  help='Total Timesheet hours approved for employee.')
    hours_timesheet = fields.Integer(string='Total Timesheet', states={'done': [('readonly', True)]},
                                     help='Total Timesheet approved for employee.')
    hours_attendance = fields.Integer(string='Total Jam Attendance',  states={'done': [('readonly', True)]},
                                     help='Total attendance hours approved for employee.')
    hours_difference = fields.Integer(string='Total Difference',  states={'done': [('readonly', True)]},
                                     help='Total Difference hours approved for employee.')
    
    kehadiran = fields.Integer('Kehadiran', states={'done': [('readonly', True)]})
    workday = fields.Integer('Workday (weekday)', states={'done': [('readonly', True)]})
    holiday = fields.Integer('Workday (Holiday)', states={'done': [('readonly', True)]})
    lbh_awal = fields.Integer('PLA', states={'done': [('readonly', True)]})
    terlambat = fields.Integer('Terlambat', states={'done': [('readonly', True)]})
    half_time = fields.Integer('HDL', states={'done': [('readonly', True)]})
    no_checkout = fields.Integer('No Checkout', states={'done': [('readonly', True)]})
    hari_calendar = fields.Integer('Workday', states={'done': [('readonly', True)]})
    leave = fields.Integer('Total Leave', states={'done': [('readonly', True)]})
    unapproved = fields.Integer('Unapproved', states={'done': [('readonly', True)]})
    site_office = fields.Integer('Site Office', states={'done': [('readonly', True)]})
    site_office_holiday = fields.Integer('Site Office Holiday')
    new_site_office = fields.Integer('Site Office', states={'done': [('readonly', True)]})
    new_site_office_holiday = fields.Integer('Site Office Holiday', states={'done': [('readonly', True)]})
    #Tambahan Field Keterlembatan & PLA
    lambat_15 = fields.Integer('Lambat 15 Menit', states={'done': [('readonly', True)]})
    lambat_lebih_15 = fields.Integer('Lambat > 15 Menit', states={'done': [('readonly', True)]})
    # lambat_60 = fields.Integer('Lambat 60 Menit', states={'done': [('readonly', True)]})
    # lambat_75 = fields.Integer('Lambat 75 Menit', states={'done': [('readonly', True)]})
    # lambat_90 = fields.Integer('Lambat 90 Menit', states={'done': [('readonly', True)]})
    # lambat_105 = fields.Integer('Lambat 105 Menit', states={'done': [('readonly', True)]})
    # lambat_120 = fields.Integer('Lambat 120 Menit', states={'done': [('readonly', True)]})
    pla_15 = fields.Integer('PLA 15 Menit', states={'done': [('readonly', True)]})
    pla_lebih_15 = fields.Integer('PLA > 15 Menit', states={'done': [('readonly', True)]})
    # pla_60 = fields.Integer('PLA 60 Menit', states={'done': [('readonly', True)]})
    # pla_75 = fields.Integer('PLA 75 Menit', states={'done': [('readonly', True)]})
    # pla_90 = fields.Integer('PLA 90 Menit', states={'done': [('readonly', True)]})
    # pla_105 = fields.Integer('PLA 105 Menit', states={'done': [('readonly', True)]})
    # pla_120 = fields.Integer('PLA 120 Menit', states={'done': [('readonly', True)]})
    jumlah_lembur1 = fields.Float('Durasi Lembur 1', states={'done': [('readonly', True)]})
    jumlah_lembur2 = fields.Float('Durasi Lembur 2',states={'done': [('readonly', True)]})
    unpaid = fields.Integer('Unpaid', states={'done': [('readonly', True)]})


    def compute_hours_timesheet(self, contract_id, date_from, date_to):
        if not contract_id:
            return {}
        env = self.env
        employee_id = contract_id.employee_id
        timesheet_object = env['hr_timesheet_sheet.sheet']
        hours_timesheet =  0.0
        hours_attendance =  0.0
        hours_difference =  0.0
        sheets = timesheet_object.search([
            ('employee_id', '=', employee_id.id),
            ('date_from', '>=', date_from),
            ('date_to', '<=', date_to),
            ('state', '=', 'done')

        ])
        period_ids = []
        period_ids += [sheet.period_ids.ids for sheet in sheets]
        period_ids = list(itertools.chain.from_iterable(period_ids))
        if len(period_ids):
            self.env.cr.execute("""
                        SELECT
                               sum(total_timesheet) as total_timesheet,sum(total_attendance) as total_attendance, sum(total_difference) as total_difference 
                        FROM hr_timesheet_sheet_sheet_day
                        WHERE id IN %s
                    """, (tuple(period_ids),))
            data = self.env.cr.dictfetchall()
            for x in data:
                hours_timesheet = x.pop('total_timesheet')
                hours_attendance = x.pop('total_attendance')
                hours_difference = x.pop('total_difference')
        return {
            'hours_timesheet': hours_timesheet,
            'hours_attendance': hours_attendance,
            'hours_difference': hours_difference
            
        }


#     def compute_attendance(self, contract_id, date_from, date_to):
#         if not contract_id:
#             return {}
#         
#         employee_id = contract_id.employee_id
#         no_check = 0
#         #kehadiran = 0
#     
#         obj_absen = self.env['hr.attendance'].search([('employee_id','=',employee_id.id), ('check_in','>=',date_from), 
#                                                            ('check_in','<=',date_to)])
#         
#         #hadir = []
#         for ab in obj_absen :
#             #date_chek = datetime.strptime(ab.check_in,"%Y-%m-%d %H:%M:%S") + timedelta(hours=7)
#             #checkin_str = date_chek.strftime('%Y-%m-%d')
#             #hadir.append(checkin_str)
#             #absen = list(set(hadir))
#             #kehadiran = len(absen)
#             no_check += ab.no_checkout 
#             
#             
# 
#         return {
#             #'kehadiran': kehadiran,
#             'no_checkout': no_check
#         }
    @api.multi
    def get_weekdays(self, default_weekdays=None):
        """ Return the list of weekdays that contain at least one working interval.
        If no id is given (no calendar), return default weekdays. """
        if not self:
            return default_weekdays if default_weekdays is not None else [0, 1, 2, 3, 4]
        self.ensure_one()
        weekdays = set(map(
            int, (self.employee_id.calendar_id.attendance_ids.mapped('dayofweek'))))
        return list(weekdays)

    @api.multi
    def get_next_day(self, day_date):
        """ Get following date of day_date, based on resource.calendar. If no
        calendar is provided, just return the next day.

        :param date day_date: current day as a date

        :return date: next day of calendar, or just next day """
        if not self:
            return day_date + relativedelta(days=1)
        self.ensure_one()
        weekdays = self.get_weekdays()

        base_index = -1
        for weekday in weekdays:
            if weekday > day_date.weekday():
                break
            base_index += 1

        new_index = (base_index + 1) % len(weekdays)
        days = (weekdays[new_index] - day_date.weekday())
        if days < 0:
            days = 7 + days

        return day_date + relativedelta(days=days)

    def get_overtime_duration(self, contract_id, date_from, date_to):
        if not contract_id:
            return {}
        employee_id = contract_id.employee_id
        self._cr.execute("SELECT sum(o.jumlah_lembur1), sum(o.jumlah_lembur2) from hr_overtime as o where \
                            o.employee_id=%s \
                            and o.state='validate' AND to_char(o.date_to, 'YYYY-MM-DD') >= %s AND to_char(o.date_to, 'YYYY-MM-DD') <= %s ",
                            (employee_id.id, date_from, date_to))
        res = self._cr.fetchone()
        return {
            'lembur1': res[0] or 0.0,
            'lembur2': res[1] or 0.0
        }
  
    def compute_lambat(self, contract_id, date_from, date_to):
        if not contract_id:
            return {}
        
        date_f = fields.Datetime.from_string(date_from)
        year = int(date_f.year)
        date_t = fields.Datetime.from_string(date_to)
        year_to = int(date_t.year)
        terlambat = 0 
        lbh_awal = 0 
        half = 0
        kehadiran = 0
        no_check = 0
        workday = 0
        holiday = 0
        at_site = 0
        new_site_office = 0
        new_site_office_holiday = 0
        tot_leave = 0
        tot_unpaid = 0
        tot_unapp = 0
        #Tambahan Field Keterlembatan & PLA
        lambat_15 = 0
        lambat_lebih_15 = 0
        # lambat_60 = 0
        # lambat_75 = 0
        # lambat_90 = 0
        # lambat_105 = 0
        # lambat_120 = 0
        pla_15 = 0
        pla_lebih_15 = 0
        # pla_60 = 0
        # pla_75 = 0
        # pla_90 = 0
        # pla_105 = 0
        # pla_120 = 0
        
        employee_id = contract_id.employee_id
        obj_sheet = self.env['hr_timesheet_sheet.sheet'].search([('employee_id','=',employee_id.id), ('date_from','>=', date_from), 
                                                             ('date_to','<=',date_to), ('state', '=', 'done')])

        # Ambil semua data site office dalam rentang tanggal
        obj_site_office = self.env['site.office.employee'].search([
            ('employee_id', '=', employee_id.id),
            ('start_date', '<=', date_to),
            ('end_date', '>=', date_from),
            ('state', '=', 'confirm')
        ])

        # Tentukan batas tanggal 15
        date_15 = date_f.replace(day=15)

        for site in obj_site_office:
            site_start = fields.Datetime.from_string(site.start_date)
            site_end = fields.Datetime.from_string(site.end_date)

            # Jika site_start sebelum date_from, set ke date_from
            if site_start < date_f:
                site_start = date_f

            # Jika site_end setelah date_to, set ke date_to
            if site_end > date_t:
                site_end = date_t

            # Hitung total hari kerja dalam rentang valid
            total_days = (site_end - site_start).days + 1

            # Pisahkan perhitungan untuk sebelum dan sesudah tanggal 15
            if date_t <= date_15:
                if site.type_day == 'biasa':  # Jika type_day adalah 'biasa'
                    new_site_office += total_days
                elif site.type_day == 'libur':  # Jika type_day adalah 'libur'
                    new_site_office_holiday += total_days
            else:
                if site_start <= date_15:  # Periode sebelum tanggal 15
                    end_before_15 = min(site_end, date_15)
                    total_days_before_15 = (end_before_15 - site_start).days + 1
                    if site.type_day == 'biasa':  # Jika type_day adalah 'biasa'
                        new_site_office += total_days_before_15
                    elif site.type_day == 'libur':  # Jika type_day adalah 'libur'
                        new_site_office_holiday += total_days_before_15

                if site_end > date_15:  # Periode setelah tanggal 15
                    start_after_15 = max(site_start, date_15 + timedelta(days=1))
                    total_days_after_15 = (site_end - start_after_15).days + 1
                    if site.type_day == 'biasa':  # Jika type_day adalah 'biasa'
                        new_site_office += total_days_after_15
                    elif site.type_day == 'libur':  # Jika type_day adalah 'libur'
                        new_site_office_holiday += total_days_after_15


        # obj_site_office = self.env['site.office.employee'].search([('employee_id', '=', employee_id.id), ('start_date', '>=', date_from),
        #      ('end_date', '<=', date_to), ('state', '=', 'confirm')])

        #         obj_sheet_day = self.env['hr_timesheet_sheet.sheet.day'].search([('sheet_id.employee_id', '=', employee_id.id), ('name','>=',date_from),
#                                                            ('name','<=',date_to),('sheet_id.state', '=', 'done')])
       
        
#         for sheet in obj_sheet :
#             for sheetday in sheet.period_ids:
#                 late = sheetday.first_sign_in.lambat
#                 awal = sheetday.last_sign_out.pla
#                 terlambat += late
#                 lbh_awal += awal
#                 half += sheetday.hdl
                
#         for sheet in obj_sheet :
#             for sheetday in sheet.period_ids:
#                 late = sheetday.first_sign_in.lambat
#                 awal = sheetday.last_sign_out.pla
#                 if sheetday.total_attendance > 4.0 and sheetday.total_attendance <= 7.0 :
#                     terlambat = 0
#                     lbh_awal = 0
#                     half += sheetday.hdl
#                 else :
#                     terlambat += late
#                     lbh_awal += awal
#                     half += sheetday.hdl

        # for site in obj_site_office :
        #     new_site_office += site.new_site_office
        #     new_site_office_holiday += site.new_site_office_holiday



               
        for sheet in obj_sheet :
            obj_sheet_day = obj_sheet = self.env['hr_timesheet_sheet.sheet.day'].search([('sheet_id','=',sheet.id),('total_attendance','!=',0.0)])
            for sheetday in obj_sheet_day:
                terlambat += sheetday.lambat
                lbh_awal += sheetday.pla
                half += sheetday.hdl
                kehadiran += sheetday.hadir
                no_check += sheetday.no_checkout
                workday += sheetday.work_day
                holiday += sheetday.holiday
                at_site += sheetday.site_office
                # Tambahan Field Keterlembatan & PLA
                lambat_15 += sheetday.lambat_15
                lambat_lebih_15 += sheetday.lambat_lebih_15
                # lambat_60 += sheetday.lambat_60
                # lambat_75 += sheetday.lambat_75
                # lambat_90 += sheetday.lambat_90
                # lambat_105 += sheetday.lambat_105
                # lambat_120 += sheetday.lambat_120
                pla_15 += sheetday.pla_15
                pla_lebih_15 += sheetday.pla_lebih_15
                # pla_60 += sheetday.pla_60
                # pla_75 += sheetday.pla_75
                # pla_90 += sheetday.pla_90
                # pla_105 += sheetday.pla_105
                # pla_120 += sheetday.pla_120


        holiday_obj=self.env['hr.holidays.public.line'].search([('year_id.year','=', year),('date','>=',date_f),
                                                           ('date','<=',date_t)])
        
        holiday_next =self.env['hr.holidays.public.line'].search([('year_id.year','=', year_to),('date','>=',date_f), 
                                                           ('date','<=',date_t)])
         
     
        #nb_of_days = (date_t - date_f).days - 1
        nb_of_days = (date_t - date_f).days + 1
        date_start = date_f - relativedelta(days=1)
        hari_calendar = None
        # nb_of_days = calendar.monthrange(date_from.year, date_from.month)[1]
        # date_start = date_f
        hari = []
        for day in range(0, nb_of_days):
            if not self.employee_id.calendar_id:
                hari_calendar = 0
            else :    
                # working_day = self.employee_id.calendar_id.get_next_day(date_start + timedelta(days=day))
                # hari.append(working_day)
                # days = list(set(hari))
                # workday_hadir = len(days)
                # holiday_hadir = len(holiday_obj)
                # holiday_to = len(holiday_next)
                # hari_calendar = workday_hadir - holiday_hadir
                working_day = self.get_next_day(
                    date_start + timedelta(days=day))
                hari.append(working_day)
                days = list(set(hari))
                workday_hadir = len(days)
                holiday_hadir = len(holiday_obj)
                holiday_to = len(holiday_next)
                hari_calendar = workday_hadir - holiday_hadir
                
                
        leave_obj=self.env['hr.holidays'].search([('employee_id','=',employee_id.id), ('date_from','>=', date_from), 
                                                             ('date_to','<=',date_to),('state','=','validate')])

        for x in leave_obj :
            tot_leave += x.number_of_days_temp

        unpaid_obj =self.env['hr.holidays'].search([('employee_id','=',employee_id.id), ('holiday_status_id.name','=','Unpaid'), ('date_from','>=', date_from), 
                                                             ('date_to','<=',date_to),('state','=','validate')])

        for x in unpaid_obj :
            tot_unpaid += x.number_of_days_temp    
        
        tot_unapp = hari_calendar  - (workday + tot_leave)
               
         
            
        return {
            'kehadiran': kehadiran,
            'terlambat': terlambat,
            'lbh_awal': lbh_awal,
            'half_time': half,
            'no_checkout': no_check,
            'workday': workday,
            'holiday': holiday,
            'site_office': at_site,
            'new_site_office': new_site_office,
            'new_site_office_holiday': new_site_office_holiday,
            'hari_calendar': hari_calendar,
            'leave': tot_leave,
            'unpaid':tot_unpaid,
            'unapproved':tot_unapp,
            # Tambahan Field Keterlembatan & PLA
            'lambat_15': lambat_15,
            'lambat_lebih_15': lambat_lebih_15,
            # 'lambat_60': lambat_60,
            # 'lambat_75': lambat_75,
            # 'lambat_90': lambat_90,
            # 'lambat_105': lambat_105,
            # 'lambat_120': lambat_120,
            'pla_15': pla_15,
            'pla_lebih_15': pla_lebih_15,
            # 'pla_60': pla_60,
            # 'pla_75': pla_75,
            # 'pla_90': pla_90,
            # 'pla_105': pla_105,
            # 'pla_120': pla_120
        }
        
        

    @api.onchange('employee_id', 'date_from', 'date_to')
    def onchange_employee(self):
        super(Payslip, self).onchange_employee()
        if self.contract_id:
            ttyme = datetime.fromtimestamp(time.mktime(time.strptime(self.date_to, "%Y-%m-%d")))
            locale = self.env.context.get('lang') or 'en_US'
            self.name = _('Salary Slip of %s for %s') % (self.employee_id.name, tools.ustr(babel.dates.format_date(date=ttyme, format='MMMM-y', locale=locale)))
            datas = self.compute_hours_timesheet(self.contract_id, self.date_from, self.date_to)
            #absens = self.compute_attendance(self.contract_id, self.date_from, self.date_to)
            lates = self.compute_lambat(self.contract_id, self.date_from, self.date_to)
            self.hours_timesheet = datas.get('hours_timesheet') or 0.0
            self.hours_attendance = datas.get('hours_attendance') or 0.0
            self.hours_difference = datas.get('hours_difference') or 0.0
            self.kehadiran = lates.get('kehadiran') or 0.0
            self.no_checkout = lates.get('no_checkout') or 0.0
            self.terlambat = lates.get('terlambat') or 0.0
            self.lbh_awal = lates.get('lbh_awal') or 0.0
            self.half_time = lates.get('half_time') or 0.0
            self.workday = lates.get('workday') or 0.0
            self.holiday = lates.get('holiday') or 0.0
            self.site_office = lates.get('site_office') or 0.0
            self.new_site_office = lates.get('new_site_office') or 0.0
            self.new_site_office_holiday = lates.get('new_site_office_holiday') or 0.0
            self.hari_calendar = lates.get('hari_calendar') or 0.0
            self.leave = lates.get('leave') or 0.0
            self.unpaid = lates.get('unpaid') or 0.0
            self.unapproved = lates.get('unapproved') or 0.0
            # Tambahan Field Keterlembatan & PLA
            self.pla_15 = lates.get('pla_15') or 0.0
            self.pla_lebih_15 = lates.get('pla_lebih_15') or 0.0
            # self.pla_60 = lates.get('pla_60') or 0.0
            # self.pla_75 = lates.get('pla_75') or 0.0
            # self.pla_90 = lates.get('pla_90') or 0.0
            # self.pla_105 = lates.get('pla_105') or 0.0
            # self.pla_120 = lates.get('pla_120') or 0.0
            self.lambat_15 = lates.get('lambat_15') or 0.0
            self.lambat_lebih_15 = lates.get('lambat_lebih_15') or 0.0
            # self.lambat_60 = lates.get('lambat_60') or 0.0
            # self.lambat_75 = lates.get('lambat_75') or 0.0
            # self.lambat_90 = lates.get('lambat_90') or 0.0
            # self.lambat_105 = lates.get('lambat_105') or 0.0
            # self.lambat_120 = lates.get('lambat_120') or 0.0
            lembur = self.get_overtime_duration(self.contract_id, self.date_from, self.date_to)
            self.jumlah_lembur1 = lembur.get('lembur1') or 0.0
            self.jumlah_lembur2 = lembur.get('lembur2') or 0.0
        return
    
    @api.multi
    def recompute_timeatt(self):
        if self.contract_id:
            datas = self.compute_hours_timesheet(self.contract_id, self.date_from, self.date_to)
            #absens = self.compute_attendance(self.contract_id, self.date_from, self.date_to)
            lates = self.compute_lambat(self.contract_id, self.date_from, self.date_to)
            self.hours_timesheet = datas.get('hours_timesheet') or 0.0
            self.hours_attendance = datas.get('hours_attendance') or 0.0
            self.hours_difference = datas.get('hours_difference') or 0.0
            self.kehadiran = lates.get('kehadiran') or 0.0
            self.no_checkout = lates.get('no_checkout') or 0.0
            self.terlambat = lates.get('terlambat') or 0.0
            self.lbh_awal = lates.get('lbh_awal') or 0.0
            self.half_time = lates.get('half_time') or 0.0
            self.workday = lates.get('workday') or 0.0
            self.holiday = lates.get('holiday') or 0.0
            self.site_office = lates.get('site_office') or 0.0
            self.new_site_office = lates.get('new_site_office') or 0.0
            self.new_site_office_holiday = lates.get('new_site_office_holiday') or 0.0
            self.hari_calendar = lates.get('hari_calendar') or 0.0
            self.leave = lates.get('leave') or 0.0
            self.unpaid = lates.get('unpaid') or 0.0
            self.unapproved = lates.get('unapproved') or 0.0
            # Tambahan Field Keterlembatan & PLA
            self.pla_15 = lates.get('pla_15') or 0.0
            self.pla_lebih_15 = lates.get('pla_lebih_15') or 0.0
            # self.pla_60 = lates.get('pla_60') or 0.0
            # self.pla_75 = lates.get('pla_75') or 0.0
            # self.pla_90 = lates.get('pla_90') or 0.0
            # self.pla_105 = lates.get('pla_105') or 0.0
            # self.pla_120 = lates.get('pla_120') or 0.0
            self.lambat_15 = lates.get('lambat_15') or 0.0
            self.lambat_lebih_15 = lates.get('lambat_lebih_15') or 0.0
            # self.lambat_60 = lates.get('lambat_60') or 0.0
            # self.lambat_75 = lates.get('lambat_75') or 0.0
            # self.lambat_90 = lates.get('lambat_90') or 0.0
            # self.lambat_105 = lates.get('lambat_105') or 0.0
            # self.lambat_120 = lates.get('lambat_120') or 0.0
            lembur = self.get_overtime_duration(self.contract_id, self.date_from, self.date_to)
            self.jumlah_lembur1 = lembur.get('lembur1') or 0.0
            self.jumlah_lembur2 = lembur.get('lembur2') or 0.0
        return


