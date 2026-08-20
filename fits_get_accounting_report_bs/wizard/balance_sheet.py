# -*- coding: utf-8 -*-

from odoo import api, models, fields, _
import re

from datetime import datetime, timedelta, date
import calendar
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError


class FitsBalanceSheet(models.TransientModel):
    _name = "fits.balance.sheet"
    _description = "Balance Sheet Report"

    @api.onchange('company_id')
    def _onchange_company_id(self):
        if self.company_id:
            self.journal_ids = self.env['account.journal'].search(
                [('company_id', '=', self.company_id.id)])
        else:
            self.journal_ids = self.env['account.journal'].search([])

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

    def _compute_account_balance(self, accounts):
        """ compute the balance, debit and credit for the provided accounts
        """
        mapping = {
            'balance': "COALESCE(SUM(debit),0) - COALESCE(SUM(credit), 0) as balance",
            'debit': "COALESCE(SUM(debit), 0) as debit",
            'credit': "COALESCE(SUM(credit), 0) as credit",
        }

        res = {}
        for account in accounts:
            res[account.id] = dict.fromkeys(mapping, 0.0)
        if accounts:
            tables, where_clause, where_params = self.env['account.move.line']._query_get()
            tables = tables.replace('"', '') if tables else "account_move_line"
            wheres = [""]
            if where_clause.strip():
                wheres.append(where_clause.strip())
            filters = " AND ".join(wheres)
            request = "SELECT account_id as id, " + ', '.join(mapping.values()) + \
                       " FROM " + tables + \
                       " WHERE account_id IN %s " \
                            + filters + \
                       " GROUP BY account_id"
            params = (tuple(accounts._ids),) + tuple(where_params)
            self.env.cr.execute(request, params)
            for row in self.env.cr.dictfetchall():
                res[row['id']] = row
        return res

    def _get_accounts(self, accounts, display_account):
        """ Get the accounts to be used in the report based on the filters """
        account_result = {}
        # Prepare sql query base on selected parameters from wizard
        tables, where_clause, where_params = self.env['account.move.line']._query_get()
        tables = tables.replace('"', '')
        if not tables:
            tables = 'account_move_line'
        wheres = [""]
        if where_clause.strip():
            wheres.append(where_clause.strip())
        filters = " AND ".join(wheres)
        if self.account_ids:
            accounts = self.account_ids

        # compute the balance, debit and credit for the provided accounts
        request = ("SELECT account_id AS id, SUM(debit) AS debit, SUM(credit) AS credit, (SUM(debit) - SUM(credit)) AS balance" +
                   " FROM " + tables + " WHERE account_id IN %s " + filters + " GROUP BY account_id")
        params = (tuple(accounts.ids),) + tuple(where_params)
        self.env.cr.execute(request, params)
        for row in self.env.cr.dictfetchall():
            account_result[row.pop('id')] = row

        account_res = []
        for account in accounts:
            res = dict((fn, 0.0) for fn in ['credit', 'debit', 'balance'])
            currency = account.currency_id and account.currency_id or account.company_id.currency_id
            res['code'] = account.code
            res['name'] = account.name
            res['id'] = account.id
            if account.id in account_result:
                res['debit'] = account_result[account.id].get('debit')
                res['credit'] = account_result[account.id].get('credit')
                res['balance'] = account_result[account.id].get('balance')
            if display_account == 'all':
                account_res.append(res)
            if display_account == 'not_zero' and not currency.is_zero(res['balance']):
                account_res.append(res)
            if display_account == 'movement' and (not currency.is_zero(res['debit']) or not currency.is_zero(res['credit'])):
                account_res.append(res)
        return account_res

    def _get_months_in_range(self):
        """Get list of months in the selected date range"""
        months = []
        date_from = fields.Date.from_string(self.date_from)
        date_to = fields.Date.from_string(self.date_to)

        # If same month, just return that month
        if date_from.year == date_to.year and date_from.month == date_to.month:
            return [datetime(date_from.year, date_from.month, 1).strftime('%b %Y')]

        # Generate list of months
        current_date = datetime(date_from.year, date_from.month, 1)
        end_date = datetime(date_to.year, date_to.month, 1)

        while current_date <= end_date:
            months.append(current_date.strftime('%b %Y'))
            # Move to next month
            if current_date.month == 12:
                current_date = datetime(current_date.year + 1, 1, 1)
            else:
                current_date = datetime(current_date.year, current_date.month + 1, 1)

        return months

    def _get_months_for_display(self):
        """Get list of months to display based on user preferences"""
        all_months = self._get_months_in_range()

        # If not showing recent months only, return all months
        if not self.show_recent_months_only:
            return all_months

        # Get the number of months to display
        display_count = self.recent_months_count or 4

        # Make sure we don't try to display more months than we have
        display_count = min(display_count, len(all_months))

        # Return the last n months
        return all_months[-display_count:]

    def _get_month_start_end_dates(self, month_str):
        """Get start and end dates for a month string (e.g. 'Jan 2023')"""
        month_date = datetime.strptime(month_str, '%b %Y')
        start_date = datetime(month_date.year, month_date.month, 1).strftime('%Y-%m-%d')
        last_day = calendar.monthrange(month_date.year, month_date.month)[1]
        end_date = datetime(month_date.year, month_date.month, last_day).strftime('%Y-%m-%d')
        return start_date, end_date

    def _get_account_balance_for_period(self, account, start_date, end_date):
        """Get account balance for a specific period"""
        # Get query parameters
        query_obj = self.env['account.move.line']._query_get()
        where_clause = query_obj[1]
        where_params = query_obj[2]

        where_str = ''
        if where_clause:
            where_str = " AND " + where_clause

        target_move_condition = ""
        if self.target_moves == 'posted_only':
            target_move_condition = " AND m.state = 'posted'"

        self.env.cr.execute("""
            SELECT COALESCE(SUM(l.debit - l.credit), 0) as balance
            FROM account_move_line l
            JOIN account_move m ON l.move_id = m.id
            WHERE l.account_id = %s
            AND l.date >= %s
            AND l.date <= %s
            """ + target_move_condition + where_str,
            (account.id, start_date, end_date) + tuple(where_params))

        result = self.env.cr.fetchone()
        return result[0] if result else 0.0

    def _get_account_monthly_balances(self, account):
        """Get monthly balances for an account"""
        monthly_balances = {}
        months = self._get_months_in_range()

        if self.show_accumulated_balance:
            # Calculate accumulated balances
            accumulated_balance = 0.0
            for month in months:
                start_date, end_date = self._get_month_start_end_dates(month)
                current_month_balance = self._get_account_balance_for_period(account, start_date, end_date)
                accumulated_balance += current_month_balance
                monthly_balances[month] = accumulated_balance
        else:
            # Calculate regular monthly balances
            for month in months:
                start_date, end_date = self._get_month_start_end_dates(month)
                balance = self._get_account_balance_for_period(account, start_date, end_date)
                monthly_balances[month] = balance

        return monthly_balances

    def _get_account_monthly_balances_without_accumulation(self, account):
        """Get monthly balances for an account without accumulation (always current month only)"""
        monthly_balances = {}
        months = self._get_months_in_range()

        # Always calculate regular monthly balances regardless of show_accumulated_balance setting
        for month in months:
            start_date, end_date = self._get_month_start_end_dates(month)
            balance = self._get_account_balance_for_period(account, start_date, end_date)
            monthly_balances[month] = balance

        return monthly_balances

    def _get_profit_loss_data(self):
        """Get profit/loss data from income and expense accounts"""
        # Get all accounts
        account_obj = self.env['account.account']
        company_domain = [('company_id', '=', self.company_id.id)]

        # Define profit/loss account types
        income_type_names = [
            'Income',
            'Other Income'
        ]

        expense_type_names = [
            'Cost of Revenue',
            'Expenses',
            'Depreciation'
        ]

        # Get income accounts
        income_domain = company_domain + [('user_type_id.name', 'in', income_type_names)]
        if self.account_ids:
            income_domain.append(('id', 'in', self.account_ids.ids))
        if self.display_accounts == 'balance_not_zero':
            income_domain.append(('balance', '!=', 0))
        income_accounts = account_obj.search(income_domain)

        # Get expense accounts
        expense_domain = company_domain + [('user_type_id.name', 'in', expense_type_names)]
        if self.account_ids:
            expense_domain.append(('id', 'in', self.account_ids.ids))
        if self.display_accounts == 'balance_not_zero':
            expense_domain.append(('balance', '!=', 0))
        expense_accounts = account_obj.search(expense_domain)

        # Get all months for calculation
        all_months = self._get_months_in_range()
        income_totals = {month: 0.0 for month in all_months}
        expense_totals = {month: 0.0 for month in all_months}
        profit_loss_totals = {month: 0.0 for month in all_months}
        profit_loss_accounts_data = []

        # Process income accounts
        for account in income_accounts:
            # Selalu gunakan nilai bulanan tanpa akumulasi untuk PROFIT (LOSS) TO REPORT
            monthly_balances = self._get_account_monthly_balances_without_accumulation(account)

            # For income accounts, we want to show positive values (credit - debit)
            # But in Odoo, account.balance is (debit - credit)
            # So we need to negate the balance
            adjusted_monthly_balances = {}
            for month, balance in monthly_balances.items():
                # Negate balance for display (make income positive)
                adjusted_monthly_balances[month] = -balance
                # Add to income totals (positive value)
                income_totals[month] += -balance

            # Calculate total balance
            total_balance = sum(adjusted_monthly_balances.values())

            # Add account data
            account_data = {
                'id': account.id,
                'code': account.code,
                'name': account.name,
                'monthly_balances': adjusted_monthly_balances,
                'total_balance': total_balance,
                'type': account.user_type_id.name
            }

            profit_loss_accounts_data.append(account_data)

        # Process expense accounts
        for account in expense_accounts:
            # Selalu gunakan nilai bulanan tanpa akumulasi untuk PROFIT (LOSS) TO REPORT
            monthly_balances = self._get_account_monthly_balances_without_accumulation(account)

            # For expense accounts, we want to show positive values (debit - credit)
            # This is already the default in Odoo
            adjusted_monthly_balances = {}
            for month, balance in monthly_balances.items():
                # Keep balance as is for display (expenses are positive)
                adjusted_monthly_balances[month] = balance
                # Add to expense totals
                expense_totals[month] += balance

            # Calculate total balance
            total_balance = sum(adjusted_monthly_balances.values())

            # Add account data
            account_data = {
                'id': account.id,
                'code': account.code,
                'name': account.name,
                'monthly_balances': adjusted_monthly_balances,
                'total_balance': total_balance,
                'type': account.user_type_id.name
            }

            profit_loss_accounts_data.append(account_data)

        # Sort accounts by code
        profit_loss_accounts_data.sort(key=lambda x: x['code'])

        # Calculate profit/loss using the formula:
        # PnL = (Cost of Revenue + Expenses + Depreciation) - (Income + Other Income)
        # Or: PnL = Expenses - Income
        for month in all_months:
            profit_loss_totals[month] = expense_totals[month] - income_totals[month]

        # Calculate total profit/loss - will be recalculated in _get_accounts_data for display months only
        profit_loss_total = sum(profit_loss_totals.values())

        return {
            'profit_loss_accounts': profit_loss_accounts_data,
            'profit_loss_totals': profit_loss_totals,
            'profit_loss_total': profit_loss_total
        }

    def _get_accounts_data(self):
        """Get accounts data with monthly balances"""
        # Get all accounts
        account_obj = self.env['account.account']
        company_domain = [('company_id', '=', self.company_id.id)]

        # Filter by selected accounts if any
        if self.account_ids:
            company_domain.append(('id', 'in', self.account_ids.ids))

        # Filter by balance if needed
        if self.display_accounts == 'balance_not_zero':
            company_domain.append(('balance', '!=', 0))

        accounts = account_obj.search(company_domain)

        # Get all months in range for calculation
        all_months = self._get_months_in_range()

        # Get months to display (may be filtered)
        display_months = self._get_months_for_display()

        # Group accounts by type
        asset_accounts = []
        liability_accounts = []
        equity_accounts = []

        # Totals by month - initialize for ALL months first
        asset_totals = {month: 0.0 for month in all_months}
        liability_totals = {month: 0.0 for month in all_months}
        equity_totals = {month: 0.0 for month in all_months}

        for account in accounts:
            monthly_balances = self._get_account_monthly_balances(account)
            total_balance = sum(monthly_balances.values())

            account_data = {
                'id': account.id,
                'code': account.code,
                'name': account.name,
                'monthly_balances': monthly_balances,
                'total_balance': total_balance
            }

            # Define account types for each group based on name
            asset_type_names = [
                'Receivable',
                'Bank and Cash',
                'Credit Card',
                'Current Assets',
                'Non-current Assets',
                'Prepayments',
                'Fixed Assets'
            ]

            liability_type_names = [
                'Payable',
                'Current Liabilities',
                'Non-current Liabilities'
            ]

            equity_type_names = [
                'Equity'
                # 'Current Year Earnings' dihilangkan sesuai permintaan
            ]

            # Categorize account and update totals
            if account.user_type_id.name in asset_type_names:
                asset_accounts.append(account_data)
                for month, balance in monthly_balances.items():
                    asset_totals[month] += balance
            elif account.user_type_id.name in liability_type_names:
                liability_accounts.append(account_data)
                for month, balance in monthly_balances.items():
                    liability_totals[month] += balance
            elif account.user_type_id.name in equity_type_names:
                equity_accounts.append(account_data)
                for month, balance in monthly_balances.items():
                    equity_totals[month] += balance

        # Sort accounts by code
        asset_accounts.sort(key=lambda x: x['code'])
        liability_accounts.sort(key=lambda x: x['code'])
        equity_accounts.sort(key=lambda x: x['code'])

        # Calculate totals for display months only
        asset_total = sum(asset_totals[month] for month in display_months)
        liability_total = sum(liability_totals[month] for month in display_months)
        equity_total = sum(equity_totals[month] for month in display_months)

        # Get profit/loss data
        profit_loss_data = self._get_profit_loss_data()
        profit_loss_accounts = profit_loss_data['profit_loss_accounts']
        profit_loss_totals = profit_loss_data['profit_loss_totals']
        profit_loss_total = sum(profit_loss_totals[month] for month in display_months)

        # Calculate balance totals: Total Assets + Total Liabilities + Total Equity + PnL
        balance_totals = {
            month: asset_totals[month] + liability_totals[month] + equity_totals[month]
            for month in display_months
        }
        balance_total = asset_total + liability_total + equity_total

        # Filter totals to only include display months
        display_asset_totals = {month: asset_totals[month] for month in display_months}
        display_liability_totals = {month: liability_totals[month] for month in display_months}
        display_equity_totals = {month: equity_totals[month] for month in display_months}
        display_profit_loss_totals = {month: profit_loss_totals[month] for month in display_months}

        return {
            'months': display_months,
            'all_months': all_months,
            'asset_accounts': asset_accounts,
            'liability_accounts': liability_accounts,
            'equity_accounts': equity_accounts,
            'profit_loss_accounts': profit_loss_accounts,
            'asset_totals': display_asset_totals,
            'liability_totals': display_liability_totals,
            'equity_totals': display_equity_totals,
            'profit_loss_totals': display_profit_loss_totals,
            'profit_loss_total': profit_loss_total,
            'asset_total': asset_total,
            'liability_total': liability_total,
            'equity_total': equity_total,
            'balance_totals': balance_totals,
            'balance_total': balance_total
        }

    def get_report_values(self):
        """Get values for report rendering"""
        self.ensure_one()

        data = {
            'wizard_id': self.id,
            'company_id': self.company_id.id,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'target_moves': self.target_moves,
            'display_accounts': self.display_accounts,
            'show_monthly_comparison': self.show_monthly_comparison,
            'show_accumulated_balance': self.show_accumulated_balance,
            'show_recent_months_only': self.show_recent_months_only,
            'recent_months_count': self.recent_months_count
        }

        # Get accounts data
        accounts_data = self._get_accounts_data()
        data.update(accounts_data)

        return data

    def view_report(self):
        """View report in Odoo interface"""
        self.ensure_one()

        return {
            'type': 'ir.actions.client',
            'name': 'Balance Sheet',
            'tag': 'fits.balance.sheet',
            'context': {'wizard_id': self.id}
        }



    def generate_xlsx(self):
        """Generate XLSX report"""
        self.ensure_one()

        # Pastikan ID wizard dilewatkan dengan benar
        # Gunakan ids untuk memastikan objek wizard dilewatkan ke report
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'fits_get_accounting_report_bs.balance_sheet_xlsx',
            'datas': {'ids': [self.id], 'model': 'fits.balance.sheet'},
            'context': {'active_id': self.id, 'active_model': 'fits.balance.sheet'},
        }



    @api.model
    def _get_default_financial_year(self):
        return self.env.user.company_id.financial_year

    @api.model
    def _get_default_company(self):
        return self.env.user.company_id

    financial_year = fields.Selection(
        [('april_march', '1 April to 31 March'),
         ('july_june', '1 july to 30 June'),
         ('january_december', '1 Jan to 31 Dec')],
        string='Financial Year', default=_get_default_financial_year)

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
        ('custom', 'Custom')],
        string='Date Range',
        default='this_month',
        required=True
    )
    date_from = fields.Date(
        string='Start Date'
    )
    date_to = fields.Date(
        string='End Date'
    )
    target_moves = fields.Selection([
        ('all_entries', 'All Entries'),
        ('posted_only', 'Posted Only')],
        string='Target Moves',
        default='posted_only',
        required=True
    )
    display_accounts = fields.Selection([
        ('all', 'All'),
        ('balance_not_zero', 'With balance not equal to zero')],
        string='Display Accounts',
        default='balance_not_zero',
        required=True
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=_get_default_company,
        required=True
    )
    account_ids = fields.Many2many(
        'account.account',
        string='Accounts',
        domain="[('company_id', '=', company_id)]"
    )
    journal_ids = fields.Many2many(
        'account.journal',
        string='Journals',
        required=True,
        default=lambda self: self.env['account.journal'].search([])
    )
    show_monthly_comparison = fields.Boolean(
        string='Show Monthly Comparison',
        default=True,
        help="Show monthly comparison in the report"
    )
    show_accumulated_balance = fields.Boolean(
        string='Show Accumulated Balance',
        default=False,
        help="Show accumulated balance for each month (running balance)"
    )
    show_recent_months_only = fields.Boolean(
        string='Show Recent Months Only',
        default=False,
        help="Show only the most recent months in the report"
    )
    recent_months_count = fields.Integer(
        string='Recent Months Count',
        default=4,
        help="Number of recent months to display"
    )
