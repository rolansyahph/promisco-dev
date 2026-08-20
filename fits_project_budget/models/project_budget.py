from odoo import api, fields, models, _
from odoo.tools import ustr
from odoo.exceptions import UserError


class ProjectBudget(models.Model):
    _name = "fits.project.budget"
    _description = "Project Budget"
    _inherit = ['mail.thread']
    
    @api.depends('internal_budget_line.subtotal_internal')
    def _total_amount_internal(self):
        for budget in self :
            for line in budget.internal_budget_line :
                budget.total_amount_internal += line.subtotal_internal
            
    @api.depends('internal_budget_line.practical_amount')
    def _compute_practical_internal(self):
        for budget in self :
            for line in budget.internal_budget_line :
                budget.total_practical_internal += line.practical_amount
            
    @api.depends('total_amount_internal', 'total_practical_internal')
    def _compute_total_internal(self):
        for line in self :
            line.total_internal = line.total_amount_internal + line.total_practical_internal
            
    @api.depends('external_budget_line.subtotal_external')
    def _total_amount_external(self):
        for budget in self :
            for line in budget.external_budget_line :
                budget.total_amount_external += line.subtotal_external
            
    @api.multi
    def _compute_practical_external(self):
        for budget in self :
            for line in budget.external_budget_line :
                    budget.other_external += line.practical_amount
    
    @api.depends('total_amount_external', 'other_external')
    def _compute_total_external(self):
        for line in self :
            line.total_external = line.total_amount_external + line.other_external
            
    @api.depends('facilities_budget_line.subtotal_amount')
    def _total_amount_facilities(self):
        for budget in self :
            for line in budget.facilities_budget_line:
                budget.total_amount_facilities += line.subtotal_amount
            
    @api.depends('facilities_budget_line.practical_amount')
    def _compute_practical_facilities(self):
        for budget in self :
            for line in budget.facilities_budget_line :
                budget.total_practical_facilities += line.practical_amount
            
    @api.depends('total_practical_facilities','other_external')
    def _compute_other_practical(self):
        for line in self:
            result = 0.0
            account = line.analytic_account_id.id
            
            if account :
                self.env.cr.execute("""
                    SELECT SUM(amount)
                    FROM account_analytic_line
                    WHERE account_id = %s and amount < 0 and product_id IS NOT NULL """,(account,))
                result = self.env.cr.fetchone()[0] or 0.0
            amount = result * -1
            facilities_practical = line.total_practical_facilities * -1
            hasil = (amount - facilities_practical + line.other_external) * -1
            line.other_facilities = hasil
            
    @api.depends('total_practical_internal')
    def _compute_other_internal(self):
        for line in self:
            result = 0.0
            account = line.analytic_account_id.id
            
            if account :
                self.env.cr.execute("""
                    SELECT SUM(amount)
                    FROM account_analytic_line
                    WHERE account_id=%s and product_id IS NULL """,
                   (account,))
                result = self.env.cr.fetchone()[0] or 0.0
            amount = result * -1    
            internal_practical = line.total_practical_internal
            line.other_internal = (amount + internal_practical) * -1
            
            
    @api.depends('other_facilities', 'other_internal')
    def _compute_total_other(self):
        for line in self :
            line.total_other = line.other_facilities + line.other_internal
    
    @api.depends('total_amount_facilities', 'total_practical_facilities')
    def _compute_total_facilities(self):
        for line in self :
            line.total_facilities = line.total_amount_facilities + line.total_practical_facilities
              
                
    @api.depends('total_amount_internal','total_amount_external','total_amount_facilities')
    def _total_budget(self):
        for budget in self :
            budget.total_budget = budget.total_amount_internal + budget.total_amount_external + budget.total_amount_facilities
            

    name = fields.Char('Project Budget Name', required=True, states={'done': [('readonly', True)]})
    analytic_account_id = fields.Many2one('account.analytic.account', 'Analytic Account/ Project', required=False)
    internal_budget_line = fields.One2many('budget.line.internal', 'fits_project_budget_id', 'Internal Manpower Lines',
        states={'done': [('readonly', True)]}, copy=True)
    external_budget_line = fields.One2many('budget.line.external', 'fits_project_budget_id', 'External Manpower Lines',
        states={'done': [('readonly', True)]}, copy=True)
    facilities_budget_line = fields.One2many('budget.line.facilities', 'fits_project_budget_id', 'External Facilities',
        states={'done': [('readonly', True)]}, copy=True)
    creating_user_id = fields.Many2one('res.users', 'Responsible', default=lambda self: self.env.user)
    date = fields.Date('Date', required=True, default=fields.Date.context_today, states={'done': [('readonly', True)]})
    state = fields.Selection([
        ('draft', 'Draft'),
        ('cancel', 'Cancelled'),
        ('confirm', 'Confirmed'),
        ('validate', 'Validated'),
        ('done', 'Done')
        ], 'Status', default='draft', index=True, required=True, readonly=True, copy=False, track_visibility='always')
    company_id = fields.Many2one('res.company', 'Company', required=True,
        default=lambda self: self.env['res.company']._company_default_get('fits.project.budget'))
    total_amount_internal = fields.Float(string='Total Amount', store=True, readonly=True, compute='_total_amount_internal')
    total_amount_external = fields.Float(string='Total Amount', store=True, readonly=True, compute='_total_amount_external')
    total_amount_facilities = fields.Float(string='Total Amount', store=True, readonly=True, compute='_total_amount_facilities') 
    total_budget = fields.Float(string='Total Budget', store=True, readonly=True, compute='_total_budget')   
    proposed_price = fields.Float('Proposed Price', states={'done': [('readonly', True)]})
    percen_royalty = fields.Float(string='Royalty (%)' , states={'done': [('readonly', True)]})
    royalty_amount = fields.Float(string='Royalty', store=True, compute='_get_royalty')
    percen_commision = fields.Float(string='Commision (%)', states={'done': [('readonly', True)]})
    commision_amount = fields.Float(string='Commision', store=True, compute='_get_commision')
    margin = fields.Float(string='Margin', store=True, readonly=True, compute='_total_margin')
    persen_margin = fields.Float(string='Margin (%)', compute='_get_persen_margin', store=True)
    total_practical_internal = fields.Float(compute='_compute_practical_internal', string='Total Pactical', readonly=True, store=False)
    total_internal = fields.Float(compute='_compute_total_internal', string='Total')
    other_external = fields.Float(compute='_compute_practical_external', string='Practical Amount')
    total_external = fields.Float(compute='_compute_total_external', string='Total')
    total_practical_facilities = fields.Float(compute='_compute_practical_facilities', string='Total Pactical')
    other_facilities = fields.Float(compute='_compute_other_practical', string='Other Vendor Bills & Expenses')
    total_facilities = fields.Float(compute='_compute_total_facilities', string='Total')
    other_internal = fields.Float(compute='_compute_other_internal', string='Other Timesheet')
    total_other = fields.Float(compute='_compute_total_other', string='Total Other Practical')
    
    
    
    
    @api.multi
    @api.depends('percen_royalty','proposed_price')
    def _get_royalty(self):
        if self.percen_royalty :
            amount = (self.percen_royalty/100) * self.proposed_price
            self.royalty_amount = amount

    @api.multi
    @api.depends('percen_commision','proposed_price')
    def _get_commision(self):
        if self.percen_commision :
            amount = (self.percen_commision/100) * self.proposed_price
            self.commision_amount = amount
            
    @api.depends('total_budget','royalty_amount','commision_amount', 'proposed_price' )
    def _total_margin(self):
        for m in self :
            m.margin = m.proposed_price - (m.total_budget + m.royalty_amount + m.commision_amount)
            
    @api.multi
    @api.depends('margin','proposed_price')
    def _get_persen_margin(self):
        if self.proposed_price :
            amount = (self.margin/self.proposed_price) * 100
            self.persen_margin = amount
            
    
    
    @api.multi
    def action_budget_confirm(self):
        if not self.analytic_account_id :
            raise UserError(_("You must select Analytic Account/ Project before Confirm....!!"))
        
        self.write({'state': 'confirm'})

    @api.multi
    def action_budget_draft(self):
        self.write({'state': 'draft'})

    @api.multi
    def action_budget_validate(self):
        analitic = self.env['account.analytic.account'].search([('id','=',self.analytic_account_id.id)])
        for ac in analitic:
            ac.expected_internal_manpower = self.total_amount_internal
            ac.expected_external_manpower = self.total_amount_external
            ac.expected_external_facilities = self.total_amount_facilities
            ac.expected_turnover = self.proposed_price
            ac.expected_costs = self.total_budget
             
        self.write({'state': 'validate'})

    @api.multi
    def action_budget_cancel(self):
        self.write({'state': 'cancel'})

    @api.multi
    def action_budget_done(self):
        self.write({'state': 'done'})
        
