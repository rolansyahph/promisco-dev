{
    "name": "Attandance - Import Attandance dari Fingerprint modif for promisco",
    "version": "1.01",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "LGPL-3",
    "category": "HR",
    "website": "http://fujicon-japan.com",
    "depends": ["hr","hr_attendance"],
    "data": ['security/ir.model.access.csv',
             'views/hr_attandance_view.xml',
             'wizard/import_attandance_view.xml'
             ],
    'installable': True,
    'auto_install': False,
}