odoo.define('fits_get_accounting_report_bs.DynamicBsMain', function(require) {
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
    var framework = require('web.framework');
    var round_di = utils.round_decimals;
    var QWeb = core.qweb;
    var _t = core._t;
    var exports = {};

    // No explicit loading needed

    var DynamicBsMain = Widget.extend({
        template: 'FitsBalanceSheetMain',
        events: {
            'click #pdf': 'print_pdf',
            'click #xlsx': 'print_xlsx',
            'click #filter_apply_button': 'update_with_filter',
            'click #date_from': 'preventDef',
            'click #date_to': 'preventDef'
        },
        preventDef: function(e) {
            e.stopPropagation();
        },
        init: function(view, code) {
            this._super(view, code);
            this.action_manager = view;
            this.wizard_id = code.context && code.context.wizard_id ? code.context.wizard_id : null;
            this.session = session;
        },
        start: function() {
            var self = this;
            self.initial_render = true;

            // Initialize filter_data with default values
            self.filter_data = {
                date_from: '',
                date_to: '',
                target_moves: 'all'
            };

            if (!self.wizard_id) {
                console.log("Creating new wizard");
                new Model('fits.balance.sheet').call('create', [{}])
                .then(function(record) {
                    self.wizard_id = record;
                    console.log("New wizard ID:", self.wizard_id);
                    self.plot_data(self.initial_render);
                })
                .fail(function(error) {
                    console.error("Failed to create wizard:", error);
                });
            } else {
                console.log("Using existing wizard ID:", self.wizard_id);
                self.plot_data(self.initial_render);
            }
        },
        print_pdf: function(e) {
            e.preventDefault();
            var self = this;
            new Model('fits.balance.sheet').call('get_report_values', [[self.wizard_id]])
            .then(function(data) {
                var action = {
                    'type': 'ir.actions.report.xml',
                    'report_type': 'qweb-pdf',
                    'report_name': 'fits_get_accounting_report_bs.balance_sheet_report',
                    'report_file': 'fits_get_accounting_report_bs.balance_sheet_report',
                    'data': {
                        'js_data': data
                    },
                    'context': {
                        'active_model': 'fits.balance.sheet',
                        'landscape': 1,
                        'from_js': true
                    },
                    'display_name': 'Balance Sheet',
                };
                return self.do_action(action);
            });
        },
        print_xlsx: function() {
            var self = this;
            console.log("Exporting XLSX for wizard ID:", self.wizard_id);

            if (!self.wizard_id) {
                console.error("No wizard ID available for XLSX export");
                return;
            }

            // Pastikan wizard_id adalah integer
            var wizardId = parseInt(self.wizard_id, 10);
            if (isNaN(wizardId)) {
                console.error("Invalid wizard ID:", self.wizard_id);
                return;
            }

            framework.blockUI();
            new Model('fits.balance.sheet').call('generate_xlsx', [[wizardId]])
            .then(function(result) {
                framework.unblockUI();
                console.log("XLSX export action received:", result);
                if (result) {
                    self.do_action(result);
                } else {
                    console.error("Empty result from generate_xlsx");
                }
            })
            .fail(function(error) {
                framework.unblockUI();
                console.error("Error exporting XLSX:", error);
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
            // Kode di bawah ini tidak akan pernah dijalankan karena sudah ada return di atas
            // return without_sign;
        },

        // Fungsi untuk memformat angka dengan separator ribuan
        formatNumber: function(value) {
            if (value === undefined || value === null) return '0,00';

            // Jika nilai mendekati nol (untuk mengatasi masalah floating point)
            if (Math.abs(value) < 0.001) {
                return '0,00';
            }

            return parseFloat(value).toLocaleString('id-ID', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });
        },
        update_with_filter: function(event) {
            event.preventDefault();
            var self = this;

            self.loader_disable_ui();

            var output = {};

            try {
                // Date filter
                var $dateFrom = self.$el.find("#date_from");
                if ($dateFrom.length && $dateFrom.val()) {
                    var dateObject = $dateFrom.datepicker("getDate");
                    if (dateObject) {
                        var dateString = $.datepicker.formatDate("yy-mm-dd", dateObject);
                        output.date_from = dateString;
                    }
                }

                var $dateTo = self.$el.find("#date_to");
                if ($dateTo.length && $dateTo.val()) {
                    var dateObject = $dateTo.datepicker("getDate");
                    if (dateObject) {
                        var dateString = $.datepicker.formatDate("yy-mm-dd", dateObject);
                        output.date_to = dateString;
                    }
                }

                // Target moves
                var $targetMoves = self.$el.find("#target_moves");
                if ($targetMoves.length) {
                    output.target_moves = $targetMoves.val();
                }

                new Model('fits.balance.sheet').call('write', [self.wizard_id, output])
                .then(function() {
                    // Tidak menggunakan parameter res karena tidak diperlukan
                    self.plot_data(false); // false to not re-render the filter section
                })
                .fail(function(error) {
                    self.loader_enable_ui();
                    console.error("Error updating filter:", error);
                });
            } catch (e) {
                self.loader_enable_ui();
                console.error("Error in update_with_filter:", e);
            }
        },

        plot_data: function(initial_render = true) {
            var self = this;
            self.loader_disable_ui();

            new Model('fits.balance.sheet').call('get_report_values', [[self.wizard_id]])
            .then(function(data) {
                // Update filter data with values from server
                self.filter_data = data;

                // Render filter section if initial render
                if (initial_render) {
                    self.$('.fits-control-panel').html(QWeb.render('FitsBalanceSheetButtons', {
                        filter_data: data,
                    }));

                    // Initialize date pickers
                    self.$el.find('#date_from').datepicker({
                        dateFormat: 'mm/dd/yy',
                        autoSize: true,
                        changeMonth: true,
                        changeYear: true,
                    });

                    self.$el.find('#date_to').datepicker({
                        dateFormat: 'mm/dd/yy',
                        autoSize: true,
                        changeMonth: true,
                        changeYear: true,
                    });

                    // Add event listeners for buttons
                    self.$el.find('#filter_apply_button').on('click', function(e) {
                        self.update_with_filter(e);
                    });

                    // Event handler untuk tombol xlsx sudah didefinisikan di events
                    // Menghapus binding tambahan untuk menghindari duplikasi
                    // self.$el.find('#xlsx').on('click', function() {
                    //     self.print_xlsx();
                    // });
                }

                // Clear and render content
                var node = self.$('.fits-data-container-orig');
                var last;
                while (last = node.lastChild) node.removeChild(last);

                // Tambahkan fungsi format ke data
                var formattedData = $.extend(true, {}, data);

                // Format semua nilai numerik dengan separator
                if (formattedData.asset_accounts) {
                    formattedData.asset_accounts.forEach(function(account) {
                        account.formatted_total_balance = self.formatNumber(account.total_balance);
                        for (var month in account.monthly_balances) {
                            account.monthly_balances[month + '_formatted'] = self.formatNumber(account.monthly_balances[month]);
                        }
                    });
                }

                if (formattedData.liability_accounts) {
                    formattedData.liability_accounts.forEach(function(account) {
                        account.formatted_total_balance = self.formatNumber(account.total_balance);
                        for (var month in account.monthly_balances) {
                            account.monthly_balances[month + '_formatted'] = self.formatNumber(account.monthly_balances[month]);
                        }
                    });
                }

                if (formattedData.equity_accounts) {
                    formattedData.equity_accounts.forEach(function(account) {
                        account.formatted_total_balance = self.formatNumber(account.total_balance);
                        for (var month in account.monthly_balances) {
                            account.monthly_balances[month + '_formatted'] = self.formatNumber(account.monthly_balances[month]);
                        }
                    });
                }

                // Format total values
                formattedData.asset_total_formatted = self.formatNumber(formattedData.asset_total);
                formattedData.liability_total_formatted = self.formatNumber(formattedData.liability_total);
                formattedData.equity_total_formatted = self.formatNumber(formattedData.equity_total);
                formattedData.profit_loss_total_formatted = self.formatNumber(formattedData.profit_loss_total);

                // Format monthly totals
                for (var month in formattedData.asset_totals) {
                    formattedData.asset_totals[month + '_formatted'] = self.formatNumber(formattedData.asset_totals[month]);
                    formattedData.liability_totals[month + '_formatted'] = self.formatNumber(formattedData.liability_totals[month]);
                    formattedData.equity_totals[month + '_formatted'] = self.formatNumber(formattedData.equity_totals[month]);
                    formattedData.profit_loss_totals[month + '_formatted'] = self.formatNumber(formattedData.profit_loss_totals[month]);

                    // Calculate balance totals for each month
                    if (!formattedData.balance_totals) formattedData.balance_totals = {};

                    // Hitung balance dengan menjumlahkan semua komponen
                    var monthlyBalance = formattedData.asset_totals[month] +
                                        formattedData.liability_totals[month] +
                                        formattedData.equity_totals[month] 
                                        // +
                                        // formattedData.profit_loss_totals[month]
                                        ;

                    // Jika nilai mendekati nol, set ke 0 untuk menghindari -0.00
                    if (Math.abs(monthlyBalance) < 0.001) {
                        monthlyBalance = 0;
                    }

                    formattedData.balance_totals[month] = monthlyBalance;
                    formattedData.balance_totals[month + '_formatted'] = self.formatNumber(monthlyBalance);
                }

                // Calculate total balance
                var totalBalance = formattedData.asset_total +
                                  formattedData.liability_total +
                                  formattedData.equity_total +
                                  formattedData.profit_loss_total;

                // Jika nilai mendekati nol, set ke 0 untuk menghindari -0.00
                if (Math.abs(totalBalance) < 0.001) {
                    totalBalance = 0;
                }

                formattedData.balance_total = totalBalance;
                formattedData.balance_total_formatted = self.formatNumber(totalBalance);

                // Render content with formatted data
                self.$('.fits-data-container-orig').html(QWeb.render('FitsBalanceSheetContent', formattedData));
                self.loader_enable_ui();
            });
        },
        loader_disable_ui: function() {
            $('.fits-main-container').addClass('fits-blur-div');
            $('#fits-loader').show();
        },
        loader_enable_ui: function() {
            $('.fits-main-container').removeClass('fits-blur-div');
            $('#fits-loader').hide();
        }
    });

    core.action_registry.add('fits.balance.sheet', DynamicBsMain);

    return DynamicBsMain;
});
