from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    vente_cash = fields.Boolean(string="Vente Cash")

    def action_confirm(self):
        res = super(SaleOrder, self).action_confirm()
        for order in self:
            if order.vente_cash:
                invoice = order._create_invoices()
                invoice.action_post()
                journal = self.env['account.journal'].search([('type', '=', 'cash')], limit=1)
                if journal:
                    payment_vals = {
                        'payment_type': 'inbound',
                        'partner_type': 'customer',
                        'partner_id': order.partner_id.id,
                        'amount': invoice.amount_total,
                        'journal_id': journal.id,
                        'payment_method_id': self.env.ref('account.account_payment_method_manual_in').id,
                        'ref': f'Paiement Cash {order.name}',
                        'date': fields.Date.context_today(self),
                    }
                    payment = self.env['account.payment'].create(payment_vals)
                    payment.action_post()
                    payment.move_id.line_ids.filtered(lambda l: l.account_internal_type == 'receivable').reconcile()
        return res
