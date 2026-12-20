from __future__ import annotations

import sqlite3
from typing import Any

from database.connection import get_connection


class ProductModel:
    """Database operations for products."""

    @staticmethod
    def get_categories() -> list[sqlite3.Row]:
        with get_connection() as connection:
            return connection.execute(
                "SELECT category_id, category_name FROM categories ORDER BY category_name"
            ).fetchall()

    @staticmethod
    def get_product(product_id: int) -> sqlite3.Row | None:
        with get_connection() as connection:
            return connection.execute(
                """SELECT p.*, c.category_name
                   FROM products AS p
                   JOIN categories AS c ON c.category_id = p.category_id
                   WHERE p.product_id = ? AND p.is_active = 1""",
                (product_id,),
            ).fetchone()

    @staticmethod
    def get_products(search_text: str = "") -> list[sqlite3.Row]:
        query = """
            SELECT p.product_id, p.product_name, p.barcode, p.barcode_type,
                   p.unit, p.purchase_price, p.selling_price,
                   p.current_quantity, p.min_quantity, p.description,
                   p.category_id, c.category_name
            FROM products AS p
            JOIN categories AS c ON c.category_id = p.category_id
            WHERE p.is_active = 1
        """
        parameters: tuple[Any, ...] = ()
        if search_text.strip():
            term = f"%{search_text.strip()}%"
            query += " AND (p.product_name LIKE ? OR p.barcode LIKE ?)"
            parameters = (term, term)
        query += " ORDER BY p.product_id DESC"
        with get_connection() as connection:
            return connection.execute(query, parameters).fetchall()

    @staticmethod
    def add_product(data: dict[str, Any]) -> int:
        """Add a product and create an initial stock movement when needed."""
        with get_connection() as connection:
            cursor = connection.execute(
                """INSERT INTO products
                   (product_name, category_id, barcode, barcode_type, unit,
                    purchase_price, selling_price, current_quantity, min_quantity, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    data["product_name"], data["category_id"], data.get("barcode") or None,
                    data.get("barcode_type", "INTERNAL"), data["unit"],
                    data["purchase_price"], data["selling_price"],
                    data["current_quantity"], data["min_quantity"], data.get("description", ""),
                ),
            )
            product_id = int(cursor.lastrowid)
            if not data.get("barcode"):
                internal_barcode = f"PAR{product_id:09d}"
                connection.execute(
                    "UPDATE products SET barcode = ?, barcode_type = 'INTERNAL' WHERE product_id = ?",
                    (internal_barcode, product_id),
                )
            if data["current_quantity"] > 0:
                connection.execute(
                    """INSERT INTO stock_movements
                       (product_id, movement_type, quantity_in, notes)
                       VALUES (?, 'INITIAL', ?, 'الرصيد الافتتاحي عند إضافة المنتج')""",
                    (product_id, data["current_quantity"]),
                )
            return product_id

    @staticmethod
    def update_product(product_id: int, data: dict[str, Any]) -> None:
        with get_connection() as connection:
            current = connection.execute(
                "SELECT current_quantity FROM products WHERE product_id = ? AND is_active = 1",
                (product_id,),
            ).fetchone()
            if current is None:
                raise ValueError("المنتج غير موجود أو تم تعطيله.")

            barcode = data.get("barcode") or f"PAR{product_id:09d}"
            barcode_type = data.get("barcode_type", "INTERNAL") if data.get("barcode") else "INTERNAL"
            old_quantity = float(current["current_quantity"])
            new_quantity = float(data["current_quantity"])

            connection.execute(
                """UPDATE products
                   SET product_name = ?, category_id = ?, barcode = ?, barcode_type = ?,
                       unit = ?, purchase_price = ?, selling_price = ?,
                       current_quantity = ?, min_quantity = ?, description = ?,
                       updated_at = CURRENT_TIMESTAMP
                   WHERE product_id = ?""",
                (
                    data["product_name"], data["category_id"], barcode,
                    barcode_type, data["unit"], data["purchase_price"],
                    data["selling_price"], new_quantity,
                    data["min_quantity"], data.get("description", ""), product_id,
                ),
            )

            difference = new_quantity - old_quantity
            if difference > 0:
                connection.execute(
                    """INSERT INTO stock_movements
                       (product_id, movement_type, quantity_in, notes)
                       VALUES (?, 'ADJUSTMENT', ?, 'زيادة يدوية عند تعديل بيانات المنتج')""",
                    (product_id, difference),
                )
            elif difference < 0:
                connection.execute(
                    """INSERT INTO stock_movements
                       (product_id, movement_type, quantity_out, notes)
                       VALUES (?, 'ADJUSTMENT', ?, 'تخفيض يدوي عند تعديل بيانات المنتج')""",
                    (product_id, abs(difference)),
                )

    @staticmethod
    def deactivate_product(product_id: int) -> None:
        """Soft-delete a product to preserve historical sale/purchase records."""
        with get_connection() as connection:
            connection.execute(
                "UPDATE products SET is_active = 0, updated_at = CURRENT_TIMESTAMP WHERE product_id = ?",
                (product_id,),
            )

    @staticmethod
    def get_dashboard_stats() -> dict[str, int | float]:
        with get_connection() as connection:
            product_count = connection.execute(
                "SELECT COUNT(*) FROM products WHERE is_active = 1"
            ).fetchone()[0]
            total_quantity = connection.execute(
                "SELECT COALESCE(SUM(current_quantity), 0) FROM products WHERE is_active = 1"
            ).fetchone()[0]
            low_stock_count = connection.execute(
                """SELECT COUNT(*) FROM products
                   WHERE is_active = 1 AND current_quantity <= min_quantity"""
            ).fetchone()[0]
            return {
                "product_count": product_count,
                "total_quantity": total_quantity,
                "low_stock_count": low_stock_count,
            }
