# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class HREmployee(models.Model):
    _inherit = 'hr.employee'
    
    alamat_surat = fields.Char("Mailing Address")
    kota_surat = fields.Char("City")
    zip_surat  =  fields.Char("ZIP")
    no_npwp  =  fields.Char("NPWP")
    tgl_habis_ktp = fields.Date('Expired Number')
    tgl_bergabung = fields.Date('Join Date')
    nid = fields.Char("NID")
    nik = fields.Char("Employee Number (ID)")
    agama = fields.Selection([('islam','Islam'),('katholik','Katholik'),
                              ('protestan','Protestan'),('budha','Budha'),
                              ('hindu','Hindu'),('other','Other')],string='Religion')
    gol_darah = fields.Char("Blood Group")
#     status_jamsostek = fields.Selection([('y','Yes'),('n','No')],string='Jamsostek Status')
#     no_jamsostek = fields.Char("Jamsostek No")
    status_bpjskes = fields.Selection([('y','Yes'),('n','No')],string='BPJS Kesehatan Status')
    no_bpjs = fields.Char("No BPJS Kesehatan")
    status_bpjstk= fields.Selection([('y','Yes'),('n','No')],string='BPJS Ketenagakerjaan Status')
    field_officer = fields.Selection([('y', 'Yes'), ('n', 'No')], string='Field Officer')
    no_bpjs_tk = fields.Char("No BPJS Ketenagakerjaan")
    pendidikan_terakhir = fields.Selection([("sd","Sekolah Dasar"),("smp","SMP atau Setara"),
                                            ("sma","SMA/SMK atau Setara"),("d1","D1 atau Setara"),
                                            ("d2","D2 atau Setara"),("d3","D3 atau Setara"),
                                            ("s1","S1 atau Setara"),("s2","S2 atau Setara"),
                                            ("s3","S3 atau Setara")],string='Lates Educational Background')
    tgl_pensiun = fields.Date('Date of Retirement')
    tgl_keluar = fields.Date('Date of Exit')
    no_pkwtt = fields.Char("PKWTT No")
    tgl_pkwtt = fields.Date('Date of Letter')
    no_pkwt = fields.Char("PKWT No")
    tgl_pkwt= fields.Date('End Date of PKWT')
    no_pkwt_plus = fields.Char("PKWT Extension No")
    tgl_pkwt_plus= fields.Date('End Date of Extension PKWT')
    no_pkwt_update = fields.Char("PKWT Update No")
    tgl_pkwt_update= fields.Date('End Date of Update PKWT')
    no_pmk = fields.Char("PMK No")
    tgl_pmk= fields.Date('End Date of PMK')
    no_dplk = fields.Char("DPLK No")
    no_sim = fields.Char("SIM No")
    status_asuransi = fields.Selection([('y','Yes'),('n','No')],string='Health Insurance Status')
    jenis_asuransi = fields.Char("Insurance Name")
    no_asuransi = fields.Char("Policy No")
    no_peserta = fields.Char("Participants No")
    line_study_ids = fields.One2many('hr.employee.education', 'employee_id', string="Educatio Line")
    line_work_ids = fields.One2many('hr.employee.work', 'employee_id', string="Working Line")
    line_training_ids = fields.One2many('hr.employee.training', 'employee_id', string="Training Line")
    line_certificate_ids = fields.One2many('hr.employee.certificate', 'employee_id', string="Certificate Line")
    line_work_internal_ids = fields.One2many('hr.work.internal', 'employee_id', string="Working Internal Line")
    capability_id = fields.Many2one('hr.employee.kapabilitas', string="Role Capability")
    grade_id = fields.Many2one('hr.employee.grade', string="Grade")
    keahlian_id = fields.Many2one('hr.employee.keahlian', string="Expertise")
    devisi_id = fields.Many2one('hr.employee.devisi', string="Divisi")
    jabatan_id = fields.Many2one('hr.employee.jabatan', string="Jabatan")
    emergency_ids = fields.One2many('hr.employee.emergency', 'employee_id', string="Emergency Line")
    nama_rek = fields.Char("Bank Name")
    no_rek = fields.Char("Bank Account No")
    bank_transfer = fields.Char("Bank Transfer")
    cabang_bank = fields.Char("Bank Branch")
    kota_bank = fields.Char("Bank City")
    company_id = fields.Many2one('res.company', string='Company',track_visibility='onchange',
        default=lambda self: self.env['res.company']._company_default_get())
    resume_biografi = fields.Html("Resume Biografi")
    status_employee = fields.Selection([('pkwt','PKWT'),('pkwtt','PKWTT'),
                              ('pmk','PMK'),('holder','Share Holder')],string='Work Status')
    status_sipil = fields.Selection([
                        ('TK/0', 'TK/0'),
                        ('TK/1', 'TK/1'),
                        ('TK/2', 'TK/2'),
                        ('TK/3', 'TK/3'),
                        ('K/0', 'K/0'),
                        ('K/1', 'K/1'),
                        ('K/2', 'K/2'),
                        ('K/3', 'K/3'),
                    ], track_visibility='onchange',  string="Status Sipil")
    
    
    @api.multi
    def _document_count(self):
        for each in self:
            document_ids = self.env['employee.document'].search([('employee_id', '=', each.id)])
            each.document_count = len(document_ids)

    @api.multi
    def document_view(self):
        self.ensure_one()
        domain = [
            ('employee_id', '=', self.id)]
        return {
            'name': _('Documents'),
            'domain': domain,
            'res_model': 'employee.document',
            'type': 'ir.actions.act_window',
            'view_id': False,
            'view_mode': 'tree,form',
            'view_type': 'form',
            'help': _('''<p class="oe_view_nocontent_create">
                           Click to Create for New Documents
                        </p>'''),
            'limit': 80,
            'context': "{'default_employee_id': '%s'}" % self.id
        }

    document_count = fields.Integer(compute='_document_count', string='# Documents')
    document_ids = fields.One2many(string="Document",comodel_name='employee.document',
                                   inverse_name='employee_id')
    

    @api.multi
    @api.depends('user_id')
    def compute_project_count(self):
        usr_id = 0
        for each in self:
            if each.user_id:
                project_ids = self.env['project.project'].search([('members','=',each.user_id.id)])
                length_count = len(project_ids)
                each.project_count = length_count
                usr_id = each.user_id.id
            else:
                pass
        return{
            'name':'Employee Project',
            'res_model':'project.project',
            'type':'ir.actions.act_window',
            'view_type':'list',
            'view_mode': 'tree,form',
            'view_type': 'form',
            'domain': [('members', '=', usr_id)],
         
         }

    project_count = fields.Integer(compute=compute_project_count,string='Project Count',readonly=True)
    project_ids =fields.One2many('project.project','members',compute='check_project',string='Project')
    
    def check_project(self): 
        for record in self:
            if record.user_id:
                project_ids=self.env['project.project'].search([('members','=',record.user_id.id)])
                if project_ids:
                    record.project_ids=project_ids
                    
    @api.multi
    @api.depends('user_id')
    def compute_tasks_count(self):
        usr_id = 0
        ir_model_data = self.env['ir.model.data']
        search_view_id = ir_model_data.get_object_reference('project', 'view_task_search_form')[1]
        for each in self:
            if each.user_id:
                project_task_ids = self.env['project.task'].search([('user_id','=',each.user_id.id)])
                length_count = len(project_task_ids)
                each.task_count = length_count
                usr_id = each.user_id.id
            else:
                pass
        return{
            'name':'Employee Task',
            'res_model':'project.task',
            'type':'ir.actions.act_window',
            'view_type':'list',
            'view_mode':'list,form,kanban,calendar,pivot,graph',
            'context':{'search_default_period_time':1},
            'domain': [('user_id', '=', usr_id)],
            'search_view_id':search_view_id,
         }

    task_count = fields.Integer(compute=compute_tasks_count,string='Task Count',readonly=True)
    
