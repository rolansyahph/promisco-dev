# -*- coding: utf-8 -*-

from odoo import models, fields, api, tools
from datetime import datetime, timedelta
import calendar
import json
import io
import logging
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class FitsProfitLoss(models.TransientModel):
    _name = 'fits.profit.loss'
    _description = 'Profit and Loss Report'

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.user.company_id)
    date_range = fields.Selection([
        ('today', 'Today'),
        ('this_week', 'This Week'),
        ('this_month', 'This Month'),
        ('this_quarter', 'This Quarter'),
        ('this_financial_year', 'This Financial Year'),
        ('yesterday', 'Yesterday'),
        ('last_week', 'Last Week'),
        ('last_month', 'Last Month'),
        ('last_quarter', 'Last Quarter'),
        ('last_financial_year', 'Last Financial Year'),
    ], string='Date Range')
    date_from = fields.Date(string='Start Date', required=True, default=lambda self: self._get_default_date_from())
    date_to = fields.Date(string='End Date', required=True, default=lambda self: self._get_default_date_to())
    financial_year = fields.Selection([
        ('january_december', 'January - December'),
        ('april_march', 'April - March'),
        ('july_june', 'July - June'),
    ], string='Financial Year', default='january_december')
    target_moves = fields.Selection([
        ('all_entries', 'All Entries'),
        ('posted_only', 'Posted Only')
    ], string='Target Moves', required=True, default='posted_only')
    display_account = fields.Selection([
        ('all', 'All'),
        ('movement', 'With movements'),
        ('not_zero', 'With balance not equal to zero'),
    ], string='Display Accounts', required=True, default='movement')

    @api.onchange('date_range')
    def onchange_date_range(self):
        '''
        This is used to set the start and end date based on the date range selected
        :return:
        '''
        self.date_from = self.date_to = False
        if self.date_range:
            date = datetime.today()
            if self.date_range == 'today':
                self.date_from = self.date_to = fields.Date.to_string(date)
            elif self.date_range == 'this_week':
                day_today = date - timedelta(days=date.weekday())
                self.date_from = fields.Date.to_string(day_today)
                self.date_to = fields.Date.to_string(day_today + timedelta(days=6))
            elif self.date_range == 'this_month':
                self.date_from = fields.Date.to_string(date.replace(day=1))
                self.date_to = fields.Date.to_string(date.replace(day=calendar.monthrange(date.year, date.month)[1]))
            elif self.date_range == 'this_quarter':
                if int((date.month - 1) / 3) == 0:  # First quarter
                    self.date_from = fields.Date.to_string(date.replace(month=1, day=1))
                    self.date_to = fields.Date.to_string(date.replace(month=3, day=31))
                elif int((date.month - 1) / 3) == 1:  # Second quarter
                    self.date_from = fields.Date.to_string(date.replace(month=4, day=1))
                    self.date_to = fields.Date.to_string(date.replace(month=6, day=30))
                elif int((date.month - 1) / 3) == 2:  # Third quarter
                    self.date_from = fields.Date.to_string(date.replace(month=7, day=1))
                    self.date_to = fields.Date.to_string(date.replace(month=9, day=30))
                elif int((date.month - 1) / 3) == 3:  # Fourth quarter
                    self.date_from = fields.Date.to_string(date.replace(month=10, day=1))
                    self.date_to = fields.Date.to_string(date.replace(month=12, day=31))
            elif self.date_range == 'this_financial_year':
                if self.financial_year == 'january_december':
                    self.date_from = fields.Date.to_string(date.replace(month=1, day=1))
                    self.date_to = fields.Date.to_string(date.replace(month=12, day=31))
                elif self.financial_year == 'april_march':
                    if date.month < 4:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=4, day=1))
                        self.date_to = fields.Date.to_string(date.replace(month=3, day=31))
                    else:
                        self.date_from = fields.Date.to_string(date.replace(month=4, day=1))
                        self.date_to = fields.Date.to_string(date.replace(year=date.year + 1, month=3, day=31))
                elif self.financial_year == 'july_june':
                    if date.month < 7:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=7, day=1))
                        self.date_to = fields.Date.to_string(date.replace(month=6, day=30))
                    else:
                        self.date_from = fields.Date.to_string(date.replace(month=7, day=1))
                        self.date_to = fields.Date.to_string(date.replace(year=date.year + 1, month=6, day=30))
            elif self.date_range == 'yesterday':
                self.date_from = self.date_to = fields.Date.to_string(date - timedelta(days=1))
            elif self.date_range == 'last_week':
                day_today = date - timedelta(days=date.weekday())
                self.date_from = fields.Date.to_string(day_today - timedelta(days=7))
                self.date_to = fields.Date.to_string(day_today - timedelta(days=1))
            elif self.date_range == 'last_month':
                first_day = date.replace(day=1)
                last_day = first_day - timedelta(days=1)
                self.date_from = fields.Date.to_string(last_day.replace(day=1))
                self.date_to = fields.Date.to_string(last_day)
            elif self.date_range == 'last_quarter':
                if int((date.month - 1) / 3) == 0:  # First quarter
                    self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=10, day=1))
                    self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=12, day=31))
                elif int((date.month - 1) / 3) == 1:  # Second quarter
                    self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=1, day=1))
                    self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=3, day=31))
                elif int((date.month - 1) / 3) == 2:  # Third quarter
                    self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=4, day=1))
                    self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=6, day=30))
                elif int((date.month - 1) / 3) == 3:  # Fourth quarter
                    self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=7, day=1))
                    self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=9, day=30))
            elif self.date_range == 'last_financial_year':
                if self.financial_year == 'january_december':
                    self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=1, day=1))
                    self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=12, day=31))
                elif self.financial_year == 'april_march':
                    if date.month < 4:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 2, month=4, day=1))
                        self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=3, day=31))
                    else:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=4, day=1))
                        self.date_to = fields.Date.to_string(date.replace(month=3, day=31))
                elif self.financial_year == 'july_june':
                    if date.month < 7:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 2, month=7, day=1))
                        self.date_to = fields.Date.to_string(date.replace(year=date.year - 1, month=6, day=30))
                    else:
                        self.date_from = fields.Date.to_string(date.replace(year=date.year - 1, month=7, day=1))
                        self.date_to = fields.Date.to_string(date.replace(month=6, day=30))

    @api.model
    def _get_default_date_from(self):
        today = datetime.today()
        first_day = today.replace(day=1)
        return fields.Date.to_string(first_day)

    @api.model
    def _get_default_date_to(self):
        today = datetime.today()
        last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
        return fields.Date.to_string(last_day)

    def _get_account_move_entry(self, accounts, init_balance, sortby, display_account):
        """
        Get move lines for accounts
        """
        cr = self.env.cr
        MoveLine = self.env['account.move.line']
        move_lines = {x: [] for x in accounts.ids}

        # Prepare initial balance query
        if init_balance:
            init_tables, init_where_clause, init_where_params = MoveLine.with_context(
                date_from=self.env.context.get('date_from'),
                date_to=False,
                initial_bal=True
            )._query_get()
            init_wheres = [""]
            if init_where_clause.strip():
                init_wheres.append(init_where_clause.strip())
            init_filters = " AND ".join(init_wheres)
            filters = init_filters.replace('account_move_line__move_id', 'm').replace('account_move_line', 'l')
            sql = ("""SELECT 0 AS lid, l.account_id AS account_id, '' AS ldate, '' AS lcode, 0.0 AS amount_currency, '' AS lref, 'Initial Balance' AS lname, COALESCE(SUM(l.debit),0.0) AS debit, COALESCE(SUM(l.credit),0.0) AS credit, COALESCE(SUM(l.debit),0) - COALESCE(SUM(l.credit), 0) as balance, '' AS lpartner_id,\
                '' AS move_name, '' AS mmove_id, '' AS currency_code,\
                NULL AS currency_id,\
                '' AS invoice_id, '' AS invoice_type, '' AS invoice_number,\
                '' AS partner_name\
                FROM account_move_line l\
                LEFT JOIN account_move m ON (l.move_id=m.id)\
                LEFT JOIN res_currency c ON (l.currency_id=c.id)\
                LEFT JOIN res_partner p ON (l.partner_id=p.id)\
                LEFT JOIN account_invoice i ON (m.id =i.move_id)\
                JOIN account_journal j ON (l.journal_id=j.id)\
                WHERE l.account_id IN %s""" + filters + ' GROUP BY l.account_id')
            params = (tuple(accounts.ids),) + tuple(init_where_params)
            cr.execute(sql, params)
            for row in cr.dictfetchall():
                move_lines[row.pop('account_id')].append(row)

        sql_sort = 'l.date, l.move_id'
        if sortby == 'sort_journal_partner':
            sql_sort = 'j.code, p.name, l.move_id'

        # Prepare query for move lines
        tables, where_clause, where_params = MoveLine._query_get()
        wheres = [""]
        if where_clause.strip():
            wheres.append(where_clause.strip())
        filters = " AND ".join(wheres)
        filters = filters.replace('account_move_line__move_id', 'm').replace('account_move_line', 'l')

        # Get move lines
        sql = ('''SELECT l.id AS lid, l.account_id AS account_id, l.date AS ldate, j.code AS lcode, l.currency_id, l.amount_currency, l.ref AS lref, l.name AS lname, COALESCE(l.debit,0) AS debit, COALESCE(l.credit,0) AS credit, COALESCE(SUM(l.debit),0) - COALESCE(SUM(l.credit), 0) AS balance,\
            m.name AS move_name, c.symbol AS currency_code, p.name AS partner_name\
            FROM account_move_line l\
            JOIN account_move m ON (l.move_id=m.id)\
            LEFT JOIN res_currency c ON (l.currency_id=c.id)\
            LEFT JOIN res_partner p ON (l.partner_id=p.id)\
            JOIN account_journal j ON (l.journal_id=j.id)\
            JOIN account_account acc ON (l.account_id = acc.id) \
            WHERE l.account_id IN %s ''' + filters + ''' GROUP BY l.id, l.account_id, l.date, j.code, l.currency_id, l.amount_currency, l.ref, l.name, m.name, c.symbol, p.name ORDER BY ''' + sql_sort)
        params = (tuple(accounts.ids),) + tuple(where_params)
        cr.execute(sql, params)

        for row in cr.dictfetchall():
            balance = row['debit'] - row['credit']
            if display_account == 'movement' and not balance:
                continue
            if display_account == 'not_zero' and tools.float_is_zero(balance, precision_digits=self.env.user.company_id.currency_id.decimal_places):
                continue
            move_lines[row.pop('account_id')].append(row)

        return move_lines

    def _get_accounts(self, account_type):
        """
        Get accounts based on account type
        """
        accounts = self.env['account.account'].search([
            ('user_type_id.name', 'in', account_type),
            ('company_id', '=', self.company_id.id)
        ])
        return accounts

    def _get_monthly_data(self, accounts, start_date, end_date):
        """
        Get monthly data for accounts
        """
        # Convert string dates to datetime objects
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')

        # Generate list of months between start and end date
        months = []
        current_date = start_date_obj.replace(day=1)
        while current_date <= end_date_obj:
            month_name = current_date.strftime('%b %Y')
            months.append(month_name)
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)

        # Initialize data structures
        account_data = []
        monthly_totals = {month: 0.0 for month in months}
        total_balance = 0.0

        # Get data for each account
        for account in accounts:
            monthly_balances = {}
            account_total = 0.0

            # For each month, get balance
            current_date = start_date_obj.replace(day=1)
            while current_date <= end_date_obj:
                month_name = current_date.strftime('%b %Y')

                # Calculate last day of month
                if current_date.month == 12:
                    last_day = current_date.replace(day=31)
                else:
                    next_month = current_date.replace(month=current_date.month + 1)
                    last_day = next_month - timedelta(days=1)

                # Format dates for query
                month_start = current_date.strftime('%Y-%m-%d')
                month_end = last_day.strftime('%Y-%m-%d')

                # Get balance for this month
                target_move_condition = ""
                if self.target_moves == 'posted_only':
                    target_move_condition = " AND m.state = 'posted'"

                self.env.cr.execute("""
                    SELECT COALESCE(SUM(l.debit), 0) - COALESCE(SUM(l.credit), 0) as balance
                    FROM account_move_line l
                    JOIN account_move m ON l.move_id = m.id
                    WHERE l.account_id = %s
                    AND l.date >= %s
                    AND l.date <= %s
                    AND l.company_id = %s
                """ + target_move_condition, (account.id, month_start, month_end, self.company_id.id))

                result = self.env.cr.fetchone()
                balance = result[0] if result else 0.0

                # For income accounts, negate the balance (credit - debit becomes positive for income)
                if account.user_type_id.name in ['Income', 'Other Income']:
                    balance = -balance

                monthly_balances[month_name] = balance
                monthly_totals[month_name] += balance
                account_total += balance

                # Move to next month
                if current_date.month == 12:
                    current_date = current_date.replace(year=current_date.year + 1, month=1)
                else:
                    current_date = current_date.replace(month=current_date.month + 1)

            # Add account data if it has movements or balance
            if account_total != 0 or self.display_account == 'all':
                account_data.append({
                    'id': account.id,
                    'code': account.code,
                    'name': account.name,
                    'monthly_balances': monthly_balances,
                    'total_balance': account_total
                })

            total_balance += account_total

        return {
            'accounts': account_data,
            'monthly_totals': monthly_totals,
            'total_balance': total_balance,
            'months': months
        }

    def get_report_values(self):
        """
        Get values for report
        """
        self.ensure_one()

        # Format dates
        date_from_obj = datetime.strptime(self.date_from, '%Y-%m-%d')
        date_to_obj = datetime.strptime(self.date_to, '%Y-%m-%d')

        date_from_display = date_from_obj.strftime('%d/%m/%Y')
        date_to_display = date_to_obj.strftime('%d/%m/%Y')

        # Get income accounts data
        income_accounts = self._get_accounts(['Income', 'Other Income'])
        income_data = self._get_monthly_data(income_accounts, self.date_from, self.date_to)

        # Get expense accounts data
        expense_accounts = self._get_accounts(['Cost of Revenue', 'Expenses', 'Depreciation'])
        expense_data = self._get_monthly_data(expense_accounts, self.date_from, self.date_to)

        # Calculate profit/loss
        months = income_data['months']
        profit_loss_totals = {}
        for month in months:
            # Use formula: PnL = Income - Expenses
            profit_loss_totals[month] = income_data['monthly_totals'][month] - expense_data['monthly_totals'][month]

        # Use formula: PnL = Income - Expenses
        profit_loss_total = income_data['total_balance'] - expense_data['total_balance']

        # Prepare data for report
        data = {
            'date_from': date_from_display,
            'date_to': date_to_display,
            'target_moves': 'All Entries' if self.target_moves == 'all_entries' else 'Posted Entries',
            'months': months,

            'income_accounts': income_data['accounts'],
            'income_totals': income_data['monthly_totals'],
            'income_total': income_data['total_balance'],

            'expense_accounts': expense_data['accounts'],
            'expense_totals': expense_data['monthly_totals'],
            'expense_total': expense_data['total_balance'],

            'profit_loss_totals': profit_loss_totals,
            'profit_loss_total': profit_loss_total
        }

        return data

    def view_report(self):
        """View report in Odoo interface"""
        self.ensure_one()

        # Debug information
        _logger.info("view_report called for wizard ID: %s", self.id)

        # Make sure dates are set
        if not self.date_from or not self.date_to:
            today = datetime.today()
            first_day = today.replace(day=1)
            last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
            self.write({
                'date_from': fields.Date.to_string(first_day),
                'date_to': fields.Date.to_string(last_day),
            })

        # Return client action
        action = {
            'type': 'ir.actions.client',
            'name': 'Profit and Loss',
            'tag': 'fits.profit.loss',
            'context': {'wizard_id': self.id}
        }
        _logger.info("Returning client action: %s", action)
        return action

    def generate_xlsx(self):
        """Generate XLSX report"""
        self.ensure_one()

        # Make sure dates are set
        if not self.date_from or not self.date_to:
            today = datetime.today()
            first_day = today.replace(day=1)
            last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
            self.write({
                'date_from': fields.Date.to_string(first_day),
                'date_to': fields.Date.to_string(last_day),
            })

        # Return report action
        data = {
            'ids': [self.id],
            'model': 'fits.profit.loss',
        }
        return self.env['report'].get_action(self, 'fits_get_accounting_report_pnl_new.profit_loss_xlsx')

    @api.model
    def _get_default_financial_year(self):
        return self.env.user.company_id.financial_year
