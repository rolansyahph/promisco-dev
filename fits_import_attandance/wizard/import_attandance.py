#-*- coding: utf-8 -*-

import logging
import os
import csv
import tempfile
from odoo.exceptions import UserError
from odoo import api, fields, models, _, SUPERUSER_ID
from datetime import datetime, timedelta, date
import xlrd, mmap, xlwt
import pytz

_logger = logging.getLogger(__name__)

class ImportAttandanceWiz(models.TransientModel):
    _name = "wizard.import.attandance"

    file_data = fields.Binary('Archive', required=True,)
    file_name = fields.Char('File Name')


    def import_button(self):
        if not self.csv_validator(self.file_name):
            raise UserError(_("The file must be an .xls/.xlsx extension"))
        file_path = tempfile.gettempdir()+'/file.xlsx'
        data = self.file_data
        f = open(file_path,'wb')
        f.write(data.decode('base64'))
        f.close() 


        workbook = xlrd.open_workbook(file_path, on_demand = True)
        worksheet = workbook.sheet_by_index(0)
        first_row = [] # The row where we stock the name of the column
        for col in range(worksheet.ncols):
            first_row.append( worksheet.cell_value(0,col) )
        # transform the workbook to a list of dictionaries
        archive_lines = []
        for row in range(1, worksheet.nrows):
            elm = {}
            for col in range(worksheet.ncols):
                elm[first_row[col]]=worksheet.cell_value(row,col)

            archive_lines.append(elm)

    
        att_obj = self.env['hr.attendance']
        employee_obj = self.env['hr.employee']
        import_obj = self.env['log.attandance.finger']

            
        self.valid_columns_keys(archive_lines)
        self.valid_employee_code(archive_lines, employee_obj)

            

        cont = 0
        for line in archive_lines:
            cont += 1
            nik = str(line.get('Emp No.',"")).strip()
            nik_char = nik.replace('.0', '')
            emp_id = employee_obj.search([('nik','=',nik_char)])
            #hari = str(line.get('Hari',"")).strip()
            tgl = str(line.get('Date',"")).strip()
            #workday = str(line.get('Kerja/Libur',"")).strip()
            jam_masuk = str(line.get('Clock In',"")).strip()
            jam_keluar = str(line.get('Clock Out',"")).strip()
            nama_karyawan = str(line.get('Name',"")).strip()
            
            
            if  emp_id:
                duplicate_log = import_obj.search([('no_induk', '=', nik), ('tgl', '=', tgl),
                                                   ('jam_masuk', '=', jam_masuk), ('jam_keluar', '=', jam_keluar)])
                if duplicate_log:
                    continue
                else:
                    # tgl_format = datetime.strptime(tgl,'%d/%m/%Y').strftime('%Y-%m-%d')
                    #
                    # print ("===========tanggal=============", tgl, tgl_format)
                    tgl_format = datetime.strptime(tgl, '%Y/%m/%d').strftime('%Y-%m-%d')

                    vals = {
                            'no_induk': emp_id.nik,
                            'nama_karyawan': emp_id.id,
                            'nama_karyawan_char': nama_karyawan,
                            #'hari': hari,
                            'tgl': tgl_format,
                            #'workday': workday,
                            'jam_masuk': jam_masuk,
                            'jam_keluar': jam_keluar
                            }
                        
                import_obj.create(vals)
                        
                att_var = att_obj.search([('employee_id', '=', emp_id.id),
                                              ('tgl_att', '=', tgl)])
                   
                
                cekin = tgl_format+' '+jam_masuk+':00'
                cekout = tgl_format+' '+jam_keluar+':00'
                datetime_in = datetime.strptime(cekin, '%Y-%m-%d %H:%M:%S')
                datetime_out = datetime.strptime(cekout, '%Y-%m-%d %H:%M:%S')
                print '==================datetime==========', datetime_in, datetime_out
                local_tz = pytz.timezone(self.env.user.partner_id.tz or 'GMT')
                #convert cekin
                local_dt_in = local_tz.localize(datetime_in, is_dst=None)
                utc_dt = local_dt_in.astimezone(pytz.utc)
                utc_dt = utc_dt.strftime("%Y-%m-%d %H:%M:%S")
                atten_time_in = datetime.strptime(utc_dt, "%Y-%m-%d %H:%M:%S")
                atten_time_in = fields.Datetime.to_string(atten_time_in)
                #convert cekout
                local_dt_out = local_tz.localize(datetime_out, is_dst=None)
                utc_dt_out = local_dt_out.astimezone(pytz.utc)
                utc_dt_out = utc_dt_out.strftime("%Y-%m-%d %H:%M:%S")
                atten_time_out = datetime.strptime(utc_dt_out, "%Y-%m-%d %H:%M:%S")
                atten_time_out = fields.Datetime.to_string(atten_time_out)
                        
                print '=================cekin cekout==========', atten_time_in, atten_time_out
                        
                if not att_var :
                            
                            vals = {
                                    'employee_id': emp_id.id,
                                    'check_in': atten_time_in,
                                    'check_out': atten_time_out
                                    }
                        
                            att_obj.create(vals)
                            
            
                
            
       
        return {
            'name': _('Log Attandance Finger'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model': 'log.attandance.finger',
            'context': False,
            'type': 'ir.actions.act_window'
        } 

   

   
    
    @api.model
    def valid_employee_code(self, archive_lines, employee_obj):
        cont=0
        for line in archive_lines:
            cont += 1
            nik = str(line.get('Emp No.',"")).strip()
            nik_char = nik.replace('.0', '')
            print '===============Emp.No=============', nik_char
            emp_id = employee_obj.search([('nik','=',nik_char)])
            print '================empl==========', emp_id.name
            if len(emp_id)>1:
                raise UserError("The No Employee of line %s is duplicated in the system."%cont)
            if not emp_id:
                raise UserError("The No Employee of line %s can't be found in the system."%cont)
            
    @api.model
    def valid_columns_keys(self, archive_lines):
        columns = archive_lines[0].keys()
        print "columns>>",columns
        text = "The file must contain the following columns: Emp No., Name, Date, Clock In, Clock Out . \n The following columns are not in the file:"; text2 = text
        if not 'Emp No.' in columns:
            text +="\n[ Emp No. ]"
        if not 'Name' in columns:
            text +="\n[ Name ]"
        #if not 'Hari' in columns:
        #    text +="\n[ Hari ]"
        if not 'Date' in columns:
            text +="\n[ Date ]"
        #if not 'Kerja/Libur' in columns:
            #text +="\n[ Kerja/Libur ]"
        if not 'Clock In' in columns:
            text +="\n[ Clock In ]"
        if not 'Clock Out' in columns:
            text +="\n[ Clock Out ]"
        if text !=text2:
            raise UserError(text)
        return True
            
    @api.model
    def csv_validator(self, xml_name):
        name, extension = os.path.splitext(xml_name)
        return True if extension == '.xls' or extension == '.xlsx' else False