class BudgetLineInternal(models.Model):
    _name = "budget.line.internal"
    _description = "Budget Line Internal Manpower"
    
    
    @api.depends('internal_qty','rate_employee')
    def _compute_amount(self):
        for line in self:
            line.subtotal_internal = line.rate_employee * line.internal_qty
            

    fits_project_budget_id = fields.Many2one('fits.project.budget', ' Project Budget', ondelete='cascade', index=True, required=True)
    employee_id = fields.Many2one('hr.employee', string="Manpower", required=True)
    user_id = fields.Many2one('res.users', string="User", required=True)
    job_id = fields.Many2one(string='Job Title', related='employee_id.job_id', readonly=True)
    rate_employee = fields.Float('Rate (Hours)',required=True )
    internal_qty = fields.Float(string='Quantity', required=True, default=1.0)
    subtotal_internal = fields.Float(compute='_compute_amount', string='Subtotal Amount', readonly=True, store=True)
    practical_amount = fields.Float(compute='_compute_practical_amount', string='Practical Amount', digits=0, store=False)
    
    
    @api.multi
    def _compute_practical_amount(self):
        for line in self:
            result = 0.0
            account = line.fits_project_budget_id.analytic_account_id.id
            
            if not line.user_id :
                return
            
            if account :
                self.env.cr.execute("""
                    SELECT SUM(amount)
                    FROM account_analytic_line
                    WHERE account_id=%s and user_id=%s and product_id IS NULL """,
                (account, line.user_id.id))
                result = self.env.cr.fetchone()[0] or 0.0
            line.practical_amount = result
    
