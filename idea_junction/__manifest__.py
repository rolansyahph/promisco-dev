# -*- coding: utf-8 -*-
{
    'name': 'HR Idea Junction',
    'version': '1.1',
    'category': 'Human Resources',
    'summary': 'Idea Junction, Settings to Allow Creation',
    'description': """
Post your Ideas and receive the votings and comments
----------------------------------------------------
The Employees in an organization/company can post/express their ideas where they can receive the votings.
Before the Idea released out, it has to go through the approval of their managers(Approval/Rejectance). 
Manager can opt for an Email notification to send for all the employees before approving the Idea.
Once an Idea been approved it is ready to receive votes from the all the employees. 
Finally the idea can be closed by the one who posted the idea.                    
""",
    'author': 'KTree Computer Solutions India (P) Ltd',
    'website': 'http://ktree.com/',
    'images': ['images/main-screenshot.png'],
    'depends': ['base', 'mail', 'hr', 'hr_contract'],
    'data': ['security/res_groups.xml',
             'views/idea_junction_view.xml',
             'views/config_view.xml',
             'views/email_template.xml',
             'wizard/idea_wizard_view.xml',
             'security/ir.model.access.csv'],
    'demo': [],
    'test': [],
    'installable': True,
    'auto_install': False,
    'application': True,
    'price':35.00, 
    'currency':'EUR',
    'license':'AGPL-3'    
}
