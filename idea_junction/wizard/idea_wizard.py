# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError

class idea_wizard(models.TransientModel):
    _name = 'idea.wizard'
    _description = 'Idea Wizard'
    _rec_name = 'comments'
    
    comments = fields.Text('Comments')
    rating = fields.Selection([('0','0'),('1','1'),('2','2'),('3','3'),('4','4'),('5','5')], string='Rating', default='0')
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')
    
    @api.multi
    def submit(self):
        ''' Method called when clicked on Submit in the wizard.
            Increment the No of Votes by 1 and updates the Tracking History.
        '''
        idea_obj = self.env['idea.junction'].browse(self.env.context['active_id'])
        emp_obj = self.env['hr.employee'].search([('user_id','=',self.env.user.id)], limit=1) or False
        comment_line = {'employee_id':self.env.user.id,'department_id':emp_obj and emp_obj.department_id.id or False,'comments':self.comments,'rating':self.rating,'attachment_ids':[(6,0,self.attachment_ids.ids)]}
        idea_obj.write({'no_of_votes':idea_obj.no_of_votes + 1,'check_invisible':True, 'comment_ids':[(0,0,comment_line)]})
        try:
            body = "<p><font class='bg-info' style='background-color:rgb(217, 237, 247);'>A Vote from %s"%(str(self.env.user.name))+"</font></p><br/><h4 style='margin-left:0px;margin-right:0px;font-size:inherit;margin-bottom:4px;margin-top:0px;color:inherit;line-height:1.1;font-weight:bold;font-family:inherit;'><font class='bg-danger' style='background-color:rgb(242, 222, 222);'>Rating: %s"%(str(self.rating))+"</font></h4><h4 style='margin-left:0px;margin-right:0px;font-size:inherit;margin-bottom:4px;margin-top:0px;color:inherit;line-height:1.1;font-weight:bold;font-family:inherit;'><font class='bg-danger' style='background-color:rgb(242, 222, 222);'>Comments: %s"%(self.comments and str(self.comments) or '')+"</font></h4>"
            self.env['mail.message'].create({'model':'idea.junction', 'res_id':idea_obj.id, 'author_id':self.env.user.partner_id.id, 'subject':'Vote From '+self.env.user.name, 'body':body})
        except Exception as e:
            pass
        return{
            'type':'ir.actions.act_window',
            'name':'Thanks',
            'res_model':'idea.wizard',
            'view_id':self.env.ref('idea_junction.idea_wizard_greetings_form').id,
            'view_mode':'form',
            'target':'new'}  
            
    @api.multi
    def ok(self):
        ''' Method called from the button action 'Ok' on Greetings wizard.'''
	return {
            'type': 'ir.actions.client',
            'tag': 'reload'
}
