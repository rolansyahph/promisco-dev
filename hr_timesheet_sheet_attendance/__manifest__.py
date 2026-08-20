{
    'name': 'HR Timesheet Sheet Attendance',
    'version': '11.0.0.0.0',
    'category': 'Human Resources',
    'sequence': 80,
    'license': 'AGPL-3',
    "author": "BizzAppDev, "
    "Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/hr-timesheet/",
    'depends': [
        'hr_attendance',
        'hr_timesheet_sheet'
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_timesheet_sheet_view.xml',
        'views/hr_attendance_view.xml',
        'views/hr_timesheet_attendance_config_settings_views.xml',
    ],
    'installable': True,
    'auto_install': False,
}
