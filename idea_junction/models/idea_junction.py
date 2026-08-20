# -*- coding: utf-8 -*-
from datetime import date, datetime
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from lxml import etree


######################## HR Ideas/Idea Junction ######################
class idea_junction(models.Model):
    _name = "idea.junction"    
    _description = "HR Idea Junction"
    _inherit = ['mail.thread', 'ir.needaction_mixin']   

    _order = "no_of_votes desc"
    
    @api.model
    def _needaction_domain_get(self):
        ''' For Showing a menu badge. Displays the records in 'Open' State.'''
        return [('state', '=', 'open')]    

    @api.multi
    def _get_approve_visible(self):
        ''' Computed method called for setting the Boolean field 'button_approve_visible'.
            Used to hide/unhide the Approve,Reject buttons.
            If the current login user is tagged to Employee and departments should be matched and should be in Department/HR Manager groups and State should be Waiting for Approval.
        ''' 
        users = self.env.ref('idea_junction.group_dept_manager').users + self.env.ref('hr.group_hr_manager').users
        user_ids = list(set([user.id for user in users]))
        emp_obj = self.env['hr.employee'].search([('user_id','=',self.env.user.id)], limit=1) or False      
        for obj in self:
            visible = False
            try:
                if obj.state=='approval_pending' and emp_obj and emp_obj.department_id and emp_obj.manager:
                    if obj.department_id.id == emp_obj.department_id.id and self.env.user.id in user_ids:
                        visible = True
            except Exception:
                pass
            obj.button_approve_visible = visible
            obj.idea_admin = self.env.user.id == obj.employee_id.id
                                                    
    @api.model
    def _get_department(self):
        '''Method to set the department of the current logged in user. User must be tagged to the Employee(As Related user).'''  
        emp_obj = self.env['hr.employee'].search([('user_id','=',self.env.user.id)], limit=1) or False
        if not emp_obj:
            raise ValidationError('The current user is not tagged as a related user in Employee Master. Please contact Administrator for the same.')
        else:
            if not emp_obj.department_id:
                raise ValidationError('No department tagged to this User.')
            return emp_obj.department_id.id    
        
    name = fields.Char('Idea Title')
    department_id = fields.Many2one('hr.department','Department',readonly = True, default=_get_department)
    employee_id = fields.Many2one('res.users','Responsible Person',readonly = True, default=lambda self: self.env.user.id)
    email_notification = fields.Boolean('Email Notification', default=True)
    company_id = fields.Many2one('res.company','Company',readonly = True, default=lambda self: self.env.user.company_id.id)
    state = fields.Selection([('draft','Draft'),
                              ('approval_pending','Approval Pending'),
                              ('open','Open'),
                              ('close','Closed'),
                              ('rejected','Rejected')], string = 'Status', default="draft", readonly=True)
    no_of_votes = fields.Integer('Total Votes',readonly = True)
    date_created = fields.Date('Created On',readonly = True, default=date.today().strftime("%Y-%m-%d"))
    year_created = fields.Char('Year created', default = date.today().strftime('%Y'))
    date_closed = fields.Date('Closed On',readonly = True)
    idea_details = fields.Text('Idea Details')
    create_idea = fields.Boolean('Allowed to Create Idea')
    check_invisible = fields.Boolean('',default=False)
    comment_ids = fields.One2many('idea.comment.lines','idea_id', 'Comments Tracked')
    button_approve_visible = fields.Boolean(compute = _get_approve_visible, string='Approve Request')
    idea_admin = fields.Boolean(compute = _get_approve_visible, string='Is the Current Login User who created the Idea')

    
    @api.model
    def fields_view_get(self, view_id=None, view_type=False, toolbar=False, submenu=False):
        ''' Method overridden for hiding the Create Button on the form based on the config. '''
        res = super(idea_junction, self).fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)        
        config_obj = self.env['idea.config'].search([], limit=1, order='id desc') or False
        if not config_obj or not config_obj.default_active:
            if res.has_key('arch') and view_type == 'form':
                doc = etree.XML(res['arch'])
                for node in doc.xpath("//form[@string='Idea Junction']"):
                    node.set('create', "false")
                    res['arch'] = etree.tostring(doc)  
            if res.has_key('arch') and view_type == 'tree':
                doc = etree.XML(res['arch'])
                for node in doc.xpath("//tree[@string='Idea Junction']"):
                    node.set('create', "false")
                    res['arch'] = etree.tostring(doc)  
            if res.has_key('arch') and view_type == 'kanban':
                doc = etree.XML(res['arch'])
                for node in doc.xpath("//kanban[@string='Idea Junction']"):
                    node.set('create', "false")
                    res['arch'] = etree.tostring(doc)                     
        return res
    
    
    @api.model
    def create(self, vals):
        ''' Method overridden to check whether the department field is set/not.'''
        if vals.has_key('department_id') and not vals['department_id']:
            raise ValidationError('No department tagged to the Responsible Person.')
        return super(idea_junction, self).create(vals)
    
    @api.multi
    def post_the_idea(self):
        ''' Method called when the user posted the Idea. 
            Sends the email to the Company managers if Email Notification is set. 
            And change the state to 'Approval Pending'
        '''
        if not self.env['hr.employee'].search([('user_id','=',self.employee_id.id)]) or False:
            raise ValidationError('The User need to have an employee tagged to it. Please contact administrator for the same.')
        self.state = 'approval_pending'
        try:
            template_obj =self.env.ref('idea_junction.template_idea_approval') or False
            if self.email_notification and template_obj:
                users = self.env.ref('idea_junction.group_dept_manager').users + self.env.ref('hr.group_hr_manager').users
                user_ids = list(set([user.id for user in users]))
		#Version 1.2 KTtree
                emp_objs = self.env['hr.employee'].search([('company_id','=',self.company_id.id),('manager','=',True),('user_id','in',user_ids),('department_id','=',self.department_id.id)])
                for obj in emp_objs:
                    if obj.user_id and obj.work_email:
                        template_obj.with_context({'emp_name':self.employee_id.name, 'name':self.name, 'date_created':datetime.strptime(str(self.create_date),'%Y-%m-%d').strftime('%d/%m/%Y')}).send_mail(obj.id)
		#Ends
        except Exception as e:
            raise ValidationError("An Error occured while sending the Mail. Details: %s"%(repr(e)))
        
    @api.multi
    def approve_the_idea(self):
        ''' Method called when the manager approves the Idea.
            Sends the email to all the Company related employees if Email Notification is set. 
            And change the state to 'Open'.
        '''        
        if not self.env['hr.employee'].search([('user_id','=',self.employee_id.id)]) or False:
            raise ValidationError('The User need to have an employee tagged to it. Please contact administrator for the same.')        
        self.write({'state':'open'})
        try:
            template_obj =self.env.ref('idea_junction.template_idea_approved_opened') or False
            if self.email_notification and template_obj:
                emp_objs = self.env['hr.employee'].search([('company_id','=',self.company_id.id)])
                for obj in emp_objs:
                    if obj.user_id and obj.work_email:
                        template_obj.with_context({'emp_name':self.employee_id.name, 'name':self.name}).send_mail(obj.id)
        except Exception as e:
            raise ValidationError("An Error occured while sending the Mail. Details: %s"%(repr(e)))                        
        
        
        
    @api.multi
    def reject_the_idea(self):
        ''' Method called when clicked on Reject the Idea button.
            Sends the Email Notification to the Responsible Person if Email Notification is set. 
            And change the state to 'Rejected'.
        '''
        if not self.env['hr.employee'].search([('user_id','=',self.employee_id.id)]) or False:
            raise ValidationError('The User need to have an employee tagged to it. Please contact administrator for the same.')        
        self.state = 'rejected'
        try:
            template_obj =self.env.ref('idea_junction.template_idea_rejected') or False
            if self.email_notification and template_obj:
                template_obj.send_mail(self.id)
        except Exception as e:
            raise ValidationError("An Error occured while sending the Mail. Details: %s"%(repr(e)))          
        
    @api.multi
    def vote_the_idea(self):
        ''' Method called from the button action 'Vote the Idea'.
            Opens a wizard to enter Comments, Ratings, Attachments.
        '''
        
        if not self.env['hr.employee'].search([('user_id','=',self.employee_id.id)]) or False:
            raise ValidationError('The User need to have an employee tagged to it. Please contact administrator for the same.')        
        elif self.state == 'close':
            raise ValidationError('You cannot vote the Idea as it was already closed. Please refresh the page to see the change.')  
        elif self.env.user.id in [ob.employee_id.id for ob in self.comment_ids]:
            raise ValidationError('You have already voted!')            
        return{
            'type':'ir.actions.act_window',
            'name':'Vote the Idea',
            'res_model':'idea.wizard',
            'view_id':self.env.ref('idea_junction.idea_wizard_form').id,
            'view_mode':'form',
            'target':'new'}         
        
    @api.multi
    def close_idea(self):
        ''' Method called when clicked on the 'Close the Idea' button.  
            And change the state to 'Closed'. 
        '''
        if not self.env['hr.employee'].search([('user_id','=',self.employee_id.id)]) or False:
            raise ValidationError('The User need to have an employee tagged to it. Please contact administrator for the same.')        
        self.write({'state':'close', 'date_closed':date.today().strftime("%Y-%m-%d")})
                

    #Version 1.2 KTtree                
    @api.model
    def search(self, args=[], offset=0, limit=None, order=None, count=False):
        '''Method overridden to search the Max. voted record.'''
        context = self._context or {}
        
        if context.has_key('best'):
            self.env.cr.execute("select max(no_of_votes), id from idea_junction group by id;")
            res = self.env.cr.fetchall()
            if res:
                dic = {}
                for tup in res:
                    if tup[0]:
                        if tup[0] not in dic:
                            dic.update({tup[0]:[tup[1]]})
                        else:
                            dic[tup[0]].append(tup[1])
                if dic:
                    args += [('id','in',dic[max(dic.keys(), key=int)])]        
        return super(idea_junction, self).search(args=args, offset=offset, limit=limit, order=order, count=count)


    @api.multi
    def unlink(self):  
        '''Method to restrict the deletion of records other than Draft state. '''
        for obj in self:
            if obj.employee_id.id <> self.env.user.id:
                raise ValidationError("You cannot delete the other user's idea !")
            elif obj.state != 'draft':
                raise ValidationError('You cannot delete a idea which is not in draft state !')
            
        return super(idea_junction, self).unlink()                
    
    
class idea_comment_lines(models.Model):
    _name = 'idea.comment.lines'
    _description = 'Idea Comments tracked'
    _rec_name = 'employee_id'
    
    employee_id = fields.Many2one('res.users', 'Employee')
    department_id = fields.Many2one('hr.department','Department')
    comments = fields.Text('Comments')
    rating = fields.Selection([('0','0'),('1','1'),('2','2'),('3','3'),('4','4'),('5','5')], string='Rating', default='0')
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')
    idea_id = fields.Many2one('idea.junction', 'Idea Id', ondelete='cascade')
    
        
