{
    "name": "HR Custom View Employee",
    "version": "1.01",
    "author": "Fits! Team - by PT. Fujicon Priangan Perdana",
    "license": "",
    "category": "Human Resources",
    "website": "http://fujicon-japan.com",
    "depends": ['hr','hr_contract'],
    "data": [
             'security/ir.model.access.csv',
             'views/employee_view.xml',
             'views/capabilitas_view.xml',
             'views/employee_document_view.xml',
             'views/job_title_menu.xml',
             'report/biodata_report_view.xml',
             ],
    'installable': True,
    'auto_install': False,
}