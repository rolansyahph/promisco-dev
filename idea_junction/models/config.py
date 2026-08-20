# -*- coding: utf-8 -*-
from openerp import api, fields, models
from openerp.exceptions import ValidationError

class idea_config(models.Model):
    _name = 'idea.config'
    _description = 'Idea Configuration'
    _rec_name = 'default_active'
    
    @api.model
    def default_get(self, fields):
        ''' Returns the value as True if the Idea Junction has create access Else False.'''
        ret = super(idea_config, self).default_get(fields)
        found = self.env['idea.junction'].search([('create_idea','=',True)]) or False
        try:
            self.env.cr.execute("SELECT default_active, email_notification FROM idea_config ORDER BY write_date DESC LIMIT 1")
            res = self.env.cr.fetchall()
            prev_rec1, prev_rec2 = res and (res[0][0], res[0][1]) or (False, False)
        except Exception:
            prev_rec1, prev_rec2 = False, False
        if found or prev_rec1:
            ret.update({'default_active':True, 'email_notification':prev_rec2})
        else:
            ret.update({'default_active':False, 'email_notification':prev_rec2})        
        return ret        
            
    default_active = fields.Boolean('Allowed to Create & Post Ideas')
    email_notification = fields.Boolean('Send Email to all Employees')
    
    @api.multi
    def apply(self):
        ''' Method called from the button Apply. 
            And send the Email Notifications to all the Employees when Email Notifications are active.
            Hides/unhides the Create button of Idea Junction.3
        '''
        self.env.cr.execute("DELETE FROM idea_config where id != %s"%(self.id))
        all_idea_objs = self.env['idea.junction'].search([]) or False
        all_idea_objs and all_idea_objs.write({'create_idea':self.default_active})
        template_select =  {True:'idea_junction.template_settings_idea_activated', False:'idea_junction.template_settings_idea_inactive'}
        template_obj =self.env.ref(template_select[self.default_active]) or False
        if self.email_notification and template_obj:
            for obj in self.env['hr.employee'].search([]):
                if obj.user_id and obj.work_email:
                    template_obj.send_mail(obj.id)
        return{
            'type':'ir.actions.act_window',
            'name':'Changes Applied ',
            'res_model':'idea.wizard',
            'view_id':self.env.ref('idea_junction.idea_wizard_settings_form').id,
            'view_mode':'form',
            'target':'new'}         
    
    @api.multi
    def toggle_active(self):
        ''' Method called when made active/inactive the Email Notifications. '''
        if self.email_notification:
            self.write({'email_notification':False})
        else:
            self.write({'email_notification':True})
        return True