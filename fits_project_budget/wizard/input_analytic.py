from odoo import api, models, fields, tools, _

class InputAnalytic(models.TransientModel):
    _name = "input.analytic.wizard"
    _description = "Input Analytic Budget Project"
    
    
    analytic_account_id = fields.Many2one('account.analytic.account', 'Analytic Account/ Project', required=True)

    
    @api.model
    def default_get(self, fields):
        res = super(InputAnalytic, self).default_get(fields)
        project_budget = self.env['fits.project.budget'].browse(self.env.context.get('active_id'))
        res['analytic_account_id'] = project_budget.analytic_account_id.id
        
        return res
    
    
    @api.multi
    def input_analytic(self):
        project_budget = self.env['fits.project.budget'].browse(self.env.context.get('active_id'))
        for budget in project_budget :
            budget.write({'analytic_account_id': self.analytic_account_id.id})
            budget.action_budget_done()
                     
            
                 

        return {'type': 'ir.actions.act_window_close'}