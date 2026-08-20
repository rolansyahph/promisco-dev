# -*- coding: utf-8 -*-
from odoo import models, fields, api

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    divisi_id = fields.Many2one('hr.employee.devisi', string='Division',required=True)

    @api.multi
    def action_view_invoice(self):
        '''
        This function returns an action that display existing vendor bills of given purchase order ids.
        When only one found, show the vendor bill immediately.
        '''
        # Untuk Odoo 10, gunakan action_invoice_tree2 untuk vendor bills
        action = self.env.ref('account.action_invoice_tree2')
        result = action.read()[0]
        create_bill = self.env.context.get('create_bill', False)
        # override the context to get rid of the default filtering
        result['context'] = {
            'type': 'in_invoice',
            'default_purchase_id': self.id,
            'default_currency_id': self.currency_id.id,
            'default_company_id': self.company_id.id,
            'company_id': self.company_id.id,
            # Tambahkan default divisi_id
            'default_divisi_id': self.divisi_id.id if self.divisi_id else False,
        }
        # choose the view_mode accordingly
        if len(self.invoice_ids) > 1 and not create_bill:
            result['domain'] = "[('id', 'in', " + str(self.invoice_ids.ids) + ")]"
        else:
            res = self.env.ref('account.invoice_supplier_form', False)
            form_view = [(res and res.id or False, 'form')]
            if 'views' in result:
                result['views'] = form_view + [(state,view) for state,view in result['views'] if view != 'form']
            else:
                result['views'] = form_view
            # Do not set an invoice_id if we want to create a new bill.
            if not create_bill:
                result['res_id'] = self.invoice_ids.id or False
        result['context']['default_origin'] = self.name
        result['context']['default_reference'] = self.partner_ref
        return result

    @api.multi
    def _prepare_invoice(self):
        # Override to add divisi_id to the vendor bill
        invoice_vals = super(PurchaseOrder, self)._prepare_invoice()
        # Tambahkan divisi_id ke invoice_vals
        if self.divisi_id:
            invoice_vals['divisi_id'] = self.divisi_id.id
        return invoice_vals


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    branch = fields.Selection([
        ('cigadung', 'Cigadung'),
        ('sindang_laya', 'Sindanglaya')
    ], string='Branch', required=True)

    @api.multi
    def _prepare_invoice_line(self, qty):
        # Override to add branch to the invoice line
        invoice_line_vals = super(PurchaseOrderLine, self)._prepare_invoice_line(qty)

        # Tambahkan branch ke invoice_line_vals
        if self.branch:
            invoice_line_vals['branch'] = self.branch

        # Log untuk debugging
        print("_prepare_invoice_line called for PO line:", self.id)
        print("PO:", self.order_id.name)
        print("branch:", self.branch if self.branch else "None")
        print("invoice_line_vals:", invoice_line_vals)

        return invoice_line_vals

    @api.onchange('order_id')
    def _onchange_order_id(self):
        # Tidak perlu melakukan apa-apa karena field branch sudah dihapus dari purchase.order
        pass
