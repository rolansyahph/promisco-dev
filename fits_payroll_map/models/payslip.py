import time
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models, _, SUPERUSER_ID
from odoo.exceptions import UserError, ValidationError

class Payslip(models.Model):
    _inherit = "hr.payslip"
    
    date_from = fields.Date(string='Date From', readonly=True, required=True,
        default=str(datetime.now()+ relativedelta(months=-1, day=21)), states={'draft': [('readonly', False)]})
    date_to = fields.Date(string='Date To', readonly=True, required=True,
         default=time.strftime('%Y-%m-20'),
        states={'draft': [('readonly', False)]})
    kehadiran = fields.Integer('Kehadiran', states={'done': [('readonly', True)]})
    lbh_awal = fields.Integer('PLA', states={'done': [('readonly', True)]})
    terlambat = fields.Integer('Terlambat', states={'done': [('readonly', True)]})
    hari_calendar = fields.Integer('Workday', states={'done': [('readonly', True)]})
    public_holiday = fields.Integer('Public Holiday', states={'done': [('readonly', True)]})
    leave = fields.Integer('Total Leave', states={'done': [('readonly', True)]})
    alpha = fields.Integer('Alpha', states={'done': [('readonly', True)]})
    masuk = fields.Integer('Kehadiran', states={'done': [('readonly', True)]})
    holiday = fields.Integer('Public Holiday', states={'done': [('readonly', True)]})
    devisi_id = fields.Many2one('hr.employee.devisi', string='Devisi', required=True)
    department_id = fields.Many2one('hr.department', string='Department', required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('verify', 'Waiting'),
        ('done', 'Done'),
        ('finish', 'Finish'),
        ('cancel', 'Rejected'),
    ], string='Status', index=True, readonly=True, copy=False, default='draft',
        help="""* When the payslip is created the status is \'Draft\'
                \n* If the payslip is under verification, the status is \'Waiting\'.
                \n* If the payslip is confirmed then status is set to \'Done\'.
                \n* When user cancel payslip the status is \'Rejected\'.""")
    
    
    @api.multi
    def finish(self):
        self.write({'state': 'finish'}) 
    
    @api.onchange('struct_id')
    def onchange_struktur(self):
        if self.struct_id :
            current_user = self.env.user
            manager_group = 'hr_payroll.group_hr_payroll_manager'
            flag = current_user.has_group(manager_group)
            print '=============flag==========', flag
            if not flag :  
                if self.struct_id.created_payslip.id != self.env.user.id :
                    raise UserError(_("Can't Create Payslip %s") %(self.employee_id.name))
                
                
       
    
    
    
    @api.model
    def get_worked_day_lines(self, contract_ids, date_from, date_to):
        """
        @param contract_ids: list of contract id
        @return: returns a list of dict containing the input that should be applied for the given contract between date_from and date_to
        """
        def was_on_leave(employee_id, datetime_day):
            day = fields.Date.to_string(datetime_day)
            return self.env['hr.holidays'].search([
                ('state', '=', 'validate'),
                ('employee_id', '=', employee_id),
                ('type', '=', 'remove'),
                ('date_from', '<=', day),
                ('date_to', '>=', day)
            ], limit=1).holiday_status_id.name

        res = []
        print '========================b==================='
        #fill only if the contract as a working schedule linked
        for contract in self.env['hr.contract'].browse(contract_ids).filtered(lambda contract: contract.working_hours):
            attendances = {
                 'name': _("Normal Working Days paid at 100%"),
                 'sequence': 1,
                 'code': 'Work100',
                 'number_of_days': 0.0,
                 'number_of_hours': 0.0,
                 'contract_id': contract.id,
            }
            
            lebih_hadir = {
                 'name': _("Lebih Hadir"),
                 'sequence': 2,
                 'code': 'LBHH',
                 'number_of_days': 0.0,
                 'number_of_hours': 0.0,
                 'contract_id': contract.id,
            }
            
            #obj_shift = self.env['hr.contract.detail']
            leaves = {}
            day_from = fields.Datetime.from_string(date_from)
            day_to = fields.Datetime.from_string(date_to)
            nb_of_days = (day_to - day_from).days + 1
            for day in range(0, nb_of_days):
                print '======================c======================='
                #menghitung lembur
                employee_id = contract.employee_id.id

          
                working_hours_on_day = contract.working_hours.working_hours_on_day(day_from + timedelta(days=day))
                print '=======================leave===============',working_hours_on_day
                if working_hours_on_day:
                    #the employee had to work
                    leave_type = was_on_leave(employee_id, day_from + timedelta(days=day))
                    print '=========leave emp===================', leave_type
                    if leave_type:
                        #if he was on leave, fill the leaves dict
                        if leave_type in leaves:
                            leaves[leave_type]['number_of_days'] += 1.0
                            leaves[leave_type]['number_of_hours'] += working_hours_on_day
                        else:
                            leaves[leave_type] = {
                                'name': leave_type,
                                'sequence': 6,
                                'code': leave_type,
                                'number_of_days': 1.0,
                                'number_of_hours': working_hours_on_day,
                                'contract_id': contract.id,
                            }
                    else:
                        #add the input vals to tmp (increment if existing)
                        attendances['number_of_days'] += 1.0
                        attendances['number_of_hours'] += working_hours_on_day
 
            leaves = [value for key, value in leaves.items()]
            res += [attendances] + leaves +[lebih_hadir]
           
        return res
    
    
    def compute_attd(self, contract_id, date_from, date_to):
        if not contract_id:
            return {}
        
        
        day = datetime.strptime(date_from,'%Y-%m-%d').strftime("%Y-%m-%d 00:00:00")
        day2 = datetime.strptime(date_to,'%Y-%m-%d').strftime("%Y-%m-%d 24:00:00")
        
        date_f = fields.Datetime.from_string(date_from)
        year = int(date_f.year)
        date_t = fields.Datetime.from_string(date_to)
        terlambat = 0 
        lbh_awal = 0 
        kehadiran = 0
        tot_leave = 0
        hr_kalender = 0
        masuk = 0
        
        if self.contract_id :
            emp = self.contract_id.employee_id
            obj_att = self.env['hr.attendance'].search([('employee_id','=',emp.id), ('check_in','>=', day), 
                                                                 ('check_out','<=',day2)])
                   
            for att in obj_att :
                terlambat += att.lambat_int
                lbh_awal += att.pla_int
            
            kehadiran += len(obj_att)
            
        #Calculate WorkDay
        contract_ids = self.contract_id.id
        for contract in self.env['hr.contract'].browse(contract_ids).filtered(lambda contract: contract.working_hours):     
            day_from = fields.Datetime.from_string(date_from)
            day_to = fields.Datetime.from_string(date_to)
            nb_of_days = (day_to - day_from).days + 1
            for day in range(0, nb_of_days):
                working_hours_on_day = contract.working_hours.working_hours_on_day(day_from + timedelta(days=day))
                if working_hours_on_day:
                    hr_kalender += 1.0
                    #Calculate Kehadiran
                    real_working_hours_on_day = self.env['hr.attendance'].real_working_hours_on_day(emp.id, day_from + timedelta(days=day))
                    if real_working_hours_on_day >= 0.000000000000000001 :
                        masuk += 1.0
                    
                
                
        #Calculate Leave
        leave_obj=self.env['hr.holidays'].search([('employee_id','=',emp.id), ('date_from','>=', date_from), 
                                                             ('date_to','<=',date_to),('state','=','validate')])

        for x in leave_obj :
            tot_leave += x.number_of_days_temp
            
        
        
        #holiday
        holiday_obj=self.env['hr.holidays.public.line'].search([('year_id.year','=', year),('date','>=',date_f), 
                                                           ('date','<=',date_t)])
        
        holiday = len(holiday_obj)
        workday =  hr_kalender - holiday  
        
        #Alpha
        alpha = workday - masuk - tot_leave     
               
         
            
        return {
            'kehadiran': kehadiran,
            'terlambat': terlambat,
            'lbh_awal': lbh_awal,
            'hari_calendar': workday,
            'tot_leave': tot_leave,
            'leave': tot_leave,
            'alpha': alpha,
            'masuk': masuk,
            'holiday': holiday,
        }
        
        
    @api.onchange('employee_id', 'date_from', 'date_to')
    def onchange_employee(self):
        res = super(Payslip, self).onchange_employee()
        if self.contract_id:
            self.devisi_id = self.employee_id.devisi_id.id
            self.department_id = self.employee_id.department_id.id
            atts = self.compute_attd(self.contract_id, self.date_from, self.date_to)
            self.kehadiran = atts.get('kehadiran') or 0.0
            self.terlambat = atts.get('terlambat') or 0.0
            self.lbh_awal = atts.get('lbh_awal') or 0.0
            self.hari_calendar = atts.get('hari_calendar') or 0.0
            self.leave = atts.get('tot_leave') or 0.0
            self.alpha = atts.get('alpha') or 0.0
            self.masuk = atts.get('masuk') or 0.0
            self.holiday = atts.get('holiday') or 0.0
        return res
    
