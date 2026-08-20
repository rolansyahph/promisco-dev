# -*- coding: utf-8 -*-
from odoo import models, fields, api

class HrExpense(models.Model):
    _inherit = 'hr.expense'

    branch = fields.Selection([
        ('cigadung', 'Cigadung'),
        ('sindang_laya', 'Sindanglaya')
    ], string='Branch', required=True)

    # Prevent expense values from being changed when sheet is created or updated
    @api.multi
    def write(self, vals):
        # If this expense is part of a sheet, prevent branch from being changed
        for expense in self:
            if expense.sheet_id and ('branch' in vals):
                # Create a copy of vals to modify for this expense
                expense_vals = dict(vals)

                # Remove branch from vals to prevent it from being changed
                if 'branch' in expense_vals:
                    del expense_vals['branch']

                # Log for debugging
                print("Prevented branch from being changed on expense:", expense.id)
                print("sheet_id:", expense.sheet_id.id)
                print("expense branch:", expense.branch if expense.branch else "None")

                # Call super with modified vals for this expense
                super(HrExpense, expense).write(expense_vals)
                return True

        # If we get here, no expense had a sheet_id or no branch in vals
        return super(HrExpense, self).write(vals)


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    divisi_id = fields.Many2one('hr.employee.devisi', string='Division',required=True)


    # Removed create method to prevent overriding divisi and branch on expense

    @api.multi
    def _prepare_move_values(self):
        # Override to add divisi_id to the journal entry
        self.ensure_one()  # This method should only be called on a single record
        move_values = super(HrExpenseSheet, self)._prepare_move_values()
        # Use divisi_id from expense sheet header
        if self.divisi_id:
            move_values['divisi_id'] = self.divisi_id.id

        # Log for debugging
        print("_prepare_move_values called for expense sheet:", self.id)
        print("sheet divisi_id:", self.divisi_id.name if self.divisi_id else "None")
        print("move_values:", move_values)

        return move_values

    @api.multi
    def _find_related_journal_entries(self):
        """Find all journal entries related to this expense sheet"""
        self.ensure_one()  # This method should only be called on a single record
        move_ids = []

        # First, get the main account_move_id
        if self.account_move_id:
            move_ids.append(self.account_move_id.id)

        # Then, try to find other journal entries with the same reference
        # In Odoo 10, the reference field is used to link journal entries to the expense sheet
        if self.account_move_id and self.account_move_id.ref:
            # Get the reference from the main journal entry
            reference = self.account_move_id.ref

            # Find all journal entries with the same reference
            # Exclude the main journal entry that we already have
            additional_moves = self.env['account.move'].search([
                ('ref', '=', reference),
                ('id', '!=', self.account_move_id.id)
            ])

            # Add the additional journal entries to the list
            if additional_moves:
                move_ids.extend(additional_moves.ids)

        # If we still don't have additional journal entries, try to find them by name pattern
        # This is a fallback method in case the reference field is not used consistently
        if len(move_ids) <= 1 and self.name:
            # Find all journal entries with a reference containing the expense sheet name
            additional_moves = self.env['account.move'].search([
                ('ref', 'like', self.name),
                ('id', '!=', self.account_move_id.id if self.account_move_id else 0)
            ])

            # Add the additional journal entries to the list
            if additional_moves:
                for move in additional_moves:
                    if move.id not in move_ids:
                        move_ids.append(move.id)

        return move_ids

    @api.multi
    def write(self, vals):
        # Override to update divisi_id on account.move when expense sheet is updated
        res = super(HrExpenseSheet, self).write(vals)

        # Only process if divisi_id has changed
        if 'divisi_id' in vals:
            for sheet in self:
                # Find all journal entries related to this expense sheet
                move_ids = sheet._find_related_journal_entries()

                # Log for debugging
                print("\n\n==== UPDATING JOURNAL ENTRIES ON WRITE ====")
                print("Expense Sheet ID:", sheet.id)
                print("Expense Sheet Name:", sheet.name)
                print("Found move_ids:", move_ids)
                print("Number of journal entries:", len(move_ids))

                # Update all found journal entries with divisi_id
                if move_ids and sheet.divisi_id:
                    # Prepare values to update
                    update_vals = {}
                    if sheet.divisi_id:
                        update_vals['divisi_id'] = sheet.divisi_id.id

                    if update_vals:
                        # Update all moves with divisi_id
                        for move_id in move_ids:
                            # Use SQL to directly update the move
                            self.env.cr.execute(
                                "UPDATE account_move SET divisi_id = %s WHERE id = %s",
                                (update_vals.get('divisi_id', False), move_id)
                            )
                            # Log for debugging
                            print("Updated move ID:", move_id, "with divisi_id:", sheet.divisi_id.name if sheet.divisi_id else "None")

                            # Also update move lines
                            self._force_update_move_lines_from_expenses(sheet, move_id)

        return res

    @api.multi
    def _prepare_move_line(self, line):
        # Override to add branch to the move line
        self.ensure_one()  # This method should only be called on a single record
        move_line = super(HrExpenseSheet, self)._prepare_move_line(line)

        # Try to find the expense line that corresponds to this move line
        expense_line = False
        for expense in self.expense_line_ids:
            if expense.account_id.id == line.account_id.id and expense.amount == line.debit - line.credit:
                expense_line = expense
                break

        # Add branch to move_line
        if expense_line and expense_line.branch:
            move_line['branch'] = expense_line.branch

        # Log for debugging
        print("_prepare_move_line called for expense sheet:", self.id)
        if expense_line:
            print("expense branch:", expense_line.branch if expense_line.branch else "None")
        print("move_line:", move_line)

        return move_line

    @api.multi
    def _get_expense_account_move_line_values(self, expense_line):
        # Override to add branch to the move line values
        self.ensure_one()  # This method should only be called on a single record
        move_line_values_by_expense = super(HrExpenseSheet, self)._get_expense_account_move_line_values(expense_line)

        # Add branch from expense_line to each move line value
        for move_line_values in move_line_values_by_expense:
            if expense_line.branch:
                move_line_values['branch'] = expense_line.branch

        # Log for debugging
        print("_get_expense_account_move_line_values called for expense line:", expense_line.id)
        print("expense branch:", expense_line.branch if expense_line.branch else "None")
        print("move_line_values_by_expense:", move_line_values_by_expense)

        return move_line_values_by_expense

    @api.multi
    def _prepare_move_line_values(self, expense_line=False):
        # Override to add branch to the move line values
        self.ensure_one()  # This method should only be called on a single record
        move_line_values = super(HrExpenseSheet, self)._prepare_move_line_values(expense_line)

        # Add branch to move_line_values
        if expense_line and expense_line.branch:
            move_line_values['branch'] = expense_line.branch

        # Log for debugging
        print("_prepare_move_line_values called for expense sheet:", self.id)
        print("expense_line:", expense_line.id if expense_line else "None")
        if expense_line:
            print("expense branch:", expense_line.branch if expense_line.branch else "None")
        print("move_line_values:", move_line_values)

        return move_line_values

    @api.multi
    def action_sheet_move_create(self):
        # Override to add divisi_id to the journal items
        res = super(HrExpenseSheet, self).action_sheet_move_create()
        for sheet in self:
            # Find all journal entries related to this expense sheet
            move_ids = sheet._find_related_journal_entries()

            # Log for debugging
            print("\n\n==== EXPENSE SHEET JOURNAL ENTRIES ====")
            print("Expense Sheet ID:", sheet.id)
            print("Expense Sheet Name:", sheet.name)
            print("Found move_ids:", move_ids)
            print("Number of journal entries:", len(move_ids))

            # Update all found journal entries with divisi_id
            if move_ids and sheet.divisi_id:
                # Prepare header update values
                header_update_vals = {}
                if sheet.divisi_id:
                    header_update_vals['divisi_id'] = sheet.divisi_id.id

                if header_update_vals:
                    # Update all moves with divisi_id
                    for move_id in move_ids:
                        self.env.cr.execute(
                            "UPDATE account_move SET divisi_id = %s WHERE id = %s",
                            (header_update_vals.get('divisi_id', False), move_id)
                        )
                        # Log for debugging
                        print("Updated move ID:", move_id, "with divisi_id:", sheet.divisi_id.name if sheet.divisi_id else "None")

                # Force update all move lines with expense line values for each journal entry
                for move_id in move_ids:
                    self._force_update_move_lines_from_expenses(sheet, move_id)

        return res

    @api.model
    def _force_update_move_lines_from_expenses(self, sheet, move_id=None):
        """Force update move lines with expense line values using direct SQL"""
        if not sheet.expense_line_ids:
            return

        # If move_id is not provided, use sheet.account_move_id
        if move_id is None:
            if not sheet.account_move_id:
                return
            move_id = sheet.account_move_id.id

        print("\n\n==== FORCE UPDATING MOVE LINES FROM EXPENSES ====")
        print("Expense Sheet ID:", sheet.id)
        print("Account Move ID:", move_id)
        print("Number of expense lines:", len(sheet.expense_line_ids))

        # Get all expense lines with their account_id and branch
        expense_data = []
        default_branch = False

        for expense in sheet.expense_line_ids:
            expense_data.append({
                'account_id': expense.account_id.id,
                'branch': expense.branch,
                'amount': expense.total_amount,
                'expense_id': expense.id
            })

            # Use the first expense line's branch as default
            if not default_branch and expense.branch:
                default_branch = expense.branch

        # Get all move lines with their account_id
        move_lines = self.env['account.move.line'].search([('move_id', '=', move_id)])

        # First, handle debit lines (these are the expense lines)
        updated_debit_lines = []
        for line in move_lines:
            # Skip lines without account_id or with zero debit
            if not line.account_id or line.debit <= 0:
                continue

            # Try to find a matching expense line
            matching_expense = None
            for expense in expense_data:
                if expense['account_id'] == line.account_id.id:
                    matching_expense = expense
                    break

            if matching_expense:
                # Update move line with expense line values
                self.env.cr.execute(
                    """UPDATE account_move_line
                       SET branch = %s
                       WHERE id = %s""",
                    (matching_expense['branch'],
                     line.id)
                )
                updated_debit_lines.append(line.id)

                # Log for debugging
                print("\nUpdated DEBIT move line ID:", line.id)
                print("Account:", line.account_id.code)
                print("Debit amount:", line.debit)
                print("From expense ID:", matching_expense['expense_id'])
                print("branch:", matching_expense['branch'])
            else:
                # If no matching expense line, use default values
                self.env.cr.execute(
                    """UPDATE account_move_line
                       SET branch = %s
                       WHERE id = %s""",
                    (default_branch,
                     line.id)
                )
                updated_debit_lines.append(line.id)

                # Log for debugging
                print("\nUpdated DEBIT move line ID with default values:", line.id)
                print("Account:", line.account_id.code)
                print("Debit amount:", line.debit)
                print("Using default branch:", default_branch)

        # Now, handle credit lines (these should also get the expense line values)
        for line in move_lines:
            # Skip lines without account_id or with zero credit
            if not line.account_id or line.credit <= 0:
                continue

            # For credit lines, we need to find the corresponding debit line and use its branch
            # First, find a debit line with the same account_id
            matching_debit_line = None
            for debit_line in move_lines:
                if debit_line.id in updated_debit_lines and debit_line.account_id.id == line.account_id.id:
                    matching_debit_line = debit_line
                    break

            # If we found a matching debit line, use its branch
            if matching_debit_line:
                # Get branch from the matching debit line
                self.env.cr.execute(
                    """SELECT branch FROM account_move_line WHERE id = %s""",
                    (matching_debit_line.id,)
                )
                result = self.env.cr.fetchone()
                if result:
                    branch = result[0]

                    # Update credit line with the same branch
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (branch, line.id)
                    )

                    # Log for debugging
                    print("\nUpdated CREDIT move line ID:", line.id)
                    print("Account:", line.account_id.code)
                    print("Credit amount:", line.credit)
                    print("Using branch from debit line ID:", matching_debit_line.id)
                    print("branch:", branch)
            else:
                # If we can't find a matching debit line, try to find a matching expense line
                matching_expense = None
                for expense in expense_data:
                    if expense['account_id'] == line.account_id.id:
                        matching_expense = expense
                        break

                if matching_expense:
                    # Update move line with expense line values
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (matching_expense['branch'],
                         line.id)
                    )

                    # Log for debugging
                    print("\nUpdated CREDIT move line ID (from expense):", line.id)
                    print("Account:", line.account_id.code)
                    print("Credit amount:", line.credit)
                    print("From expense ID:", matching_expense['expense_id'])
                    print("branch:", matching_expense['branch'])
                else:
                    # If no matching expense line, use default values
                    self.env.cr.execute(
                        """UPDATE account_move_line
                           SET branch = %s
                           WHERE id = %s""",
                        (default_branch,
                         line.id)
                    )

                    # Log for debugging
                    print("\nUpdated CREDIT move line ID with default values:", line.id)
                    print("Account:", line.account_id.code)
                    print("Credit amount:", line.credit)
                    print("Using default branch:", default_branch)

        # Commit the changes to make sure they are saved
        self.env.cr.commit()
        print("==== FORCE UPDATE COMPLETED ====\n\n")
