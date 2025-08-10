# -*- coding: utf-8 -*-

from odoo import models, fields, api


class InventoryItem(models.Model):
    _name = "inventory.item"
    _description = "Item"
    _inherit = ['mail.thread']

    activity_ids = fields.One2many('mail.activity', 'res_id', string='Activities', domain=[('res_model', '=', 'inventory.item')])
    name = fields.Char(required=True)
    serial_number = fields.Char(required = True, copy=False, readonly=True, index=True, default='New')
    global_serial_number = fields.Char(compute="_compute_global_serial_number", store=True, readonly=True)
    brand = fields.Char(track_visibility=True)
    item_subtype_id = fields.Many2one('item.subtype', required=True)
    item_type_id = fields.Many2one(related="item_subtype_id.type_id", store=True)
    product_number = fields.Char(track_visibility=True)
    production_date = fields.Date()
    expiration_date = fields.Date()
    color = fields.Char()
    usable = fields.Boolean()
    was_sent_to_maintenance = fields.Boolean()
    maintenance_date = fields.Date()
    terminated = fields.Boolean()
    termination_date = fields.Date()
    barcode_preview = fields.Html(compute="_compute_barcode_preview")

    def _compute_barcode_preview(self):
        for rec in self:
            data = rec.global_serial_number or ''
            base_url = '/report/barcode'
            qr_url = f"{base_url}/QR/{data}?width=400&height=400&dpi=300"
            barcode_url = f"{base_url}/Code128/{data}?width=600&height=150&dpi=300"

            rec.barcode_preview = f"""
                <div style="display: flex; flex-direction: row; gap: 40px; align-items: center; justify-content: center; padding: 20px;">
                    <div style="text-align: center;">
                        <div style="font-weight: bold; margin-bottom: 8px;">QR Code</div>
                        <img src="{qr_url}" width="150" height="150" style="border: 1px solid #ccc; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1);" />
                    </div>
                    <div style="text-align: center;">
                        <div style="font-weight: bold; margin-bottom: 8px;">Barcode</div>
                        <img src="{barcode_url}" width="300" height="100" style="border: 1px solid #ccc; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1);" />
                    </div>
                </div>
            """


    @api.depends('serial_number', 'item_subtype_id.global_serial_number')
    def _compute_global_serial_number(self):
        for rec in self:
            rec.global_serial_number = f"{rec.item_subtype_id.global_serial_number}-{rec.serial_number}"

    @api.model
    def create(self, values):
        values['serial_number'] = self.env['ir.sequence'].next_by_code('inventory.item.code')
        res = super(InventoryItem, self).create(values)
        return res

class ItemSubType(models.Model):
    _name = "item.subtype"
    _description = "Subtype"

    name = fields.Char(required=True)
    serial_number = fields.Char(required = True, copy=False, readonly=True, index=True, default='New')
    global_serial_number = fields.Char(compute="_compute_global_serial_number", store=True, readonly=True)
    type_id = fields.Many2one('item.type', required=True)


    
    @api.depends('serial_number', 'type_id.code')
    def _compute_global_serial_number(self):
        for rec in self:
            rec.global_serial_number = f"{rec.type_id.code}-{rec.serial_number}"

    @api.model
    def create(self, values):
        values['serial_number'] = self.env['ir.sequence'].next_by_code('item.subtype.code')
        res = super(ItemSubType, self).create(values)
        return res


class ItemType(models.Model):
    _name = "item.type"
    _description = "Type"

    name = fields.Char(required=True)
    code = fields.Char(required=True)