#     @api.multi
#     @api.onchange('user_id')
#     def user_id_change(self):
#         emp= self.env['hr.employee'].search([('user_id', '=', self.user_id.id)], limit=1)
#         if not emp :
#             raise UserError(_("User '%s' has no related Employee!") %(self.user_id.name))
#             
#         self.rate_employee = emp.timesheet_cost
#         self.employee_id = emp.employee_id.id
    
    
    @api.multi
    @api.onchange('employee_id')
    def employee_id_change(self):
        if self.employee_id :
            if not self.employee_id.user_id :
                return {'value':{'employee_id' :False,'rate_employee':False,'internal_qty' :False},'warning':{'title':'Warning','message':'Employee has no related User!'}}
                #raise UserError(_("Employee '%s' has no related User!") %(self.employee_id.name))
             
            self.rate_employee = self.employee_id.timesheet_cost
            self.user_id = self.employee_id.user_id.id
            
class BudgetLineExternal(models.Model):
    _name = "budget.line.external"
    _description = "Budget External Manpower"
    
    
    @api.depends('price_external','qty_external')
    def _compute_amount(self):
        for line in self:
            line.subtotal_external = line.price_external * line.qty_external
                      

    fits_project_budget_id = fields.Many2one('fits.project.budget', ' Project Budget', ondelete='cascade', index=True, required=True)
    product_id = fields.Many2one('product.product', string="Product", required=True)
    price_external = fields.Float('Unit Price',required=True )
    qty_external = fields.Float(string='Quantity', required=True, default=1.0)
    subtotal_external = fields.Float(compute='_compute_amount', string='Subtotal Amount', readonly=True, store=True) 
    practical_amount = fields.Float(compute='_compute_practical_amount', string='Practical Amount', digits=0)
    
    @api.multi
    def _compute_practical_amount(self):
        for line in self:
            result = 0.0
            account = line.fits_project_budget_id.analytic_account_id.id
            
            if account :
                self.env.cr.execute("""
                    SELECT SUM(amount)
                    FROM account_analytic_line
                    WHERE account_id=%s and product_id=%s""",
                (account, line.product_id.id))
                result = self.env.cr.fetchone()[0] or 0.0
            line.practical_amount = result
    
    @api.multi
    @api.onchange('product_id')
    def product_id_change(self):
        if self.product_id :
            self.price_external = self.product_id.list_price
            