class HrStudies(models.Model):
    _name = 'hr.employee.education'
    _description = 'HR Employee Education'

    jenjang_pendidikan = fields.Selection([("sd","Sekolah Dasar"),("smp","SMP atau Setara"),
                                            ("sma","SMA/SMK atau Setara"),("d1","D1 atau Setara"),
                                            ("d2","D2 atau Setara"),("d3","D3 atau Setara"),
                                            ("s1","S1 atau Setara"),("s2","S2 atau Setara"),
                                            ("s3","S3 atau Setara")],string='Educational Level')
    year_start = fields.Char(string="Start Year")
    year_to = fields.Char(string="Finish Year")
    name = fields.Char(string="School Name")
    gelar = fields.Char(string="Degree")
    kota = fields.Char(string="City")
    negara = fields.Char(string="Country")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
    
class HrWOrkHistory(models.Model):
    _name = 'hr.employee.work'
    _description = 'HR Employee Working'

    year_start = fields.Char(string="Start Year")
    year_to = fields.Char(string="Finish Year")
    date_start = fields.Date(string="Start Work")
    date_finish = fields.Date(string="Finish Work")
    jabatan = fields.Char(string="Position")
    perusahaan = fields.Char(string="Company")
    keterangan = fields.Char(string="Description")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
class HrTraining(models.Model):
    _name = 'hr.employee.training'
    _description = 'HR Employee Training'
    
    nama_training = fields.Char(string="Training")
    penyelenggara = fields.Char(string="Organizer")
    tahun_training = fields.Char(string="Year")
    nilai = fields.Char(string="Score")
    keterangan1 = fields.Char(string="Description")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
