# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime, timedelta
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
import pytz


class Attendence(models.Model):
	_inherit = 'hr.attendance'

	month_attendance = fields.Char(
		'Bulan', compute='_compute_bulan', store=False)
	tgl_attendance = fields.Char(
		'Tanggal', compute='_compute_bulan', store=False)
	no_checkout = fields.Integer('No Checout', compute='_compute_nocheck')
	checkin_float = fields.Float(
		'CheckIn Jam', compute='_compute_jam', store=False)
	checkout_float = fields.Float(
		'CheckOut Jam', compute='_compute_jam', store=False)
	hari = fields.Char('Hari', compute='_compute_hari', store=False)
	lambat = fields.Integer('Telambat', compute='_compute_lambat')
	pla = fields.Integer('PLA', compute='_compute_pla')
	hari_libur = fields.Integer('Holyday', compute='_compute_holyday')
	hari_kerja = fields.Integer('Work Day', compute='_compute_holyday')
	lambat_int = fields.Integer('Telambat Int')
	pla_int = fields.Integer('PLA Int')
	lambat_30 = fields.Integer('Lambat 30 Menit', compute='_compute_lambat_jam')
	lambat_45 = fields.Integer('Lambat 45 Menit', compute='_compute_lambat_jam')
	lambat_60 = fields.Integer('Lambat 60 Menit', compute='_compute_lambat_jam')
	lambat_75 = fields.Integer('Lambat 75 Menit', compute='_compute_lambat_jam')
	lambat_90 = fields.Integer('Lambat 90 Menit', compute='_compute_lambat_jam')
	lambat_105 = fields.Integer('Lambat 105 Menit', compute='_compute_lambat_jam')
	lambat_120 = fields.Integer('Lambat 120 Menit', compute='_compute_lambat_jam')
	pla_30 = fields.Integer('PLA 30 Menit', compute='_compute_pla_jam')
	pla_45 = fields.Integer('PLA 45 Menit', compute='_compute_pla_jam')
	pla_60 = fields.Integer('PLA 60 Menit', compute='_compute_pla_jam')
	pla_75 = fields.Integer('PLA 75 Menit', compute='_compute_pla_jam')
	pla_90 = fields.Integer('PLA 90 Menit', compute='_compute_pla_jam')
	pla_105 = fields.Integer('PLA 105 Menit', compute='_compute_pla_jam')
	pla_120 = fields.Integer('PLA 120 Menit', compute='_compute_pla_jam')
	#overtime = fields.Float('Overtime', compute='_compute_ot')
	
	
	@api.one
	@api.depends('check_out')
	def _compute_pla_jam(self):
		if self.shift :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])
		else :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])

		if(self.check_out != False):
			keluar = []
			if len(calendar_tgl):
				for tgl in calendar_tgl:
					if self.check_out.date() >= tgl.date_from and self.check_out.date() <= tgl.date_to:
						keluar.append(tgl.hours_to_float)
						jam_max = max(keluar)
						max_jam_str = str("%.2f" % jam_max).split('.')
						jam = float(max_jam_str[0]) * 60
						menit = float(max_jam_str[-1]) 
						working_time = (jam + menit) / 60
						cekout_str = str("%.2f" % self.checkout_float).split('.')
						jam = float(cekout_str[0]) * 60
						menit = float(cekout_str[-1]) 
						cekout = (jam + menit) / 60
						if cekout < working_time:
							selisih_pla = working_time - cekout
							pla = selisih_pla * 60
							if pla >= 15 and pla <= 30 :
								self.pla_30 = 1
							elif pla > 30 and pla <= 45 :
								self.pla_45 = 1
							elif pla > 45 and pla <= 60 :
								self.pla_60 = 1
							elif pla > 60 and pla <= 75 :
								self.pla_75 = 1
							elif pla > 75 and pla <= 90 :
								self.pla_90 = 1
							elif pla > 90 and pla <= 105 :
								self.pla_105 = 1
							elif pla > 105 :
								self.pla_120 = 1
							else:
								self.pla_120 = 0
					else:
						keluar_jam = []
						for o in calendar_check:
							keluar_jam.append(o.hours_to_float)
							max_jam1 = max(keluar_jam)
							max_jam_str = str("%.2f" % max_jam1).split('.')
							jam = float(max_jam_str[0]) * 60
							menit = float(max_jam_str[-1]) 
							working_time = (jam + menit) / 60
							cekout_str = str("%.2f" % self.checkout_float).split('.')
							jam = float(cekout_str[0]) * 60
							menit = float(cekout_str[-1]) 
							cekout = (jam + menit) / 60
							if cekout < working_time:
								selisih_pla = working_time - cekout
								pla = selisih_pla * 60
								if pla >= 15 and pla <= 30 :
									self.pla_30 = 1
								elif pla > 30 and pla <= 45 :
									self.pla_45 = 1
								elif pla > 45 and pla <= 60 :
									self.pla_60 = 1
								elif pla > 60 and pla <= 75 :
									self.pla_75 = 1
								elif pla > 75 and pla <= 90 :
									self.pla_90 = 1
								elif pla > 90 and pla <= 105 :
									self.pla_105 = 1
								elif pla > 105 :
									self.pla_120 = 1
								else:
									self.pla_120 = 0

			else:
				jam_keluar = []
				for jam in calendar_check:
					jam_keluar.append(jam.hours_to_float)
					max_jam = max(jam_keluar)
					max_jam_str = str("%.2f" % max_jam).split('.')
					jam = float(max_jam_str[0]) * 60
					menit = float(max_jam_str[-1]) 
					working_time = (jam + menit) / 60
					cekout_str = str("%.2f" % self.checkout_float).split('.')
					jam = float(cekout_str[0]) * 60
					menit = float(cekout_str[-1]) 
					cekout = (jam + menit) / 60
					
					print ("============calculate===========", working_time, cekout)
					
					if cekout < working_time:
						selisih_pla = working_time - cekout
						pla = selisih_pla * 60
						print ("==============pla===========", pla)
						if pla >= 15 and pla <= 30 :
							self.pla_30 = 1
						elif pla > 30 and pla <= 45 :
							self.pla_45 = 1
						elif pla > 45 and pla <= 60 :
							self.pla_60 = 1
						elif pla > 60 and pla <= 75 :
							self.pla_75 = 1
						elif pla > 75 and pla <= 90 :
							self.pla_90 = 1
						elif pla > 90 and pla <= 105 :
							self.pla_105 = 1
						elif pla > 105 :
							self.pla_120 = 1
						else:
							self.pla_120 = 0
	
	@api.one
	@api.depends('check_in')
	def _compute_lambat_jam(self):
		if self.shift :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])
		else :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])

		# Chek terlambat atau tidak

		masuk = []
		if len(calendar_tgl):
			msg = ""
			for tgl in calendar_tgl:
				if self.check_in.date() >= tgl.date_from and self.check_in.date() <= tgl.date_to:
					masuk.append(tgl.hours_from_float)
					jam_min = min(masuk)
					min_jam_str = str("%.2f" % jam_min).split('.')
					jam = float(min_jam_str[0]) * 60
					menit = float(min_jam_str[-1]) 
					working_time = (jam + menit) / 60
					cekin_str = str("%.2f" % self.checkin_float).split('.')
					jam = float(cekin_str[0]) * 60
					menit = float(cekin_str[-1]) 
					cekin = (jam + menit) / 60
						
					if cekin > working_time:
						selisih_lambat = cekin - working_time
						lambat = selisih_lambat * 60
						if lambat >= 15 and lambat <= 30 :
							self.lambat_30 = 1
						elif lambat > 30 and lambat <= 45 :
							self.lambat_45 = 1
						elif lambat > 45 and lambat <= 60 :
							self.lambat_60 = 1
						elif lambat > 60 and lambat <= 75 :
							self.lambat_75 = 1
						elif lambat > 75 and lambat <= 90 :
							self.lambat_90 = 1
						elif lambat > 90 and lambat <= 105 :
							self.lambat_105 = 1
						elif lambat > 105 :
							self.lambat_120 = 1
						else :
							self.lambat_120 = 0
				else:
					masuk_jam = []
					for o in calendar_check:
						masuk_jam.append(o.hours_from_float)
						min_jam1 = min(masuk_jam)
						min_jam_str = str("%.2f" % min_jam1).split('.')
						jam = float(min_jam_str[0]) * 60
						menit = float(min_jam_str[-1]) 
						working_time = (jam + menit) / 60
						cekin_str = str("%.2f" % self.checkin_float).split('.')
						jam = float(cekin_str[0]) * 60
						menit = float(cekin_str[-1]) 
						cekin = (jam + menit) / 60
							
						if cekin > working_time:
							selisih_lambat = cekin - working_time
							lambat = selisih_lambat * 60
							if lambat >= 15 and lambat <= 30 :
								self.lambat_30 = 1
							elif lambat > 30 and lambat <= 45 :
								self.lambat_45 = 1
							elif lambat > 45 and lambat <= 60 :
								self.lambat_60 = 1
							elif lambat > 60 and lambat <= 75 :
								self.lambat_75 = 1
							elif lambat > 75 and lambat <= 90 :
								self.lambat_90 = 1
							elif lambat > 90 and lambat <= 105 :
								self.lambat_105 = 1
							elif lambat > 105 :
								self.lambat_120 = 1
							else :
								self.lambat_120 = 0

		else:
			jam_masuk = []
			for jam in calendar_check:
				jam_masuk.append(jam.hours_from_float)
				min_jam = min(jam_masuk)
				min_jam_str = str("%.2f" % min_jam).split('.')
				jam = float(min_jam_str[0]) * 60
				menit = float(min_jam_str[-1]) 
				working_time = (jam + menit) / 60
				cekin_str = str("%.2f" % self.checkin_float).split('.')
				jam = float(cekin_str[0]) * 60
				menit = float(cekin_str[-1]) 
				cekin = (jam + menit) / 60
					
				print ("============calculate lambat===========", working_time, cekin)
				if cekin > working_time:
					selisih_lambat = cekin - working_time
					lambat = selisih_lambat * 60
					print ("==============lambat===========", lambat)
					if lambat >= 15 and lambat <= 30 :
						self.lambat_30 = 1
					elif lambat > 30 and lambat <= 45 :
						self.lambat_45 = 1
					elif lambat > 45 and lambat <= 60 :
						self.lambat_60 = 1
					elif lambat > 60 and lambat <= 75 :
						self.lambat_75 = 1
					elif lambat > 75 and lambat <= 90 :
						self.lambat_90 = 1
					elif lambat > 90 and lambat <= 105 :
						self.lambat_105 = 1
					elif lambat > 105 :
						self.lambat_120 = 1
					else :
						self.lambat_120 = 0

	@api.depends('employee_id', 'check_in', 'check_out', 'sheet_id_computed.date_end', 'sheet_id_computed.date_start', 'sheet_id_computed.employee_id')
	def _compute_sheet(self):
		"""Links the attendance to the corresponding sheet
		"""
		datetime_format = "%Y-%m-%d %H:%M:%S"

		for attendance in self:
			# tambahan dari Ifoel

			checkin = self._convert_datetime_utc(attendance.employee_id, attendance.check_in)

			corresponding_sheet = self.env['hr_timesheet.sheet'].search(
				[('date_end', '>=', checkin), ('date_start', '<=', checkin),
				 ('employee_id', '=', attendance.employee_id.id),
				 ('state', 'in', ['draft', 'new'])], limit=1)
			if corresponding_sheet:
				attendance.sheet_id_computed = corresponding_sheet[0]
				attendance.sheet_id = corresponding_sheet[0]

	@api.one
	@api.depends('check_in')
	def _compute_hari(self):
		checkin = self._convert_datetime_utc(self.employee_id, self.check_in)
		if checkin != False : 
			cekin_str = datetime.strptime(str(checkin), '%Y-%m-%d %H:%M:%S')
			hari_checkin = cekin_str.strftime('%A')
			if hari_checkin == 'Monday':
				self.hari = '0'
			elif hari_checkin == 'Tuesday':
				self.hari = '1'
			elif hari_checkin == 'Wednesday':
				self.hari = '2'
			elif hari_checkin == 'Thursday':
				self.hari = '3'
			elif hari_checkin == 'Friday':
				self.hari = '4'
			elif hari_checkin == 'Saturday':
				self.hari = '5'
			elif hari_checkin == 'Sunday':
				self.hari = '6'
			else:
				self.hari = 'uncategories'

	@api.one
	@api.depends('check_in')
	def _compute_holyday(self):
		checkin = datetime.strptime(str(self.check_in), "%Y-%m-%d %H:%M:%S")
		year_checkin = checkin.strftime('%Y')
		year = int(year_checkin)
		if self.shift :
			calendar = self.env['resource.calendar.attendance'].search(
				[('calendar_id', '=', self.shift.id)])
		else :
			calendar = self.env['resource.calendar.attendance'].search(
				[('calendar_id', '=', self.employee_id.resource_calendar_id.id)])
		
		holiday_obj = self.env['hr.holidays.public.line'].search(
			[('year_id.year', '=', year)])

		tgl_holiday = []
		for h in holiday_obj:
			convert_date = h.date
			tgl_holiday.append(convert_date.strftime("%Y-%m-%d"))
			print ('===================holiday===========', tgl_holiday)
			if self.tgl_attendance in tgl_holiday:
				self.hari_kerja = 0
				self.hari_libur = 1
			else:
				day_calendar = []
				for day in calendar:
					day_calendar.append(day.dayofweek)
					hari_hari = list(set(day_calendar))
					if self.hari in hari_hari:
						self.hari_kerja = 1
						self.hari_libur = 0
					else:
						self.hari_kerja = 0
						self.hari_libur = 1

	@api.one
	@api.depends('check_in', 'check_out')
	def _compute_jam(self):
		checkout = False
		if  self.check_out:
			checkin = self._convert_datetime_utc(self.employee_id, self.check_in)
			checkout = self._convert_datetime_utc(self.employee_id, self.check_out)
			cekin_str = datetime.strptime(checkin, '%Y-%m-%d %H:%M:%S')
			checkin_jam = cekin_str.strftime('%H.%M')
			cekout_str = datetime.strptime(checkout, '%Y-%m-%d %H:%M:%S')
			checkout_jam = cekout_str.strftime('%H.%M')
			self.checkin_float = float(checkin_jam)
			self.checkout_float = float(checkout_jam) 
			
	@api.one
	@api.depends('check_in', 'check_out')
	def _compute_nocheck(self):
		cek_out = False
		if  self.check_out:
			checkin = self._convert_datetime_utc(self.employee_id, self.check_in)
			checkout = self._convert_datetime_utc(self.employee_id, self.check_out)
			cek_in = datetime.strptime(checkin, '%Y-%m-%d %H:%M:%S')
			cek_out = datetime.strptime(checkout, '%Y-%m-%d %H:%M:%S')
			tgl_checkin = cek_in.strftime('%Y-%m-%d')
			tgl_checkout = cek_out.strftime('%Y-%m-%d')
			if tgl_checkout != tgl_checkin :
				self.no_checkout = 1
			else:
				self.no_checkout = 0
		
		

	@api.one
	@api.depends('check_in')
	def _compute_bulan(self):
		checkin = self._convert_datetime_utc(self.employee_id, self.check_in)
		print ("=========cekin============", self.employee_id, self.check_in, checkin)
		if checkin != False :
			month_year = datetime.strptime(str(checkin), '%Y-%m-%d %H:%M:%S')
			self.month_attendance = month_year.strftime('%Y-%m')
			self.tgl_attendance = month_year.strftime('%Y-%m-%d')
		

	@api.one
	@api.depends('check_in')
	def _compute_lambat(self):
		if self.shift :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])
		else :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])

		# Chek terlambat atau tidak

		masuk = []
		if len(calendar_tgl):
			msg = ""
			for tgl in calendar_tgl:

				if self.check_in.date() >= tgl.date_from and self.check_in.date() <= tgl.date_to:

					masuk.append(tgl.hours_from_float)
					jam_min = min(masuk)
					if self.checkin_float > jam_min:
						self.lambat = 1
					else:
						self.lambat = 0
				else:
					masuk_jam = []
					for o in calendar_check:
						masuk_jam.append(o.hours_from_float)
						min_jam1 = min(masuk_jam)
						if self.checkin_float > min_jam1:
							self.lambat = 1
						else:
							self.lambat = 0

		else:
			jam_masuk = []
			for jam in calendar_check:
				jam_masuk.append(jam.hours_from_float)
				min_jam = min(jam_masuk)
				if self.checkin_float > min_jam:
					self.lambat = 1
				else:
					self.lambat = 0

	@api.one
	@api.depends('check_out')
	def _compute_pla(self):
		if self.shift :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])
		else :
			calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
	
			calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.employee_id.resource_calendar_id.id),
																			('dayofweek',
																			 '=', self.hari),
																			('date_from', '!=', False)])

		if(self.check_out != False):
			keluar = []
			if len(calendar_tgl):
				for tgl in calendar_tgl:
					if self.check_out.date() >= tgl.date_from and self.check_out.date() <= tgl.date_to:
						keluar.append(tgl.hours_to_float)
						jam_max = max(keluar)
						if self.checkout_float < jam_max:
							self.pla = 1
						else:
							self.pla = 0
					else:
						keluar_jam = []
						for o in calendar_check:
							keluar_jam.append(o.hours_to_float)
							max_jam1 = max(keluar_jam)
							if self.checkout_float < max_jam1:
								self.pla = 1
							else:
								self.pla = 0

			else:
				jam_keluar = []
				for jam in calendar_check:
					jam_keluar.append(jam.hours_to_float)
					max_jam = max(jam_keluar)
					if self.checkout_float < max_jam:
						self.pla = 1
					else:
						self.pla = 0
						
	@api.one
	@api.depends('check_out')
	def _compute_ot(self):
		if self.shift :
			if self.employee_id.employee_categ == 'karyawan_outsourcing' :
				a = range(0,5)
				b = range(5,10)
				c = range(10,15)
				d = range(15,25)
				calendar_check = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																				  ('dayofweek', '=', self.hari), ('date_from', '=', False)])
		
				calendar_tgl = self.env['resource.calendar.attendance'].search([('calendar_id', '=', self.shift.id),
																				('dayofweek',
																				 '=', self.hari),
																				('date_from', '!=', False)])
	
				if(self.check_out != False):
					keluar = []
					if len(calendar_tgl):
						for tgl in calendar_tgl:
							if self.check_out.date() >= tgl.date_from and self.check_out.date() <= tgl.date_to:
								keluar.append(tgl.hours_to_float)
								jam_max = max(keluar)
								if self.checkout_float > jam_max:
									self.overtime = self.checkout_float - jam_max
							else:
								keluar_jam = []
								for o in calendar_check:
									keluar_jam.append(o.hours_to_float)
									max_jam1 = max(keluar_jam)
									if self.checkout_float > max_jam1:
										self.overtime = self.checkout_float - max_jam1
		
					else:
						jam_keluar = []
						for jam in calendar_check:
							jam_keluar.append(jam.hours_to_float)
							max_jam = max(jam_keluar)
							print ("==============max jam=============", max_jam, self.checkout_float)
						if self.checkout_float > max_jam:
							overtime = self.checkout_float - max_jam
							ot = int(self.checkout_float - max_jam)
							print ("==========ot==========", ot)
							if ot in a :
								istirahat = 0
								self.overtime = overtime - istirahat
							elif ot in b :
								istirahat = 1
								self.overtime = overtime - istirahat
							elif ot in c :
								istirahat = 2
								self.overtime = overtime - istirahat
							elif ot in d :
								istirahat = 3
								self.overtime = overtime - istirahat
							else :
								self.overtime = 0
									
	
	@api.multi
	def _convert_datetime_utc(self, employee, dt):
		#self.ensure_one()
		convert_dt = datetime.strptime(str(dt), DEFAULT_SERVER_DATETIME_FORMAT)
		
		user_tz = employee.user_id.tz
		if user_tz:
			convert_tz = pytz.timezone('UTC').localize(convert_dt)
		else:
			context_tz = self._context.get('tz')
			if not context_tz:
				return False
			convert_tz = pytz.timezone(context_tz).localize(convert_dt)
			user_tz = context_tz

		convert_utc = convert_tz.astimezone(pytz.timezone(user_tz))
		format_utc = datetime.strftime(
			convert_utc,
			DEFAULT_SERVER_DATETIME_FORMAT
		)

		return format_utc		   