class HrPayslipLine(models.Model):
    _inherit = 'hr.payslip.line'
    
    devisi_id = fields.Many2one('hr.employee.devisi', string='Devisi', required=True)
    department_id = fields.Many2one('hr.department', string='Department', required=True)
    date = fields.Date(string='Date', required=True)
    
    @api.model
    def create(self, values):
        if 'employee_id' not in values or 'contract_id' not in values or 'devisi_id' not in values or 'department_id' not in values:
            payslip = self.env['hr.payslip'].browse(values.get('slip_id'))
            values['employee_id'] = values.get('employee_id') or payslip.employee_id.id
            values['devisi_id'] = values.get('devisi_id') or payslip.devisi_id.id
            values['department_id'] = values.get('department_id') or payslip.department_id.id
            values['date'] = values.get('date') or payslip.date_from
            values['contract_id'] = values.get('contract_id') or payslip.contract_id and payslip.contract_id.id
            if not values['contract_id']:
                raise UserError(_('You must set a contract to create a payslip line.'))
            if not values['devisi_id']:
                raise UserError(_('You must set a devisi to create a payslip line.'))
            if not values['department_id']:
                raise UserError(_('You must set a department to create a payslip line.'))
        return super(HrPayslipLine, self).create(values)
    
class HrPayrollStructure(models.Model):
    _inherit = 'hr.payroll.structure'
    
    created_payslip = fields.Many2one('res.users', string='Created Payslip By', required=True)
    
class HrSalaryRule(models.Model):
    _inherit = 'hr.salary.rule'
    
    categ_on_payslip = fields.Selection([('pendapatan','Pendapatan'),('potongan','Potongan')],string='Category on Print Out')
    
class HrEmployee(models.Model):
    _inherit = 'hr.employee'
    _description = 'Employee'

    payslip_count = fields.Integer(compute='_compute_payslip_count', string='Payslips', groups="hr_payroll.group_hr_payroll_user")

    @api.multi
    def _compute_payslip_count(self):
        for employee in self:
            slip = self.env['hr.payslip'].search([('employee_id','=',employee.id), ('state','=','finish')])
            print '=================len payslip===============', len(slip)
            employee.payslip_count = len(slip)
    
    
    

        
        