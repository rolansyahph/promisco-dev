# -*- coding: utf-8 -*-
{
    "name": "Timesheet Payroll",
    "version": "1.01",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "LGPL-3",
    "category": "Payroll",
    "summary" : "Bring Attendance & Timesheet data to Payroll",
    "description" : """
     
     - Perhitungan terlambat
     - Penambahan overtime di Timesheet
     - Penambahan Zona
       
    """,
    "website": "http://fujicon-japan.com",
    "depends": ["hr_payroll","hr_timesheet_sheet_attendance", "hr_timesheet_sheet", "hr_attendance","hr_contract"],
    "data": [
             'security/ir.model.access.csv',
             'views/payroll_view.xml',
             'views/attendance_view.xml',
             'views/calendar_views.xml',
             'views/hr_timesheet_sheet_view.xml',
             'views/hr_payslip_line.xml',
             'data/data_salary.xml',
	          'views/contract_views.xml',
             
             ],

    'installable': True,
    'auto_install': False,
}
