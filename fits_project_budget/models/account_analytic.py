from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AccountAnalyticAccount(models.Model):
    _inherit = "account.analytic.account"
    
    
    @api.depends(
        'expected_internal_manpower',
        'expected_external_manpower',
        'expected_external_facilities',
        'realized_internal_manpower',
        'realized_external_manpower',
        'realized_external_facilities')
    def _results_budget(self):
        for analytic_account in self:
            expected_internal_manpower = analytic_account.expected_internal_manpower
            expected_external_manpower = analytic_account.expected_external_manpower
            expected_external_facilities = analytic_account.expected_external_facilities
            expected_other = analytic_account.expected_other
            realized_internal_manpower = analytic_account.realized_internal_manpower
            realized_external_manpower = analytic_account.realized_external_manpower
            realized_external_facilities = analytic_account.realized_external_facilities
            realized_other_practical = analytic_account.realized_other_practical
            br_internal_manpower = expected_internal_manpower - realized_internal_manpower
            br_external_manpower = expected_external_manpower - realized_external_manpower
            br_external_facilities = expected_external_facilities - realized_external_facilities
            br_other_practical = expected_other - realized_other_practical
            analytic_account.result_internal_manpower = br_internal_manpower
            analytic_account.result_external_manpower = br_external_manpower
            analytic_account.result_external_facilities = br_external_facilities
            analytic_account.result_other_practical = br_other_practical
    
    expected_internal_manpower = fields.Monetary(string='Expected Timesheet')
    expected_external_manpower = fields.Monetary(string='Expected Vendor Bill')
    expected_external_facilities = fields.Monetary(string='Expected Expense Repots')
    expected_other = fields.Monetary(string='Expected Other')
    realized_internal_manpower = fields.Monetary(compute='_reaziled_budget', string='Timesheet')
    realized_external_manpower = fields.Monetary(compute='_reaziled_budget', string='Vendor Bill')
    realized_external_facilities = fields.Monetary(compute='_reaziled_budget', string='Expense Reports')
    realized_other_practical = fields.Monetary(compute='_reaziled_budget', string='Other Practical')
    result_internal_manpower = fields.Monetary(compute='_results_budget',
                               store=False,string='Result Timesheet')
    result_external_manpower = fields.Monetary(compute='_results_budget',
                               store=False,string='Result Vendor Bill')
    result_external_facilities = fields.Monetary(compute='_results_budget',
                               store=False,string='Result Expense Reports')
    result_other_practical = fields.Monetary(compute='_results_budget',
                               store=False,string='Result Other Practical')
    
    
    @api.one
    def _reaziled_budget(self):
        budget = self.env['fits.project.budget'].search([('analytic_account_id','=',self.id)])
        for b in budget :
            self.realized_internal_manpower = b.total_practical_internal * -1
            self.realized_external_manpower = b.other_external * -1
            self.realized_external_facilities = b.total_practical_facilities * -1
            self.realized_other_practical =  b.total_other * -1
            
            
    @api.multi
    def _budget_count(self):
        for each in self:
            budget_ids = self.env['fits.project.budget'].search([('analytic_account_id', '=', each.id)])
            each.budget_count = len(budget_ids)

    @api.multi
    def budget_view(self):
        self.ensure_one()
        domain = [
            ('analytic_account_id', '=', self.id)]
        return {
            'name': _('Project Budget'),
            'domain': domain,
            'res_model': 'fits.project.budget',
            'type': 'ir.actions.act_window',
            'view_id': False,
            'view_mode': 'tree,form',
            'view_type': 'form',
            'help': _('''<p class="oe_view_nocontent_create">
                           Click to Create for Project Budget
                        </p>'''),
            'limit': 80,
            'context': {'default_analytic_account_id': self.id}
        }

    budget_count = fields.Integer(compute='_budget_count', string='Project Budget')
    budget_ids = fields.One2many(string="Project Budget",comodel_name='fits.project.budget',
                                   inverse_name='analytic_account_id')
    project_categ       = fields.Selection([('internal', 'Internal'),('external', 'External')], 
                                        string='Project Category', required=False)
    
    
    
class ProjectProject(models.Model):
    _inherit = "project.project"
    
    @api.multi
    def show_project(self):
        action = self.env.ref('project.open_view_project_all_config')
        result = action.read()[0]
        result.pop('id', None)
        result['context'] = {}
        result['domain'] = [('id', '=', self.id)]
        bc_ids = sum([self.id])
        if bc_ids:
            res = self.env.ref('project.edit_project', False)
            result['views'] = [(res and res.id or False, 'form')]
            result['res_id'] = bc_ids or False
        return result
    
    
    
    @api.multi
    def _budget_project_count(self):
        for each in self:
            budget_ids = self.env['fits.project.budget'].search([('analytic_account_id', '=', each.analytic_account_id.id)])
            each.budget_project_count = len(budget_ids)

    @api.multi
    def budget_project_view(self):
        self.ensure_one()
        domain = [
            ('analytic_account_id', '=', self.analytic_account_id.id)]
        return {
            'name': _('Project Budget'),
            'domain': domain,
            'res_model': 'fits.project.budget',
            'type': 'ir.actions.act_window',
            'view_id': False,
            'view_mode': 'tree,form',
            'view_type': 'form',
            'help': _('''<p class="oe_view_nocontent_create">
                           Click to Create for Project Budget
                        </p>'''),
            'limit': 80,
            'context': {'default_analytic_account_id': self.analytic_account_id.id}
        }

    budget_project_count = fields.Integer(compute='_budget_project_count', string='Project Budget')
    budget_project_ids = fields.One2many(string="Project Budget",comodel_name='fits.project.budget',
                                   inverse_name='analytic_account_id')
    
class AccountAnalyticLIne(models.Model):
    _inherit = "account.analytic.line"
    
    project_categ = fields.Selection([('internal', 'Internal'),('external', 'External')], 
                                        related='account_id.project_categ', string='Project Category', readonly=True, copy=False, store=True)
    
            
           
    
    

       
     
     
    