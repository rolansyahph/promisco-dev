# -*- coding: utf-8 -*-
{
    "name": "Attandance On Payroll",
    "version": "1.01",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "LGPL-3",
    "category": "Payroll",
    "website": "http://fujicon-japan.com",
    "depends": ["hr_payroll","hr","hr_attendance"],
    "data": [
             'data/data_salary.xml',
             'data/security.xml',
             'views/payslip_view.xml',
             'wizard/mass_approve_view.xml'

             
             ],
    'installable': True,
    'auto_install': False,
}