class BudgetLineFacilities(models.Model):
    _name = "budget.line.facilities"
    _description = "Budget External Facilities"
    
    
    @api.depends('price_unit','qty')
    def _compute_amount(self):
        for line in self:
            line.subtotal_amount = line.price_unit * line.qty
                      

    fits_project_budget_id = fields.Many2one('fits.project.budget', ' Project Budget', ondelete='cascade', index=True, required=True)
    product_id = fields.Many2one('product.product', string="Product")
    coa_id = fields.Many2one('account.account', string="COA", required=True)
    description = fields.Char('Description',required=False )
    price_unit = fields.Float('Price Unit',required=True )
    qty = fields.Float(string='Quantity', required=True, default=1.0)
    subtotal_amount = fields.Float(compute='_compute_amount', string='Subtotal Amount', readonly=True, store=True) 
    practical_amount = fields.Float(compute='_compute_practical_amount', string='Practical Amount', digits=0)
    #practical_amount_copy = fields.Float(compute='_compute_practical_amount_new', string='Practical Amount Copy', digits=0)

    # @api.multi
    # def _compute_practical_amount(self):
    #     for line in self:
    #         result = 0.0
    #         account = line.fits_project_budget_id.analytic_account_id.id
    #
    #         if account :
    #             self.env.cr.execute("""
    #                 SELECT SUM(amount)
    #                 FROM account_analytic_line
    #                 WHERE account_id=%s and product_id=%s""",
    #             (account, line.product_id.id))
    #             result = self.env.cr.fetchone()[0] or 0.0
    #         line.practical_amount = result

    @api.multi
    def _compute_practical_amount(self):
        for line in self:
            result = 0.0
            account = line.fits_project_budget_id.analytic_account_id.id

            if account:
                if line.product_id:
                    self.env.cr.execute("""
                           SELECT SUM(amount)
                           FROM account_analytic_line
                           WHERE account_id=%s AND product_id=%s""",
                                        (account, line.product_id.id))
                    result = self.env.cr.fetchone()[0] or 0.0

                elif line.coa_id:
                    self.env.cr.execute("""
                           SELECT SUM(amount)
                           FROM account_analytic_line
                           WHERE account_id=%s AND general_account_id=%s""",
                                        (account, line.coa_id.id))
                    result = self.env.cr.fetchone()[0] or 0.0

                else:
                    result = 0.0
            line.practical_amount = result




    
    # @api.multi
    # @api.onchange('product_id')
    # def product_id_change(self):
    #     if self.product_id :
    #         self.price_unit = self.product_id.list_price
    #         self.description = self.product_id.name
        