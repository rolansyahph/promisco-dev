odoo.define('fits_get_accounting_report.DynamicGlMain', function(require) {
    'use strict';
    var ActionManager = require('web.ActionManager');
    var Dialog = require('web.Dialog');
    var FavoriteMenu = require('web.FavoriteMenu');
    var web_client = require('web.web_client');
    var ajax = require('web.ajax');
    var core = require('web.core');
    var Widget = require('web.Widget');
    var formats = require('web.formats');
    var Model = require('web.Model');
    var time = require('web.time');
    var session = require('web.session');
    var utils = require('web.utils');
    var round_di = utils.round_decimals;
    var QWeb = core.qweb;
    var _t = core._t;
    var exports = {};

    var DynamicGlMain = Widget.extend({
        template: 'FitsDynamicGlMain',
        events: {
            'click #filter_apply_button': 'update_with_filter',
            'click #pdf': 'print_pdf',
            'click #xlsx': 'print_xlsx',
            'click .view-source': 'view_move_line',
            'click .py-mline': 'fetch_move_lines',
            'click .py-mline-page': 'fetch_move_lines_by_page',
            'click #date_from': 'preventDef',
            'click #date_to': 'preventDef'
        },
        preventDef: function(e) {
            e.stopPropagation();
        },
        init: function(view, code) {
            this._super(view, code);
            this.wizard_id = code.context.wizard_id | null;
            this.session = session;
        },
        start: function() {
            var self = this;
            self.initial_render = true;
            if (!self.wizard_id) {
                new Model('fits.general.ledger').call('create', [{res_model: this.res_model}])
                .then(function(record) {
                    self.wizard_id = record;
                    self.plot_data(self.initial_render);
                })
            } else {
                self.plot_data(self.initial_render);
            }
        },
        print_pdf: function(e) {
            e.preventDefault();
            var self = this;
            new Model('fits.general.ledger').call('get_report_datas', [[self.wizard_id]])
            .then(function(data) {
                var action = {
                    'type': 'ir.actions.report.xml',
                    'report_type': 'qweb-pdf',
                    'report_name': 'fits_get_accounting_report.general_ledger',
                    'report_file': 'fits_get_accounting_report.general_ledger',
                    'data': {
                        'js_data': data
                    },
                    'context': {
                        'active_model': 'fits.general.ledger',
                        'landscape': 1,
                        'from_js': true
                    },
                    'display_name': 'General Ledger',
                };
                return self.do_action(action);
            });
        },
        print_xlsx: function() {
            var self = this;
            new Model('fits.general.ledger').call('action_xlsx', [[self.wizard_id]])
            .then(function(action) {
                action.context.active_ids = [self.wizard_id];
                return self.do_action(action);
            });
        },
        formatWithSign: function(amount, formatOptions, sign) {
            var currency_id = session.get_currency(formatOptions.currency_id);
            var without_sign = formats.format_value(Math.abs(amount), {type: "float", digits: currency_id.digits});
            if (!amount) {
                return '-'
            };
            if (currency_id.position === "after") {
                return sign + '&nbsp;' + without_sign + '&nbsp;' + currency_id.symbol;
            } else {
                return currency_id.symbol + '&nbsp;' + sign + '&nbsp;' + without_sign;
            }
            return without_sign;
        },
        plot_data: function(initial_render = true) {
            var self = this;
            self.loader_disable_ui();
            var node = self.$('.py-data-container-orig');
            var last;
            while (last = node.lastChild) node.removeChild(last);
            new Model('fits.general.ledger').call('get_report_datas', [[self.wizard_id]])
            .then(function(datas) {
                self.filter_data = datas[0]
                self.account_data = datas[1]
                _.each(self.account_data, function(k, v) {
                    var formatOptions = {
                        currency_id: k.company_currency_id,
                        noSymbol: true,
                    };
                    k.debit = self.formatWithSign(k.debit, formatOptions, k.debit < 0 ? '-' : '');
                    k.credit = self.formatWithSign(k.credit, formatOptions, k.credit < 0 ? '-' : '');
                    k.balance = self.formatWithSign(k.balance, formatOptions, k.balance < 0 ? '-' : '');
                    k.ldate = k.ldate ? moment(k.ldate).format('DD-MM-YYYY') : '';
                    if (k.lines && k.lines.length > 0) {
                        _.each(k.lines, function(ks, vs) {
                            ks.debit = self.formatWithSign(ks.debit, formatOptions, ks.debit < 0 ? '-' : '');
                            ks.credit = self.formatWithSign(ks.credit, formatOptions, ks.credit < 0 ? '-' : '');
                            ks.balance = self.formatWithSign(ks.balance, formatOptions, ks.balance < 0 ? '-' : '');
                            ks.ldate = ks.ldate ? moment(ks.ldate).format('DD-MM-YYYY') : '';
                        });
                    }
                });
                if (initial_render) {
                    self.$('.fits-control-panel').html(QWeb.render('FitsFilterSection', {
                        filter_data: datas[0],
                    }));
                    self.$el.find('.divisi-multiple').select2({
                        placeholder: 'Select Division...',
                    });
                    self.$el.find('.branch-multiple').select2({
                        placeholder: 'Select Branch...',
                    });
                    self.$el.find('.journal-multiple').select2({
                        placeholder: 'Select Journal...',
                    });
                    self.$el.find('.account-multiple').select2({
                        placeholder: 'Select Account...',
                    });
                    self.$el.find('.partner-multiple').select2({
                        placeholder: 'Select Partner...',
                    });
                    self.$el.find('.analytic-multiple').select2({
                        placeholder: 'Select Analytic...',
                    });
                    self.$el.find('.analytic-tag-multiple').select2({
                        placeholder: 'Select Analytic Tag...',
                    });
                }
                self.$('.fits-data-container-orig').html(QWeb.render('FitsDataSection', {
                    account_data: datas[1]
                }));
                self.loader_enable_ui();
            });
        },
        gl_lines_by_page: function(offset, account_id) {
            var self = this;
            return new Model('fits.general.ledger').call('build_detailed_move_lines', [self.wizard_id, offset, account_id])
        },
        fetch_move_lines: function(event) {
            event.preventDefault();
            var self = this;
            var account_id = $(event.currentTarget).data('account-id');
            var offset = 0;
            var td = $(event.currentTarget).next('tr').find('td');
            if (td.length == 1) {
                self.loader_disable_ui();
                self.gl_lines_by_page(offset, account_id).then(function(datas) {
                    _.each(datas[2], function(k, v) {
                        var formatOptions = {
                            currency_id: k.company_currency_id,
                            noSymbol: true,
                        };
                        k.debit = self.formatWithSign(k.debit, formatOptions, k.debit < 0 ? '-' : '');
                        k.credit = self.formatWithSign(k.credit, formatOptions, k.credit < 0 ? '-' : '');
                        k.balance = self.formatWithSign(k.balance, formatOptions, k.balance < 0 ? '-' : '');
                        k.ldate = k.ldate ? moment(k.ldate).format('DD-MM-YYYY') : '';
                    });
                    $(event.currentTarget).next('tr').find('td .fits-mline-table-div').remove();
                    $(event.currentTarget).next('tr').find('td').append(QWeb.render('FitsSubSection', {
                        count: datas[0],
                        offset: datas[1],
                        account_data: datas[2],
                    }));
                    self.loader_enable_ui();
                })
            }
        },
        fetch_move_lines_by_page: function(event) {
            event.preventDefault();
            var self = this;
            var account_id = $(event.currentTarget).data('account-id');
            var offset = parseInt($(event.currentTarget).data('page-number')) - 1;
            var total_rows = parseInt($(event.currentTarget).data('count'));
            self.loader_disable_ui();
            self.gl_lines_by_page(offset, account_id).then(function(datas) {
                _.each(datas[2], function(k, v) {
                    var formatOptions = {
                        currency_id: k.company_currency_id,
                        noSymbol: true,
                    };
                    k.debit = self.formatWithSign(k.debit, formatOptions, k.debit < 0 ? '-' : '');
                    k.credit = self.formatWithSign(k.credit, formatOptions, k.credit < 0 ? '-' : '');
                    k.balance = self.formatWithSign(k.balance, formatOptions, k.balance < 0 ? '-' : '');
                    k.ldate = k.ldate ? moment(k.ldate).format('DD-MM-YYYY') : '';
                });
                $(event.currentTarget).parent().parent().parent().find('.fits-mline-table-div').remove();
                $(event.currentTarget).parent().parent().after(QWeb.render('FitsSubSection', {
                    count: datas[0],
                    offset: datas[1],
                    account_data: datas[2],
                }));
                self.loader_enable_ui();
            })
        },
        view_move_line: function(event) {
            event.preventDefault();
            var self = this;
            var context = {};
            var redirect_to_document = function(res_model, res_id, view_id) {
                var action = {
                    type: 'ir.actions.act_window',
                    view_type: 'form',
                    view_mode: 'form',
                    res_model: res_model,
                    views: [
                        [view_id || false, 'form']
                    ],
                    res_id: res_id,
                    target: 'current',
                    context: context,
                };
                self.do_action(action);
            };
            redirect_to_document('account.move', $(event.currentTarget).data('move-id'));
        },
        update_with_filter: function(event) {
            event.preventDefault();
            var self = this;
            self.initial_render = false;
            var output = {
                date_range: false
            };
            output.display_accounts = 'balance_not_zero';
            output.initial_balance = false;
            output.include_details = true;
            var journal_ids = [];
            var journal_list = $(".journal-multiple").select2('data')
            for (var i = 0; i < journal_list.length; i++) {
                journal_ids.push(parseInt(journal_list[i].id))
            }
            output.journal_ids = journal_ids
            var partner_ids = [];
            var partner_list = $(".partner-multiple").select2('data')
            for (var i = 0; i < partner_list.length; i++) {
                partner_ids.push(parseInt(partner_list[i].id))
            }
            output.partner_ids = partner_ids
            var account_ids = [];
            var account_list = $(".account-multiple").select2('data')
            for (var i = 0; i < account_list.length; i++) {
                account_ids.push(parseInt(account_list[i].id))
            }
            output.account_ids = account_ids
            if ($(".date_filter-multiple").select2('data').length === 1) {
                output.date_range = $(".date_filter-multiple").select2('data')[0].id
            }
            var options_list = $(".extra-multiple").select2('data')
            for (var i = 0; i < options_list.length; i++) {
                if (options_list[i].id === 'initial_balance') {
                    output.initial_balance = true;
                }
                if (options_list[i].id === 'bal_not_zero') {
                    output.display_accounts = 'balance_not_zero';
                }
                if (options_list[i].id === 'include_details') {
                    output.include_details = true;
                }
            }
            if ($("#date_from").val()) {
                var dateObject = $("#date_from").datepicker("getDate");
                var dateString = $.datepicker.formatDate("yy-mm-dd", dateObject);
                output.date_from = dateString;
            }
            if ($("#date_to").val()) {
                var dateObject = $("#date_to").datepicker("getDate");
                var dateString = $.datepicker.formatDate("yy-mm-dd", dateObject);
                output.date_to = dateString;
            }

            // Division
            var divisi_id = $(".divisi-multiple").select2('data');
            if (divisi_id.length === 1) {
                output.divisi_id = parseInt(divisi_id[0].id);
            }

            // Branch
            var branch = $(".branch-multiple").select2('data');
            if (branch.length === 1) {
                output.branch = branch[0].id;
            }

            new Model('fits.general.ledger').call('write', [self.wizard_id, output])
            .then(function(res) {
                self.plot_data(self.initial_render);
            });
        },
        loader_disable_ui: function() {
            $('.fits-main-container').addClass('fits-ui-disabled');
            $('.fits-main-container').css({
                'opacity': '0.4',
                'cursor': 'wait'
            });
            $('#fits-loader').css({
                'visibility': 'visible',
                'opacity': '1'
            });
        },
        loader_enable_ui: function() {
            $('.fits-main-container').removeClass('fits-ui-disabled');
            $('#fits-loader').css({
                'visibility': 'hidden'
            });
            $('.fits-main-container').css({
                'opacity': '1',
                'cursor': 'auto'
            });
        },
    });

    core.action_registry.add('fits.dynamic.gl', DynamicGlMain);
    return DynamicGlMain;
});
