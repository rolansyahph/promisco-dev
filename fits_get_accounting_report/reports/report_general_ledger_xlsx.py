# _*_ coding: utf-8
from odoo import models, fields, api, _

from datetime import datetime
try:
    from odoo.addons.fits_get_accounting_report.report.report_xlsx import ReportXlsx
    from xlsxwriter.utility import xl_rowcol_to_cell
except ImportError:
    ReportXlsx = object

DATE_DICT = {
    '%m/%d/%Y' : 'mm/dd/yyyy',
    '%Y/%m/%d' : 'yyyy/mm/dd',
    '%m/%d/%y' : 'mm/dd/yy',
    '%d/%m/%Y' : 'dd/mm/yyyy',
    '%d/%m/%y' : 'dd/mm/yy',
    '%d-%m-%Y' : 'dd-mm-yyyy',
    '%d-%m-%y' : 'dd-mm-yy',
    '%m-%d-%Y' : 'mm-dd-yyyy',
    '%m-%d-%y' : 'mm-dd-yy',
    '%Y-%m-%d' : 'yyyy-mm-dd',
    '%f/%e/%Y' : 'm/d/yyyy',
    '%f/%e/%y' : 'm/d/yy',
    '%e/%f/%Y' : 'd/m/yyyy',
    '%e/%f/%y' : 'd/m/yy',
    '%f-%e-%Y' : 'm-d-yyyy',
    '%f-%e-%y' : 'm-d-yy',
    '%e-%f-%Y' : 'd-m-yyyy',
    '%e-%f-%y' : 'd-m-yy'
}

