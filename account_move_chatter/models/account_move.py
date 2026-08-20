# -*- coding: utf-8 -*-
# Copyright 2020 Tecnativa - Pedro M. Baeza
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models, fields, api


class AccountMove(models.Model):
	_inherit = ["account.move", "mail.thread"]
	_name = "account.move"

	state = fields.Selection(track_visibility='always')

	@api.multi
	def button_cancel(self):
		for move in self:
			if not move.journal_id.update_posted:
				raise UserError(_('You cannot modify a posted entry of this journal.\nFirst you should set the journal to allow cancelling entries.'))
		if self.ids:
			self.check_access_rights('write')
			self.check_access_rule('write')
			self._check_lock_date()

			# ambil snapshot tracking value SEBELUM update
			tracked_fields = self._get_tracked_fields(['state'])
			initial_values = {move.id: {'state': move.state} for move in self}

			self._cr.execute('UPDATE account_move '\
					   'SET state=%s '\
					   'WHERE id IN %s', ('draft', tuple(self.ids),))
			self.invalidate_cache()

			# generate tracking message manual
			self.message_track(tracked_fields, initial_values)

		self._check_lock_date()
		return True
