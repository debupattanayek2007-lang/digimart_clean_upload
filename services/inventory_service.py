from database.db import db
from models.inventory import Inventory


class InventoryService:
    @staticmethod
    def has_stock(product_id: int, requested_qty: int) -> bool:
        inv = Inventory.query.filter_by(product_id=product_id).first()
        return bool(inv and inv.stock_quantity >= requested_qty)

    @staticmethod
    def deduct_stock(product_id: int, qty: int) -> bool:
        inv = Inventory.query.filter_by(product_id=product_id).first()
        if not inv or inv.stock_quantity < qty:
            return False
        inv.stock_quantity -= qty
        db.session.flush()
        return True

    @staticmethod
    def restore_stock(product_id: int, qty: int) -> None:
        inv = Inventory.query.filter_by(product_id=product_id).first()
        if inv:
            inv.stock_quantity += qty
            db.session.flush()

    @staticmethod
    def update_stock(product_id: int, new_qty: int) -> tuple[bool, str]:
        inv = Inventory.query.filter_by(product_id=product_id).first()
        if not inv:
            return False, "Inventory record not found."
        inv.stock_quantity = max(0, int(new_qty))
        db.session.commit()
        return True, "Stock updated."
