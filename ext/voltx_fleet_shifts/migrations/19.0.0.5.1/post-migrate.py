from html import escape

from odoo import SUPERUSER_ID, api
from odoo.tools import html2plaintext


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    drafts = env['fleet.weekly.liquidation'].search([
        ('invoice_id.state', '=', 'draft'),
        ('invoice_id.move_type', '=', 'out_invoice'),
    ])
    for liquidation in drafts:
        invoice = liquidation.invoice_id
        for line in invoice.invoice_line_ids:
            label = line.name or ''
            if (line.product_id and ' - Alquiler/Leasing Vehículo' in label
                    and label.startswith(('Liquidación Semanal ', 'Servicio — Liquidación Semanal '))):
                line.name = line.product_id.name
        if not html2plaintext(invoice.narration or '').strip():
            note = liquidation._invoice_vehicle_note()
            if note:
                invoice.narration = escape(note)
