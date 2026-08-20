from odoo import api, fields, models, _


class Project(models.Model):
    _inherit = 'project.project'
    
    
    
    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        args = args or []
        recs = self.browse()
        if name:
            recs = self.search([('code', '=like', name + "%")] + args,
                               limit=limit)
            if not recs:
                recs = self.search([('name', operator, name)] + args,
                                   limit=limit)
        else:
            recs = self.search(args, limit=limit)
        return recs.name_get()

    @api.one
    def name_get(self):
        return (self.id, self._get_full_name()[0])


    @api.one
    def _get_full_name(self):
        if self.code:
            return '['+self.code +'] '+self.name
        return self.name


    
    
#     @api.onchange('name')
#     def project_id_onchange(self):
#         if self.name:
#             nama = self.name[0:5]
#             seq = self.env['ir.sequence'].next_by_code('project.project')
#             print '=============nama========', nama 
#             self.code = nama+seq
         
         
class AccountAnalyticCode(models.Model):
    _inherit = 'account.analytic.account'   
     
    code = fields.Char(string='Reference', index=True, track_visibility='onchange', required= True)
    
    
    