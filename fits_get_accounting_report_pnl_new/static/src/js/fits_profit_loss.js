odoo.define('fits_get_accounting_report_pnl_new.DynamicPnlMain', function(require) {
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

    var DynamicPnlMain = Widget.extend({
        template: 'FitsProfitLossMain',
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
                target_moves: 'posted_only'
            };

            if (!self.wizard_id) {
                console.log("Creating new wizard");
                new Model('fits.profit.loss').call('create', [{}])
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
            new Model('fits.profit.loss').call('get_report_values', [[self.wizard_id]])
            .then(function(data) {
                var action = {
                    'type': 'ir.actions.report.xml',
                    'report_type': 'qweb-pdf',
                    'report_name': 'fits_get_accounting_report_pnl_new.profit_loss_report',
                    'report_file': 'fits_get_accounting_report_pnl_new.profit_loss_report',
                    'data': {
                        'js_data': data
                    },
                    'context': {
                        'active_model': 'fits.profit.loss',
                        'landscape': 1,
                        'from_js': true
                    },
                    'display_name': 'Profit and Loss',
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
            new Model('fits.profit.loss').call('generate_xlsx', [[wizardId]])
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

                new Model('fits.profit.loss').call('write', [self.wizard_id, output])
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

            new Model('fits.profit.loss').call('get_report_values', [[self.wizard_id]])
            .then(function(data) {
                // Update filter data with values from server
                self.filter_data = data;

                // Render filter section if initial render
                if (initial_render) {
                    try {
                        console.log("Rendering template FitsProfitLossButtons with data:", data);

                        // Check if template exists
                        var templateExists = false;
                        for (var key in QWeb.templates) {
                            if (key.indexOf('FitsProfitLossButtons') !== -1) {
                                templateExists = true;
                                console.log("Found template:", key);
                                break;
                            }
                        }

                        if (!templateExists) {
                            console.error("Template FitsProfitLossButtons not found in QWeb templates");
                            self.$('.fits-control-panel').html('<div class="alert alert-danger">Template FitsProfitLossButtons not found. Please check the console for more information.</div>');
                            return;
                        }

                        var rendered = QWeb.render('FitsProfitLossButtons', {
                            filter_data: data,
                        });
                        self.$('.fits-control-panel').html(rendered);
                    } catch (error) {
                        console.error("Error rendering filter template:", error);
                        self.$('.fits-control-panel').html('<div class="alert alert-danger">Error loading filter template. Please refresh the page or contact your administrator.</div>');
                    }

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
                }

                // Clear and render content
                var node = self.$('.fits-data-container-orig');
                var last;
                while (last = node.lastChild) node.removeChild(last);

                // Tambahkan fungsi format ke data
                var formattedData = $.extend(true, {}, data);

                // Format semua nilai numerik dengan separator
                if (formattedData.income_accounts) {
                    formattedData.income_accounts.forEach(function(account) {
                        account.formatted_total_balance = self.formatNumber(account.total_balance);
                        for (var month in account.monthly_balances) {
                            account.monthly_balances[month + '_formatted'] = self.formatNumber(account.monthly_balances[month]);
                        }
                    });
                }

                if (formattedData.expense_accounts) {
                    formattedData.expense_accounts.forEach(function(account) {
                        account.formatted_total_balance = self.formatNumber(account.total_balance);
                        for (var month in account.monthly_balances) {
                            account.monthly_balances[month + '_formatted'] = self.formatNumber(account.monthly_balances[month]);
                        }
                    });
                }

                // Format total values
                formattedData.income_total_formatted = self.formatNumber(formattedData.income_total);
                formattedData.expense_total_formatted = self.formatNumber(formattedData.expense_total);
                formattedData.profit_loss_total_formatted = self.formatNumber(formattedData.profit_loss_total);

                // Format monthly totals
                for (var month in formattedData.income_totals) {
                    formattedData.income_totals[month + '_formatted'] = self.formatNumber(formattedData.income_totals[month]);
                    formattedData.expense_totals[month + '_formatted'] = self.formatNumber(formattedData.expense_totals[month]);
                    formattedData.profit_loss_totals[month + '_formatted'] = self.formatNumber(formattedData.profit_loss_totals[month]);
                }

                // Render content with formatted data
                try {
                    console.log("Rendering template FitsProfitLossContent with data:", formattedData);

                    // Check if template exists
                    var templateExists = false;
                    for (var key in QWeb.templates) {
                        if (key.indexOf('FitsProfitLossContent') !== -1) {
                            templateExists = true;
                            console.log("Found template:", key);
                            break;
                        }
                    }

                    if (!templateExists) {
                        console.error("Template FitsProfitLossContent not found in QWeb templates");
                        self.$('.fits-data-container-orig').html('<div class="alert alert-danger">Template FitsProfitLossContent not found. Please check the console for more information.</div>');
                        return;
                    }

                    var rendered = QWeb.render('FitsProfitLossContent', formattedData);
                    self.$('.fits-data-container-orig').html(rendered);
                } catch (error) {
                    console.error("Error rendering template:", error);
                    // Fallback to simple message if template not found
                    self.$('.fits-data-container-orig').html('<div class="alert alert-danger">Error loading report template. Please refresh the page or contact your administrator.</div>');
                }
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

    // Register the client action
    console.log("Registering client action: fits.profit.loss");
    core.action_registry.add('fits.profit.loss', DynamicPnlMain);

    // Debug information
    console.log("Registering template: FitsProfitLossMain");

    // Log available templates
    var availableTemplates = [];
    for (var key in QWeb.templates) {
        if (QWeb.templates.hasOwnProperty(key)) {
            availableTemplates.push(key);
        }
    }
    console.log("Available QWeb templates:", availableTemplates);

    // Log action registry
    var availableActions = [];
    for (var key in core.action_registry.map) {
        if (core.action_registry.map.hasOwnProperty(key)) {
            availableActions.push(key);
        }
    }
    console.log("Available actions:", availableActions);

    return DynamicPnlMain;
});
