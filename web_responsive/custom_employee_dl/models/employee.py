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
    agama = fields.Selection([('islam','Islam'),('katholik','Katholik'),
                              ('protestan','Protestan'),('budha','Budha'),
                              ('hindu','Hindu'),('other','Other')],string='Religion')
    gol_darah = fields.Char("Blood Group")
    status_jamsostek = fields.Selection([('y','Yes'),('n','No')],string='Jamsostek Status')
    no_jamsostek = fields.Char("Jamsostek No")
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
    capability_id = fields.Many2one('hr.employee.kapabilitas', string="Role Capability")
    grade_id = fields.Many2one('hr.employee.grade', string="Grade")
    keahlian_id = fields.Many2one('hr.employee.keahlian', string="Expertise")
    devisi_id = fields.Many2one('hr.employee.devisi', string="Devisi")
    emergency_ids = fields.One2many('hr.employee.emergency', 'employee_id', string="Emergency Line")
    nama_rek = fields.Char("Bank Name")
    no_rek = fields.Char("Bank Account No")
    bank_transfer = fields.Char("Bank Transfer")
    cabang_bank = fields.Char("Bank Branch")
    kota_bank = fields.Char("Bank City")
    
    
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
    
    
    
    
    
    
    
    
    
    
    
    
    
    