class FitsGeneralLedgerXlsx(ReportXlsx):

    def _define_formats(self, workbook):
        """ Add cell formats to current workbook.
        Available formats:
         * format_title
         * format_header
        """
        self.format_title = workbook.add_format({
            'bold': True,
            'align': 'center',
            'font_size': 12,
            'font': 'Arial',
            'border': False
        })
        self.format_header = workbook.add_format({
            'bold': True,
            'font_size': 10,
            'font': 'Arial',
            'align': 'center',
            #'border': True
        })
        self.content_header = workbook.add_format({
            'bold': False,
            'font_size': 10,
            'align': 'center',
            'font': 'Arial',
            'border': True,
            'text_wrap': True,
        })
        self.content_header_date = workbook.add_format({
            'bold': False,
            'font_size': 10,
            'border': True,
            'align': 'center',
            'font': 'Arial',
        })
        self.line_header = workbook.add_format({
            'bold': True,
            'font_size': 10,
            'align': 'center',
            'top': True,
            'font': 'Arial',
            'bottom': True,
        })
        self.line_header_left = workbook.add_format({
            'bold': True,
            'font_size': 10,
            'align': 'left',
            'top': True,
            'font': 'Arial',
            'bottom': True,
        })
        self.line_header_light = workbook.add_format({
            'bold': False,
            'font_size': 10,
            'align': 'center',
            #'top': True,
            #'bottom': True,
            'font': 'Arial',
            'text_wrap': True,
            'valign': 'top'
        })
        self.line_header_light_date = workbook.add_format({
            'bold': False,
            'font_size': 10,
            #'top': True,
            #'bottom': True,
            'font': 'Arial',
            'align': 'center',
        })
        self.line_header_light_initial = workbook.add_format({
            'italic': True,
            'font_size': 10,
            'align': 'center',
            'font': 'Arial',
            'bottom': True,
            'text_wrap': True,
            'valign': 'top'
        })
        self.line_header_light_ending = workbook.add_format({
            'italic': True,
            'font_size': 10,
            'align': 'center',
            'top': True,
            'font': 'Arial',
            'text_wrap': True,
            'valign': 'top'
        })

    def prepare_report_filters(self, filter):
        """It is writing under second page"""
        self.row_pos_2 += 2
        if filter:
            # Date from
            self.sheet_2.write_string(self.row_pos_2, 0, _('Date from'),
                                    self.format_header)
            self.sheet_2.write_datetime(self.row_pos_2, 1, self.convert_to_date(str(filter['date_from']) or ''),
                                    self.content_header_date)
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Date to'),
                                    self.format_header)
            self.sheet_2.write_datetime(self.row_pos_2, 1, self.convert_to_date(str(filter['date_to']) or ''),
                                    self.content_header_date)
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Target moves'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter['target_moves'],
                                    self.content_header)
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Display accounts'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter['display_accounts'],
                                    self.content_header)
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Sort by'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter['sort_accounts_by'],
                                    self.content_header)
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Initial Balance'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter['initial_balance'],
                                    self.content_header)
            self.row_pos_2 += 1

            # Division
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Division'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter.get('divisi', 'All'),
                                    self.content_header)

            # Branch
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Branch'),
                                    self.format_header)
            self.sheet_2.write_string(self.row_pos_2, 1, filter.get('branch', 'All'),
                                    self.content_header)

            # Journals
            self.row_pos_2 += 2
            self.sheet_2.write_string(self.row_pos_2, 0, _('Journals'),
                                    self.format_header)
            j_list = ', '.join([lt or '' for lt in filter.get('journals')])
            self.sheet_2.write_string(self.row_pos_2, 1, j_list,
                                      self.content_header)

            # Partners
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Partners'),
                                                 self.format_header)
            p_list = ', '.join([lt or '' for lt in filter.get('partners')])
            self.sheet_2.write_string(self.row_pos_2, 1, p_list,
                                      self.content_header)

            # Accounts
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Accounts'),
                                    self.format_header)
            a_list = ', '.join([lt or '' for lt in filter.get('accounts')])
            self.sheet_2.write_string(self.row_pos_2, 1, a_list,
                                      self.content_header)

            # Account Tags
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Account Tags'),
                                      self.format_header)
            a_list = ', '.join([lt or '' for lt in filter.get('account_tags')])
            self.sheet_2.write_string(self.row_pos_2, 1, a_list,
                                      self.content_header)

            # Analytic Accounts
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Analytic Accounts'),
                                      self.format_header)
            a_list = ', '.join([lt or '' for lt in filter.get('analytics')])
            self.sheet_2.write_string(self.row_pos_2, 1, a_list,
                                      self.content_header)

            # Analytic Tags
            self.row_pos_2 += 1
            self.sheet_2.write_string(self.row_pos_2, 0, _('Analytic Tags'),
                                      self.format_header)
            a_list = ', '.join([lt or '' for lt in filter.get('analytic_tags')])
            self.sheet_2.write_string(self.row_pos_2, 1, a_list,
                                      self.content_header)

    def prepare_report_contents(self, data, acc_lines, filter):
        data = data[0]
        self.row_pos += 3

        if filter.get('include_details', False):
            # Header sesuai dengan format yang diinginkan
            self.sheet.write_string(self.row_pos, 0, _('Date'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 1, _('COA'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 2, _('Account Name'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 3, _('No Transaksi'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 4, _('Division'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 5, _('Branch'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 6, _('Analytic Account'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 7, _('Reference'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 8, _('JRNL'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 9, _('Partner'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 10, _('Move'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 11, _('Entry Label'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 12, _('Debit'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 13, _('Credit'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 14, _('Balance'),
                                    self.format_header)
        else:
            # Header untuk tampilan tanpa detail
            self.sheet.write_string(self.row_pos, 0, _('COA'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 1, _('Account Name'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 2, _('Debit'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 3, _('Credit'),
                                    self.format_header)
            self.sheet.write_string(self.row_pos, 4, _('Balance'),
                                    self.format_header)

        if acc_lines:
            if filter.get('include_details', False):
                # Dengan detail
                for line in acc_lines:
                    account_id = acc_lines[line].get('id')
                    count, offset, sub_lines = self.record.build_detailed_move_lines(offset=0, account=account_id,
                                                                                     fetch_range=1000000)

                    for sub_line in sub_lines:
                        if sub_line.get('move_name') == 'Initial Balance':
                            self.row_pos += 1
                            self.sheet.write_string(self.row_pos, 0, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 1, acc_lines[line].get('code'), self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 2, acc_lines[line].get('name'), self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 3, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 4, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 5, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 6, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 7, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 8, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 9, '', self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 10, sub_line.get('move_name'), self.line_header_light_initial)
                            self.sheet.write_string(self.row_pos, 11, '', self.line_header_light_initial)
                            self.sheet.write_number(self.row_pos, 12, float(sub_line.get('debit')), self.line_header_light_initial)
                            self.sheet.write_number(self.row_pos, 13, float(sub_line.get('credit')), self.line_header_light_initial)
                            self.sheet.write_number(self.row_pos, 14, float(sub_line.get('balance')), self.line_header_light_initial)

                        elif sub_line.get('move_name') not in ['Initial Balance','Ending Balance']:
                            self.row_pos += 1
                            self.sheet.write_datetime(self.row_pos, 0, self.convert_to_date(sub_line.get('ldate')),
                                                    self.line_header_light_date)
                            self.sheet.write_string(self.row_pos, 1, acc_lines[line].get('code'),
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 2, acc_lines[line].get('name'),
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 3, sub_line.get('no_transaksi') or '',
                                                    self.line_header_light)

                            # Division
                            divisi_id = sub_line.get('divisi_id')
                            divisi_name = ''
                            if divisi_id:
                                divisi = self.env['hr.employee.devisi'].browse(divisi_id)
                                divisi_name = divisi.name if divisi else ''
                            self.sheet.write_string(self.row_pos, 4, divisi_name,
                                                    self.line_header_light)

                            # Branch
                            branch = sub_line.get('branch')
                            branch_name = dict(self.record._fields['branch'].selection).get(branch, '')
                            self.sheet.write_string(self.row_pos, 5, branch_name,
                                                    self.line_header_light)

                            # Analytic Account - hanya tampilkan jika benar-benar ada pada move line ini
                            analytic_name = sub_line.get('analytic_name', '')
                            self.sheet.write_string(self.row_pos, 6, analytic_name or '',
                                                    self.line_header_light)

                            self.sheet.write_string(self.row_pos, 7, sub_line.get('lref') or '',
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 8, sub_line.get('lcode'),
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 9, sub_line.get('partner_name') or '',
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 10, sub_line.get('move_name'),
                                                    self.line_header_light)
                            self.sheet.write_string(self.row_pos, 11, sub_line.get('lname') or '',
                                                    self.line_header_light)
                            self.sheet.write_number(self.row_pos, 12,
                                                    float(sub_line.get('debit')),self.line_header_light)
                            self.sheet.write_number(self.row_pos, 13,
                                                    float(sub_line.get('credit')),self.line_header_light)
                            self.sheet.write_number(self.row_pos, 14,
                                                    float(sub_line.get('balance')),self.line_header_light)

                        else: # Ending Balance
                            self.row_pos += 1
                            self.sheet.write_string(self.row_pos, 0, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 1, acc_lines[line].get('code'), self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 2, acc_lines[line].get('name'), self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 3, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 4, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 5, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 6, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 7, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 8, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 9, '', self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 10, sub_line.get('move_name'), self.line_header_light_ending)
                            self.sheet.write_string(self.row_pos, 11, '', self.line_header_light_ending)
                            self.sheet.write_number(self.row_pos, 12, float(sub_line.get('debit')), self.line_header_light_ending)
                            self.sheet.write_number(self.row_pos, 13, float(sub_line.get('credit')), self.line_header_light_ending)
                            self.sheet.write_number(self.row_pos, 14, float(sub_line.get('balance')), self.line_header_light_ending)
            else:
                # Tanpa detail, hanya tampilkan akun
                for line in acc_lines:
                    self.row_pos += 1
                    self.sheet.write_string(self.row_pos, 0, acc_lines[line].get('code'), self.line_header_left)
                    self.sheet.write_string(self.row_pos, 1, acc_lines[line].get('name'), self.line_header_left)
                    self.sheet.write_number(self.row_pos, 2, float(acc_lines[line].get('debit')), self.line_header)
                    self.sheet.write_number(self.row_pos, 3, float(acc_lines[line].get('credit')), self.line_header)
                    self.sheet.write_number(self.row_pos, 4, float(acc_lines[line].get('balance')), self.line_header)

    def _format_float_and_dates(self, currency_id, lang_id):

        self.line_header.num_format = currency_id.excel_format
        self.line_header_light.num_format = currency_id.excel_format
        self.line_header_light_initial.num_format = currency_id.excel_format
        self.line_header_light_ending.num_format = currency_id.excel_format


        self.line_header_light_date.num_format = DATE_DICT.get(lang_id.date_format, 'dd/mm/yyyy')
        self.content_header_date.num_format = DATE_DICT.get(lang_id.date_format, 'dd/mm/yyyy')

    def convert_to_date(self, datestring=False):
        if datestring:
            try:
                datestring = fields.Date.from_string(datestring).strftime(self.language_id.date_format)
                return datetime.strptime(datestring, self.language_id.date_format)
            except Exception:
                return datetime.now()
        else:
            return datetime.now()

    def generate_xlsx_report(self, workbook, data, record):

        self._define_formats(workbook)
        self.row_pos = 0
        self.row_pos_2 = 0

        self.record = record # Wizard object

        self.sheet = workbook.add_worksheet('General Ledger')
        self.sheet_2 = workbook.add_worksheet('Filters')
        # Sesuaikan lebar kolom dengan format yang diinginkan
        self.sheet.set_column(0, 0, 18)  # Date - diperlebar agar tanggal tidak terpotong
        self.sheet.set_column(1, 1, 15)  # COA
        self.sheet.set_column(2, 2, 30)  # Account Name
        self.sheet.set_column(3, 3, 15)  # No Transaksi
        self.sheet.set_column(4, 4, 15)  # Division
        self.sheet.set_column(5, 5, 15)  # Branch
        self.sheet.set_column(6, 6, 20)  # Analytic Account
        self.sheet.set_column(7, 7, 15)  # Reference
        self.sheet.set_column(8, 8, 10)  # JRNL
        self.sheet.set_column(9, 9, 20)  # Partner
        self.sheet.set_column(10, 10, 15) # Move
        self.sheet.set_column(11, 11, 25) # Entry Label
        self.sheet.set_column(12, 12, 15) # Debit
        self.sheet.set_column(13, 13, 15) # Credit
        self.sheet.set_column(14, 14, 15) # Balance

        self.sheet_2.set_column(0, 0, 35)
        self.sheet_2.set_column(1, 1, 25)
        self.sheet_2.set_column(2, 2, 25)
        self.sheet_2.set_column(3, 3, 25)
        self.sheet_2.set_column(4, 4, 25)
        self.sheet_2.set_column(5, 5, 25)
        self.sheet_2.set_column(6, 6, 25)

        # Menggunakan freeze panes agar header tetap terkunci saat scroll
        # Parameter: (row, col) - semua baris di atas row dan semua kolom di kiri col akan tetap terlihat
        # Nilai 4 untuk row karena ada 3 baris header (judul, periode, dan header kolom)
        # Nilai 0 untuk col agar tidak ada kolom yang terkunci saat scroll horizontal
        # Catatan: Untuk Excel, freeze_panes(4, 0) akan membekukan 4 baris pertama
        self.sheet.freeze_panes(5, 0)

        self.sheet.screen_gridlines = False
        self.sheet_2.screen_gridlines = False
        self.sheet_2.protect()

        # For Formating purpose
        lang = self.env.user.lang
        self.language_id = self.env['res.lang'].search([('code','=',lang)])[0]
        self._format_float_and_dates(self.env.user.company_id.currency_id, self.language_id)

        if record:
            data = record.read()
            self.sheet.merge_range(0, 0, 0, 14, 'General Ledger'+' - '+data[0]['company_id'][1], self.format_title)
            self.dateformat = self.env.user.lang
            filters, account_lines = record.get_report_datas()

            # Tambahkan informasi periode di bawah judul
            if filters.get('date_from') and filters.get('date_to'):
                period_str = 'Period: ' + str(filters.get('date_from')) + ' to ' + str(filters.get('date_to'))
                self.sheet.merge_range(1, 0, 1, 14, period_str, self.format_header)
                self.row_pos += 1  # Tambahkan baris untuk periode

            # Filter section
            self.prepare_report_filters(filters)
            # Content section
            self.prepare_report_contents(data, account_lines, filters)

FitsGeneralLedgerXlsx('report.fits_get_accounting_report.general_ledger_xlsx','fits.general.ledger')
