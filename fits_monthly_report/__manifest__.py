# -*- coding: utf-8 -*-
{
    "name": "Timesheet - Monthly Report",
    "version": "1.01",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "LGPL-3",
    "category": "Timesheet",
    "website": "http://fujicon-japan.com",
    "depends": ["hr_timesheet","hr_holidays","idea_junction","project","asa_project",
                 "mail","hr","hr_attendance"],
    "data": [
             'report/report_monthly.xml',
             'wizard/monthly_wizard.xml',
             'views/summary.xml',
             'views/message_report_view.xml',
             'wizard/message_report_wizard_view.xml',
             'security/ir.model.access.csv',
              
             ],
    'installable': True,
    'auto_install': False,
}
