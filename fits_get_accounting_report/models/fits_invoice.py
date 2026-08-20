# -*- coding: utf-8 -*-
from openerp import models, fields, api

class AccountInvoice(models.Model):
    _inherit = 'account.invoice'

    divisi_id = fields.Many2one('hr.employee.devisi', string='Division',required=True)

    def _prepare_invoice_line_from_po_line(self, line):
        # Override to add branch to the invoice line
        data = super(AccountInvoice, self)._prepare_invoice_line_from_po_line(line)

        # Tambahkan branch ke data
        if line.branch:
            data['branch'] = line.branch

        # Log untuk debugging
        print("_prepare_invoice_line_from_po_line called for PO line:", line.id)
        print("PO:", line.order_id.name)
        print("branch:", line.branch if line.branch else "None")
        print("data:", data)

        return data

    @api.onchange('purchase_id')
    def purchase_order_change(self):
        # Override to add divisi_id to the invoice
        result = super(AccountInvoice, self).purchase_order_change()

        # Tambahkan divisi_id ke invoice dari purchase order
        if self.purchase_id:
            if self.purchase_id.divisi_id:
                self.divisi_id = self.purchase_id.divisi_id

        return result

    @api.multi
    def action_move_create(self):
        # Override to add divisi_id to the journal entries
        # Log untuk debugging
        print("action_move_create called for invoice:", self.ids)

        # Panggil metode asli untuk membuat journal entry
        res = super(AccountInvoice, self).action_move_create()

        # Jika journal entry berhasil dibuat
        for invoice in self:
            if invoice.move_id:
                print("Processing move:", invoice.move_id.id)
                print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

                # Prepare values to update header move
                update_vals = {}
                if invoice.divisi_id:
                    update_vals['divisi_id'] = invoice.divisi_id.id

                if update_vals:
                    # Update move with divisi_id
                    invoice.move_id.write(update_vals)
                    print("Updated move with divisi_id")

                # Force update move lines with invoice line values
                self._force_update_move_lines_from_invoice_lines(invoice)

        return res

    @api.model
    def _force_update_move_lines_from_invoice_lines(self, invoice):
        """Force update move lines with invoice line values using direct SQL"""
        if not invoice.move_id or not invoice.invoice_line_ids:
            return

        print("\n\n==== FORCE UPDATING MOVE LINES FROM INVOICE LINES ====")
        print("Invoice ID:", invoice.id)
        print("Account Move ID:", invoice.move_id.id)
        print("Number of invoice lines:", len(invoice.invoice_line_ids))

        # Get all invoice lines with their account_id and branch
        invoice_line_data = []
        default_branch = False

        for inv_line in invoice.invoice_line_ids:
            invoice_line_data.append({
                'account_id': inv_line.account_id.id,
                'branch': inv_line.branch,
                'price_subtotal': inv_line.price_subtotal,
                'invoice_line_id': inv_line.id
            })

            # Use the first invoice line's branch as default
            if not default_branch and inv_line.branch:
                default_branch = inv_line.branch

        # Get all move lines with their account_id
        move_lines = self.env['account.move.line'].search([('move_id', '=', invoice.move_id.id)])

        # First, handle debit/credit lines based on invoice type
        updated_lines = []
        for line in move_lines:
            # Skip lines without account_id
            if not line.account_id:
                continue

            # Try to find a matching invoice line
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
                # If no matching invoice line, use default values
                self.env.cr.execute(
                    """UPDATE account_move_line
                       SET branch = %s
                       WHERE id = %s""",
                    (default_branch,
                     line.id)
                )
                updated_lines.append(line.id)

                # Log for debugging
                print("\nUpdated move line ID with default values:", line.id)
                print("Account:", line.account_id.code)
                print("Debit/Credit amount:", line.debit if line.debit > 0 else line.credit)
                print("Using default branch:", default_branch)

        # Commit the changes to make sure they are saved
        self.env.cr.commit()
        print("==== FORCE UPDATE COMPLETED ====\n\n")

    @api.multi
    def invoice_validate(self):
        # Override to add divisi_id to the journal entries
        # Log untuk debugging
        print("invoice_validate called for invoice:", self.ids)

        # Panggil metode asli untuk validasi invoice
        res = super(AccountInvoice, self).invoice_validate()

        # Jika journal entry berhasil dibuat
        for invoice in self:
            if invoice.move_id:
                print("Processing move after validation:", invoice.move_id.id)
                print("Invoice divisi_id:", invoice.divisi_id.name if invoice.divisi_id else "None")

                # Prepare values to update header move
                update_vals = {}
                if invoice.divisi_id:
                    update_vals['divisi_id'] = invoice.divisi_id.id

                if update_vals:
                    # Update move with divisi_id
                    invoice.move_id.write(update_vals)
                    print("Updated move with divisi_id after validation")

                # Force update move lines with invoice line values
                self._force_update_move_lines_from_invoice_lines(invoice)

        return res

    @api.multi
    def action_invoice_register_payment(self):
        # Override to add divisi_id to the context
        # Log untuk debugging
        print("action_invoice_register_payment called for invoice:", self.ids)

        # Panggil metode asli untuk mendapatkan action
        action = super(AccountInvoice, self).action_invoice_register_payment()
        print("Action:", action)

        # Tambahkan divisi_id ke context
        if action and action.get('context'):
            context = action.get('context')
            if isinstance(context, dict):
                for invoice in self:
                    if invoice.divisi_id:
                        context['default_divisi_id'] = invoice.divisi_id.id
                        print("Added default_divisi_id to context")
            elif isinstance(context, str):
                # Jika context adalah string, konversi ke dict
                try:
                    ctx = eval(context)
                    if isinstance(ctx, dict):
                        for invoice in self:
                            if invoice.divisi_id:
                                ctx['default_divisi_id'] = invoice.divisi_id.id
                                print("Added default_divisi_id to context (string)")
                        action['context'] = str(ctx)
                except Exception as e:
                    print("Error converting context to dict:", str(e))

        return action

    @api.multi
    def register_payment(self, payment_line, writeoff_acc_id=False, writeoff_journal_id=False):
        # Override to add divisi_id to the payment
        # Log untuk debugging
        print("register_payment called for invoice:", self.ids)

        # Panggil metode asli untuk register payment
        result = super(AccountInvoice, self).register_payment(payment_line, writeoff_acc_id, writeoff_journal_id)
        print("Register payment result:", result)

        # Metode register_payment mengembalikan boolean, bukan objek payment
        # Kita perlu mencari payment yang terkait dengan payment_line
        if payment_line and payment_line.payment_id:
            payment = payment_line.payment_id
            print("Found payment from payment_line:", payment.id)

            # Prepare values to update
            update_vals = {}
            for invoice in self:
                if invoice.divisi_id and not payment.divisi_id:
                    update_vals['divisi_id'] = invoice.divisi_id.id

            if update_vals:
                # Update payment with divisi_id
                payment.write(update_vals)
                print("Updated payment with divisi_id from invoice")

        return result

