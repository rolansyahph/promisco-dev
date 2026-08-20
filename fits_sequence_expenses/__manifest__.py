{
    "name": "Expenses - Generate Expense Report Summary automatic ",
    "version": "1.01",
    "author": "Fits! Team - by PT.Fujicon Priangan Perdana",
    "license": "",
    "category": "Human Resources",
    "website": "http://fujicon-japan.com",
    "depends": ['hr_expense','project'],
    "data": [
             'views/hr_expense_view.xml',
             #'views/project_view.xml',
             'data/expense_sequence.xml'
             ],
    'installable': True,
    'auto_install': False,
}