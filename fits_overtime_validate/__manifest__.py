{
    "name": "HR Overtime - Validate by Star Date Request",
    "version": "1.02",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "LGPL-3",
    "category": "Human Resources",
    "website": "http://fujicon-japan.com",
    "depends": ['hr', 'hr_payroll','hr_overtime_request','analytic','sale_timesheet'],
    "data": ['security/ir.model.access.csv',
             'views/hr_overtime_view.xml',
             'views/koefisien_view.xml',
             'wizard/mass_analytic_view.xml',
             'wizard/mass_analytic_cost2_view.xml'
             ],
    'installable': True,
    'auto_install': False,
}