class HrCertificateExpert(models.Model):
    _name = 'hr.employee.certificate'
    _description = 'HR Employee Certificate'
    
    jenis = fields.Char(string="Type Certificate")
    lembaga = fields.Char(string="Institution")
    tahun_sertifikasi = fields.Char(string="Year")
    predikat = fields.Char(string="Predicate")
    klasifikasi = fields.Char(string="Clasification")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
class HrWorkInternal(models.Model):
    _name = 'hr.work.internal'
    _description = 'HR History Working Internal'

    date_start = fields.Date(string="Start Work")
    date_finish = fields.Date(string="Finish Work")
    jabatan = fields.Char(string="Position")
    perusahaan = fields.Char(string="Company")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
    
class HrEmergency(models.Model):
    _name = 'hr.employee.emergency'
    _description = 'HR Employee Emergency'

    name = fields.Char(string="Name")
    hubungan = fields.Char(string="Relation")
    no_telp = fields.Char(string="Phone")
    alamat = fields.Char(string="Address")
    employee_id = fields.Many2one('hr.employee', ondelete='cascade', string="Employee")
    
class Kapabilitas(models.Model):
    _name = 'hr.employee.kapabilitas'
    _description = 'HR Employee Capability'

    kode = fields.Char(string="Code", required=True)
    name = fields.Char(string="Name", required=True)
    note = fields.Text(string="Note")
    kapabilitas_cv = fields.Char(string="Capability CV")
    
    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=100):
        args = args or []
        recs = self.browse()
        if name:
            recs = self.search([('kode', '=like', name + "%")] + args,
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
        if self.kode:
            return self.kode +' - '+self.name
        return self.name
    
class Grade(models.Model):
    _name = 'hr.employee.grade'
    _description = 'HR Employee Grade'

    name = fields.Char(string="Name")
    
class Keahlian(models.Model):
    _name = 'hr.employee.keahlian'
    _description = 'HR Employee Keahlian'

    name = fields.Char(string="Name")
    
    
class Devisi(models.Model):
    _name = 'hr.employee.devisi'
    _description = 'HR Employee Devisi'

    name = fields.Char(string="Divisi")
    
class Jabatan(models.Model):
    _name = 'hr.employee.jabatan'
    _description = 'HR Employee Devisi'

    name = fields.Char(string="Jabatan")
    
    
        