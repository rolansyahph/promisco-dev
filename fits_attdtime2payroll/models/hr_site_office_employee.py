# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api


class SiteOfficeEmployee(models.Model):
    _name = "site.office.employee"
    _inherit = ['mail.thread']
    _decription = "Site Office Employee"
    _rec_name = "employee_id"

    @api.model
    def _employee_get(self):
        ids = self.env['hr.employee'].search([('user_id', '=', self._uid)], limit=1)
        if ids:
            return ids

    employee_id = fields.Many2one('hr.employee', string="Nama", select=True, required=True, default=_employee_get)
    timesheet_cost_value = fields.Float(string="Timesheet Cost", compute="_compute_osa")
    user_id = fields.Many2one(related='employee_id.user_id', string='User', store=True, default=lambda self: self.env.user, states={'draft':[('readonly', False)]}, readonly=True)
    date = fields.Date(string="Tanggal")
    analytic_account_id = fields.Many2one('account.analytic.account', string="Analytic Account")
    start_date = fields.Date(string="Tgl Mulai")
    end_date = fields.Date(string="Tgl Selesai")
    type_day = fields.Selection([('libur', 'Site Office Holiday'), ('biasa', 'Site Office')], string="Type Site", default="biasa")
    state = fields.Selection([('draft', 'Draft'), ('confirm', 'Confirm'),   ('cancelled', 'Cancelled')], default='draft', string="Status", index=True, required=True, readonly=True, copy=False, track_visibility='always')
    new_site_office = fields.Integer(string="Site Office", compute="_compute_day")
    new_site_office_holiday = fields.Integer(string="Site Office Holiday", compute="_compute_day")
    description = fields.Char (string="Deskripsi")

    @api.multi
    def action_confirm(self):
        self.write({'state': 'confirm'})

        count_site_office = self.new_site_office + self.new_site_office_holiday

        analytic_line = self.env['account.analytic.line']
        analytic_line.create({
            'name': self.description or '-',
            'account_id': self.analytic_account_id.id,
            'site_office_id': self.id,
            'date': self.date,
            'amount': self.timesheet_cost_value,
            'unit_amount': count_site_office,
            'user_id': self.user_id.id
        })

    @api.multi
    def action_cancel(self):
        self.write({'state': 'cancelled'})

        delete_aa = self.env['account.analytic.line'].search([('site_office_id', '=', self.id )], limit=1)
        delete_aa.unlink()

    @api.multi
    def action_set_to_draft(self):
        self.write({'state': 'draft'})

    @api.depends('start_date', 'end_date')
    @api.onchange('type_day')
    def _compute_day(self):
        for record in self:
            if record.start_date and record.end_date:
                # Convert the start_date and end_date from string to date
                start_date = fields.Date.from_string(record.start_date)
                end_date = fields.Date.from_string(record.end_date)

                # Hitung selisih hari
                delta = (end_date - start_date).days

                # Jika selisih hari adalah 0 (tanggal yang sama), anggap sebagai 1 hari
                if record.type_day == 'libur':
                    record.new_site_office_holiday = delta + 1 if delta >= 0 else 0
                    record.new_site_office = 0
                else :
                    record.new_site_office = delta + 1 if delta >= 0 else 0
                    record.new_site_office_holiday = 0
            else:
                record.new_site_office = 0
                record.new_site_office_holiday = 0


    @api.depends('new_site_office', 'new_site_office_holiday')
    def _compute_osa(self):
        for x in self:
            timesheet_employee = x.employee_id.timesheet_cost
            site_office_value = x.new_site_office
            site_office_holiday_value = x.new_site_office_holiday

            value_a = float(timesheet_employee) + float(timesheet_employee / 2)
            value_b = timesheet_employee * site_office_value
            value_c = site_office_holiday_value * value_a

            result_cost = value_b + value_c
            x.timesheet_cost_value = result_cost * -1


class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    site_office_id = fields.Many2one('site.office.employee', 'Site Office Employee')






