# -*- coding: utf-8 -*-
from openerp import models, fields, api

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    divisi_id = fields.Many2one('hr.employee.devisi', string='Division',required=True)
    branch = fields.Selection([
        ('cigadung', 'Cigadung'),
        ('sindang_laya', 'Sindanglaya')
    ], string='Branch',required=True)

    @api.model
    def default_get(self, fields_list):
        # Override to add divisi_id and branch from invoice
        # Log untuk debugging
        print("AccountPayment default_get called with fields_list:", fields_list)

        # Panggil metode asli untuk mendapatkan default values
        defaults = super(AccountPayment, self).default_get(fields_list)
        print("Default values:", defaults)

        # Jika ada invoice_ids dalam context, ambil nilai divisi_id dan branch dari invoice
        if self._context.get('active_model') == 'account.invoice' and self._context.get('active_ids'):
            invoice_ids = self._context.get('active_ids')
            if invoice_ids:
                invoice = self.env['account.invoice'].browse(invoice_ids[0])
                print("Found invoice from context:", invoice.id)
                print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

                # Tambahkan divisi_id ke default values
                if invoice.divisi_id and 'divisi_id' in fields_list and 'divisi_id' not in defaults:
                    defaults['divisi_id'] = invoice.divisi_id.id
                    print("Added divisi_id to default values from invoice")

                # Branch harus dipilih oleh pengguna

        return defaults

    @api.model
    def create(self, vals):
        # Override to add divisi_id and branch from invoice
        # Log untuk debugging
        print("AccountPayment create called with vals:", vals)

        # Jika tidak ada divisi_id atau branch dalam vals, coba ambil dari invoice
        if (not vals.get('divisi_id') or not vals.get('branch')) and vals.get('invoice_ids'):
            invoice_ids = vals.get('invoice_ids')
            if isinstance(invoice_ids, list) and invoice_ids and isinstance(invoice_ids[0], (list, tuple)) and len(invoice_ids[0]) > 1:
                invoice_id = invoice_ids[0][1]  # Format [(6, 0, [invoice_id])]
                invoice = self.env['account.invoice'].browse(invoice_id)
                print("Found invoice from vals:", invoice.id)
                print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

                # Tambahkan divisi_id ke vals
                if invoice.divisi_id and not vals.get('divisi_id'):
                    vals['divisi_id'] = invoice.divisi_id.id
                    print("Added divisi_id to vals from invoice")

                # Branch harus dipilih oleh pengguna

        # Buat payment
        payment = super(AccountPayment, self).create(vals)
        print("Created payment:", payment.id)

        # Jika payment memiliki invoice_ids, ambil nilai divisi_id dan branch dari invoice
        if payment.invoice_ids and (not payment.divisi_id or not payment.branch):
            invoice = payment.invoice_ids[0]
            print("Found invoice from payment:", invoice.id)
            print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

            # Update payment dengan nilai divisi_id dari invoice
            update_vals = {}
            if invoice.divisi_id and not payment.divisi_id:
                update_vals['divisi_id'] = invoice.divisi_id.id
            # Branch harus dipilih oleh pengguna

            if update_vals:
                # Update payment dengan nilai divisi_id dan branch dari invoice
                payment.write(update_vals)
                print("Updated payment with divisi_id and branch from invoice")

        return payment

    @api.onchange('invoice_ids')
    def _onchange_invoice_ids(self):
        # Mengisi otomatis field divisi_id dan branch saat invoice dipilih
        # Log untuk debugging
        print("_onchange_invoice_ids called")

        # Jika ada invoice yang dipilih, ambil nilai divisi_id dan branch dari invoice
        if self.invoice_ids:
            invoice = self.invoice_ids[0]
            print("Found invoice from onchange:", invoice.id)
            print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

            # Update divisi_id pada payment
            if invoice.divisi_id and not self.divisi_id:
                self.divisi_id = invoice.divisi_id
                print("Set divisi_id from invoice in onchange")

            # Branch harus dipilih oleh pengguna

    @api.model
    def _force_update_move_lines_from_invoice_lines(self, payment, move):
        """Force update move lines with invoice line values using direct SQL"""
        if not payment.invoice_ids or not move:
            return

        print("\n\n==== FORCE UPDATING PAYMENT MOVE LINES FROM INVOICE LINES ====")
        print("Payment ID:", payment.id)
        print("Account Move ID:", move.id)
        print("Number of invoices:", len(payment.invoice_ids))
        print("Payment branch:", payment.branch)

        # Get the invoice
        invoice = payment.invoice_ids[0]
        print("Invoice ID:", invoice.id)

        # Get all invoice lines with their account_id, branch
        invoice_line_data = []

        for inv_line in invoice.invoice_line_ids:
            invoice_line_data.append({
                'account_id': inv_line.account_id.id,
                'branch': inv_line.branch,
                'price_subtotal': inv_line.price_subtotal,
                'invoice_line_id': inv_line.id
            })

        # Get all move lines with their account_id
        move_lines = self.env['account.move.line'].search([('move_id', '=', move.id)])

        # Get the payment journal's account_id (Bank/Cash account)
        payment_account_id = payment.journal_id.default_debit_account_id.id or payment.journal_id.default_credit_account_id.id
        print("Payment account ID:", payment_account_id)

        # Get the invoice's account payable account_id
        invoice_account_id = invoice.account_id.id if invoice.account_id else False
        print("Invoice account payable ID:", invoice_account_id)

        # Update move lines with appropriate branch values
        updated_lines = []
        for line in move_lines:
            # Skip lines without account_id
            if not line.account_id:
                continue

            # For Bank/Cash account lines, use payment's branch
            if line.account_id.id == payment_account_id:
                self.env.cr.execute(
                    """UPDATE account_move_line
                       SET branch = %s
                       WHERE id = %s""",
                    (payment.branch,
                     line.id)
                )
                updated_lines.append(line.id)

                # Log for debugging
                print("\nUpdated Bank/Cash move line ID:", line.id)
                print("Account:", line.account_id.code)
                print("Debit/Credit amount:", line.debit if line.debit > 0 else line.credit)
                print("Using payment branch:", payment.branch)
            # For Account Payable lines, preserve the original branch from invoice
            elif line.account_id.id == invoice_account_id:
                # Find the branch from the invoice
                invoice_branch = invoice.branch if hasattr(invoice, 'branch') and invoice.branch else False

                # If invoice doesn't have branch directly, try to get it from invoice lines
                if not invoice_branch:
                    for inv_line in invoice.invoice_line_ids:
                        if inv_line.branch:
                            invoice_branch = inv_line.branch
                            break

                if invoice_branch:
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (invoice_branch,
                         line.id)
                    )
                    updated_lines.append(line.id)

                    # Log for debugging
                    print("\nUpdated Account Payable move line ID:", line.id)
                    print("Account:", line.account_id.code)
                    print("Debit/Credit amount:", line.debit if line.debit > 0 else line.credit)
                    print("Preserved original invoice branch:", invoice_branch)
            else:
                # For other account lines, try to find a matching invoice line
                matching_inv_line = None
                for inv_line in invoice_line_data:
                    if inv_line['account_id'] == line.account_id.id:
                        matching_inv_line = inv_line
                        break

                if matching_inv_line:
                    # Update move line with invoice line values
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (matching_inv_line['branch'],
                         line.id)
                    )
                    updated_lines.append(line.id)

                    # Log for debugging
                    print("\nUpdated move line ID:", line.id)
                    print("Account:", line.account_id.code)
                    print("Debit/Credit amount:", line.debit if line.debit > 0 else line.credit)
                    print("From invoice line ID:", matching_inv_line['invoice_line_id'])
                    print("branch:", matching_inv_line['branch'])
                else:
                    # If no matching invoice line, use payment's branch
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (payment.branch,
                         line.id)
                    )
                    updated_lines.append(line.id)

                    # Log for debugging
                    print("\nUpdated move line ID with payment branch:", line.id)
                    print("Account:", line.account_id.code)
                    print("Debit/Credit amount:", line.debit if line.debit > 0 else line.credit)
                    print("Using payment branch:", payment.branch)

        # Commit the changes to make sure they are saved
        self.env.cr.commit()
        print("==== FORCE UPDATE COMPLETED ====\n\n")

    @api.multi
    def post(self):
        # Override to add divisi_id and branch to the journal entry
        # Log untuk debugging
        print("AccountPayment post called for payment:", self.ids)

        # Jika payment terkait dengan invoice, ambil nilai divisi_id dan branch dari invoice
        for payment in self:
            if payment.invoice_ids and (not payment.divisi_id or not payment.branch):
                invoice = payment.invoice_ids[0]
                print("Found invoice:", invoice.id)
                print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

                # Update payment dengan nilai divisi_id dari invoice
                update_vals = {}
                if invoice.divisi_id and not payment.divisi_id:
                    update_vals['divisi_id'] = invoice.divisi_id.id
                # Branch harus dipilih oleh pengguna

                if update_vals:
                    # Update payment dengan nilai divisi_id dan branch dari invoice
                    payment.write(update_vals)
                    print("Updated payment with divisi_id dan branch from invoice before post")

        # Panggil metode asli untuk post payment
        res = super(AccountPayment, self).post()

        # Jika payment berhasil di-post dan move_id dibuat
        for payment in self:
            if payment.move_line_ids:
                # Cari move_id dari move_line_ids
                move_ids = payment.move_line_ids.mapped('move_id')
                for move in move_ids:
                    print("Found move:", move.id)
                    print("Payment divisi_id:", payment.divisi_id.name if payment.divisi_id else "None")
                    print("Payment branch:", payment.branch if payment.branch else "None")

                    # Update move dengan nilai divisi_id dari payment
                    update_vals = {}
                    if payment.divisi_id:
                        update_vals['divisi_id'] = payment.divisi_id.id
                    # Field branch sudah dihapus dari account.move

                    if update_vals:
                        # Update move dengan nilai divisi_id dari payment
                        move.write(update_vals)
                        print("Updated move with divisi_id from payment")

                    # Pastikan hanya Bank/Cash account line yang menggunakan branch dari payment
                    # Account Payable line akan diupdate oleh _force_update_move_lines_from_invoice_lines
                    payment_account_id = payment.journal_id.default_debit_account_id.id or payment.journal_id.default_credit_account_id.id
                    if payment_account_id and payment.branch:
                        for line in move.line_ids:
                            if line.account_id.id == payment_account_id:
                                line.write({'branch': payment.branch})
                                print("Updated Bank/Cash move line with payment branch in post")

                    # Force update move lines with invoice line values
                    if payment.invoice_ids:
                        self._force_update_move_lines_from_invoice_lines(payment, move)

        return res

    @api.multi
    def _create_payment_entry(self, amount):
        # Override to add divisi_id dan branch to the journal entry
        # Log untuk debugging
        print("_create_payment_entry called for payment:", self.ids)

        # Jika payment terkait dengan invoice, ambil nilai divisi_id dan branch dari invoice
        if self.invoice_ids and not self.divisi_id and not self.branch:
            invoice = self.invoice_ids[0]
            print("Found invoice in _create_payment_entry:", invoice.id)
            print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

            # Update payment dengan nilai divisi_id dari invoice
            update_vals = {}
            if invoice.divisi_id and not self.divisi_id:
                update_vals['divisi_id'] = invoice.divisi_id.id
            # Branch harus dipilih oleh pengguna

            if update_vals:
                # Update payment dengan nilai divisi_id dan branch dari invoice
                self.write(update_vals)
                print("Updated payment with divisi_id and branch from invoice in _create_payment_entry")

        # Panggil metode asli untuk membuat journal entry
        try:
            move = super(AccountPayment, self)._create_payment_entry(amount)
            print("Created move:", move.id if move else "None")

            # Update move dengan nilai divisi_id dari payment
            if move:
                update_vals = {}
                if self.divisi_id:
                    update_vals['divisi_id'] = self.divisi_id.id
                # Field branch sudah dihapus dari account.move

                if update_vals:
                    # Update move dengan nilai divisi_id dari payment
                    move.write(update_vals)
                    print("Updated move with divisi_id from payment in _create_payment_entry")

                # Pastikan hanya Bank/Cash account line yang menggunakan branch dari payment
                # Account Payable line akan diupdate oleh _force_update_move_lines_from_invoice_lines
                payment_account_id = self.journal_id.default_debit_account_id.id or self.journal_id.default_credit_account_id.id
                if payment_account_id and self.branch:
                    for line in move.line_ids:
                        if line.account_id.id == payment_account_id:
                            line.write({'branch': self.branch})
                            print("Updated Bank/Cash move line with payment branch in _create_payment_entry")

                # Force update move lines with invoice line values
                if self.invoice_ids:
                    self._force_update_move_lines_from_invoice_lines(self, move)

            return move
        except Exception as e:
            print("Error in _create_payment_entry:", str(e))
            # Jika terjadi error, panggil metode asli tanpa modifikasi
            return super(AccountPayment, self)._create_payment_entry(amount)