class AccountInvoiceLine(models.Model):
    _inherit = 'account.invoice.line'

    branch = fields.Selection([
        ('cigadung', 'Cigadung'),
        ('sindang_laya', 'Sindanglaya')
    ], string='Branch',required=True)

    def _set_additional_fields(self, invoice):
        # Override to add divisi_id and branch to the invoice line
        res = super(AccountInvoiceLine, self)._set_additional_fields(invoice)

        # Jika invoice line dibuat dari purchase line, ambil nilai divisi_id dan branch dari purchase line
        if self.purchase_line_id:
            # if self.purchase_line_id.divisi_id and not self.divisi_id:
            #     self.divisi_id = self.purchase_line_id.divisi_id
            # elif self.purchase_line_id.order_id.divisi_id and not self.divisi_id:
            #     self.divisi_id = self.purchase_line_id.order_id.divisi_id

            if self.purchase_line_id.branch and not self.branch:
                self.branch = self.purchase_line_id.branch

        # Jika invoice line tidak dibuat dari purchase line, tidak perlu melakukan apa-apa
        elif self.invoice_id:
            pass

        # Log untuk debugging
        print("_set_additional_fields called for invoice line")
        print("purchase_line_id:", self.purchase_line_id.id if self.purchase_line_id else "None")
        # print("divisi_id:", self.divisi_id.name if self.divisi_id else "None")
        print("branch:", self.branch if self.branch else "None")

        return res
