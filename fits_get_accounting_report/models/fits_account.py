# -*- coding: utf-8 -*-
from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    divisi_id = fields.Many2one('hr.employee.devisi', string='Division', required=True)
    no_transaksi = fields.Char(string='No. Transaksi', readonly=True, copy=False, default='/')

    @api.model
    def create(self, vals):
        # Override to add divisi_id to the move lines
        # Log untuk debugging
        print("AccountMove create called with vals:", vals)

        # Jika no_transaksi belum diisi atau masih default, generate sequence
        if not vals.get('no_transaksi') or vals.get('no_transaksi') == '/':
            # Selalu gunakan sequence khusus untuk no_transaksi
            vals['no_transaksi'] = self.env['ir.sequence'].next_by_code('account.move.no_transaksi')

        # Buat move
        move = super(AccountMove, self).create(vals)
        print("Created move:", move.id)
        print("No. Transaksi:", move.no_transaksi)

        # Jika move memiliki divisi_id, update line_ids
        if move.divisi_id:
            update_vals = {}
            if move.divisi_id:
                update_vals['divisi_id'] = move.divisi_id.id

            if update_vals:
                # Update move lines dengan divisi_id
                for line in move.line_ids:
                    line.write(update_vals)
                    print("Updated move line with divisi_id:", line.id)

        return move

    @api.multi
    def write(self, vals):
        # Override to add divisi_id to the move lines
        # Log untuk debugging
        print("AccountMove write called with vals:", vals)

        # Jika no_transaksi diubah menjadi '/', generate sequence baru
        if vals.get('no_transaksi') == '/':
            # Selalu gunakan sequence khusus untuk no_transaksi
            vals['no_transaksi'] = self.env['ir.sequence'].next_by_code('account.move.no_transaksi')

        # Update move
        res = super(AccountMove, self).write(vals)

        # Jika divisi_id diubah, update line_ids
        if 'divisi_id' in vals:
            for move in self:
                update_vals = {}
                if 'divisi_id' in vals and move.divisi_id:
                    update_vals['divisi_id'] = move.divisi_id.id

                if update_vals:
                    # Update move lines dengan divisi_id
                    for line in move.line_ids:
                        line.write(update_vals)
                        print("Updated move line with divisi_id:", line.id)

        return res

    @api.multi
    def copy(self, default=None):
        # Override to ensure no_transaksi is not copied
        if default is None:
            default = {}
        default['no_transaksi'] = '/'
        return super(AccountMove, self).copy(default)

    def _prepare_line(self, line):
        # Override to add divisi_id to the move line
        # Log untuk debugging
        print("_prepare_line called for move line")

        # Panggil metode asli untuk membuat line
        vals = super(AccountMove, self)._prepare_line(line)

        # Tambahkan divisi_id ke vals
        if self.divisi_id:
            vals['divisi_id'] = self.divisi_id.id

        print("_prepare_line vals:", vals)

        return vals

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    branch = fields.Selection([
        ('cigadung', 'Cigadung'),
        ('sindang_laya', 'Sindanglaya')
    ], string='Branch')

    @api.model
    def create(self, vals):
        # Override to add divisi_id and branch to the move line
        # Log untuk debugging
        print("AccountMoveLine create called with vals:", vals)

        # Jika move_id ada di vals, ambil nilai divisi_id dan branch dari move_id
        # if vals.get('move_id'):
        #     move = self.env['account.move'].browse(vals['move_id'])
        #     if move:
        #         print("Found move:", move.id)
                # print("Move divisi_id:", move.divisi_id.name if move.divisi_id else "None")
                # print("Move branch:", move.branch if move.branch else "None")

                # Tambahkan divisi_id dan branch ke vals jika belum ada
                # if move.divisi_id and not vals.get('divisi_id'):
                #     vals['divisi_id'] = move.divisi_id.id
                #     print("Added divisi_id to vals from move")

                # if move.branch and not vals.get('branch'):
                #     vals['branch'] = move.branch
                #     print("Added branch to vals from move")

        # Buat move line
        line = super(AccountMoveLine, self).create(vals)
        print("Created move line:", line.id)
        # print("Final divisi_id:", line.divisi_id.name if line.divisi_id else "None")
        print("Final branch:", line.branch if line.branch else "None")

        # Jika masih belum ada nilai divisi_id dan branch, coba update lagi
        if not line.branch:
            if line.move_id:
                update_vals = {}

                # if line.move_id.divisi_id and not line.divisi_id:
                #     update_vals['divisi_id'] = line.move_id.divisi_id.id

                # if line.move_id.branch and not line.branch:
                #     update_vals['branch'] = line.move_id.branch

                if update_vals:
                    # Gunakan SQL langsung untuk memastikan nilai diupdate
                    # if 'divisi_id' in update_vals:
                    #     self.env.cr.execute(
                    #         "UPDATE account_move_line SET divisi_id = %s WHERE id = %s",
                    #         (update_vals['divisi_id'], line.id)
                    #     )
                    #     print("Updated move line divisi_id via SQL")

                    if 'branch' in update_vals:
                        self.env.cr.execute(
                            "UPDATE account_move_line SET branch = %s WHERE id = %s",
                            (update_vals['branch'], line.id)
                        )
                        print("Updated move line branch via SQL")

        return line

    @api.multi
    def write(self, vals):
        # Override to handle divisi_id and branch
        # Log untuk debugging
        print("AccountMoveLine write called with vals:", vals)

        # Update move line
        res = super(AccountMoveLine, self).write(vals)

        # Jika divisi_id atau branch diubah, pastikan nilai tersebut konsisten dengan move_id
        if 'branch' in vals:
            for line in self:
                if line.move_id:
                    # Jika move_id memiliki nilai divisi_id, pastikan line juga memiliki nilai yang sama
                    update_vals = {}

                    # if line.move_id.divisi_id and not line.divisi_id:
                    #     update_vals['divisi_id'] = line.move_id.divisi_id.id

                    # Field branch sudah dihapus dari account.move

                    if update_vals:
                        # Update line dengan nilai dari move_id
                        line.write(update_vals)
                        print("Updated move line with values from move_id")

        return res