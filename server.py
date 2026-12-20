#!/usr/bin/env python3
import http.server
import json
import os
import re
import sqlite3
import urllib.parse
import datetime
import random
from http import HTTPStatus

BASE_DIR = "/root/projects/quick_commerce"
DB_PATH = os.path.join(BASE_DIR, "quick_commerce.db")
PORT = 8093

RIDERS = [
    {"name": "Ramesh Sharma", "phone": "+91 98124 51203", "vehicle": "Hero Electric (HR-12-AE-3942)"},
    {"name": "Vikas Saini", "phone": "+91 94672 81920", "vehicle": "Bajaj Chetak EV (HR-12-BG-1088)"},
    {"name": "Deepak Malik", "phone": "+91 99911 40592", "vehicle": "TVS iQube (HR-12-CC-8291)"}
]

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn

def validate_indian_mobile(mobile_str):
    if not mobile_str:
        return False, "Mobile number cannot be empty."
    cleaned = re.sub(r'[\s\-\+]', '', str(mobile_str))
    if cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    if len(cleaned) != 10 or not cleaned.isdigit():
        return False, "Mobile number must be exactly 10 digits."
    if cleaned[0] not in ['6', '7', '8', '9']:
        return False, "Mobile number must start with 6, 7, 8, or 9 per DoT allocation."
    return True, cleaned

class QuickCommerceHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            index_file = os.path.join(BASE_DIR, "index.html")
            if os.path.exists(index_file):
                with open(index_file, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        if path == "/health":
            self._send_json({
                "status": "healthy",
                "service": "sadahaq-quick-commerce",
                "port": PORT,
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
            })
            return

        if path == "/api/v1/master-catalog/stats":
            conn = get_db()
            cur = conn.cursor()
            total_skus = cur.execute("SELECT COUNT(*) FROM master_products").fetchone()[0]
            total_brands = cur.execute("SELECT COUNT(DISTINCT brand) FROM master_products").fetchone()[0]
            avg_savings = round(cur.execute("SELECT AVG(max_savings) FROM master_products").fetchone()[0] or 0.0, 2)
            platform_dist = dict(cur.execute("SELECT best_platform, COUNT(*) FROM master_products GROUP BY best_platform").fetchall())
            conn.close()
            self._send_json({
                "status": "success",
                "stats": {
                    "total_skus": total_skus,
                    "total_brands": total_brands,
                    "avg_savings_inr": avg_savings,
                    "best_platform_distribution": platform_dist
                }
            })
            return

        if path == "/api/v1/master-catalog":
            cat_filter = query.get("category", [None])[0]
            brand_filter = query.get("brand", [None])[0]
            platform_filter = query.get("platform", [None])[0]
            search_query = query.get("search", [None])[0]
            sort_by = query.get("sort", ["savings_desc"])[0]

            conn = get_db()
            cur = conn.cursor()
            sql = "SELECT * FROM master_products WHERE 1=1"
            params = []

            if cat_filter:
                sql += " AND category_id = ?"
                params.append(cat_filter)
            if brand_filter:
                sql += " AND brand = ?"
                params.append(brand_filter)
            if platform_filter:
                sql += " AND best_platform = ?"
                params.append(platform_filter)
            if search_query:
                sql += " AND (title_en LIKE ? OR title_hi LIKE ? OR brand LIKE ? OR ean LIKE ? OR subcategory LIKE ?)"
                like_p = f"%{search_query}%"
                params.extend([like_p, like_p, like_p, like_p, like_p])

            if sort_by == "price_asc":
                sql += " ORDER BY best_price ASC"
            elif sort_by == "price_desc":
                sql += " ORDER BY best_price DESC"
            elif sort_by == "mrp_desc":
                sql += " ORDER BY mrp DESC"
            else:
                sql += " ORDER BY max_savings DESC"

            rows = cur.execute(sql, params).fetchall()
            products = [dict(row) for row in rows]
            brands = [r[0] for r in cur.execute("SELECT DISTINCT brand FROM master_products ORDER BY brand ASC").fetchall()]
            conn.close()
            self._send_json({
                "status": "success",
                "total": len(products),
                "brands": brands,
                "products": products
            })
            return

        if path.startswith("/api/v1/master-catalog/"):
            sku_id = path.replace("/api/v1/master-catalog/", "").strip()
            conn = get_db()
            cur = conn.cursor()
            row = cur.execute("SELECT * FROM master_products WHERE sku = ? OR ean = ?", (sku_id, sku_id)).fetchone()
            conn.close()
            if row:
                self._send_json({"status": "success", "product": dict(row)})
            else:
                self._send_json({"status": "error", "message": "Master SKU not found"}, 404)
            return

        if path == "/api/v1/categories":
            conn = get_db()
            cur = conn.cursor()
            rows = cur.execute("SELECT * FROM categories ORDER BY sort_order ASC").fetchall()
            categories = [dict(row) for row in rows]
            conn.close()
            self._send_json({"status": "success", "categories": categories})
            return

        if path == "/api/v1/products":
            cat_filter = query.get("category", [None])[0]
            search_query = query.get("search", [None])[0]

            conn = get_db()
            cur = conn.cursor()
            sql = "SELECT * FROM products WHERE 1=1"
            params = []

            if cat_filter:
                sql += " AND category_id = ?"
                params.append(cat_filter)

            if search_query:
                sql += " AND (title_en LIKE ? OR title_hi LIKE ? OR description_en LIKE ? OR description_hi LIKE ?)"
                like_p = f"%{search_query}%"
                params.extend([like_p, like_p, like_p, like_p])

            sql += " ORDER BY mrp DESC"
            rows = cur.execute(sql, params).fetchall()
            products = [dict(row) for row in rows]
            conn.close()
            self._send_json({"status": "success", "count": len(products), "products": products})
            return

        if path.startswith("/api/v1/products/"):
            product_id = path.replace("/api/v1/products/", "").strip()
            conn = get_db()
            cur = conn.cursor()
            row = cur.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
            conn.close()
            if row:
                self._send_json({"status": "success", "product": dict(row)})
            else:
                self._send_json({"status": "error", "message": "Product not found"}, 404)
            return

        if path.startswith("/api/v1/orders/"):
            order_number = path.replace("/api/v1/orders/", "").strip()
            conn = get_db()
            cur = conn.cursor()
            order_row = cur.execute("SELECT * FROM orders WHERE order_number = ?", (order_number,)).fetchone()
            if not order_row:
                conn.close()
                self._send_json({"status": "error", "message": "Order not found"}, 404)
                return

            order = dict(order_row)
            items_rows = cur.execute("""
                SELECT oi.*, 
                       COALESCE(p.title_en, mp.title_en, oi.product_id) as title_en,
                       COALESCE(p.title_hi, mp.title_hi, oi.product_id) as title_hi,
                       COALESCE(p.image_url, mp.image_url, '') as image_url,
                       COALESCE(p.pack_size, mp.pack_size, '') as pack_size
                FROM order_items oi
                LEFT JOIN products p ON oi.product_id = p.id
                LEFT JOIN master_products mp ON (oi.product_id = mp.id OR oi.product_id = mp.sku)
                WHERE oi.order_number = ?
            """, (order_number,)).fetchall()
            conn.close()

            order["items"] = [dict(r) for r in items_rows]

            # Calculate dynamic progress stage based on elapsed seconds
            created_at_dt = datetime.datetime.fromisoformat(order["created_at"])
            now_dt = datetime.datetime.utcnow()
            elapsed_sec = int((now_dt - created_at_dt).total_seconds())

            total_delivery_window = 600 # 10 minutes in seconds
            remaining_sec = max(0, total_delivery_window - elapsed_sec)

            if elapsed_sec < 45:
                current_stage = "placed"
                stage_title_en = "Order Placed & Confirmed"
                stage_title_hi = "ऑर्डर प्राप्त हुआ और पुष्टि की गई"
                stage_desc_en = "Your order has been assigned to Model Town Dark Store."
                stage_desc_hi = "आपका ऑर्डर मॉडल टाउन डार्क स्टोर को भेज दिया गया है।"
                progress_pct = 20
            elif elapsed_sec < 180:
                current_stage = "packing"
                stage_title_en = "Packing in Progress"
                stage_title_hi = "पैकिंग प्रगति पर है"
                stage_desc_en = "Store picker is packing your fresh grocery items."
                stage_desc_hi = "स्टोर कर्मचारी आपके ताज़ा सामान की पैकिंग कर रहे हैं।"
                progress_pct = 40
            elif elapsed_sec < 300:
                current_stage = "rider_assigned"
                stage_title_en = "Delivery Partner Assigned"
                stage_title_hi = "डिलीवरी पार्टनर नियुक्त"
                stage_desc_en = f"{order.get('rider_name', 'Rider')} has picked up your bag."
                stage_desc_hi = f"{order.get('rider_name', 'डिलीवरी पार्टनर')} ने आपका बैग पिक कर लिया है।"
                progress_pct = 65
            elif elapsed_sec < 600:
                current_stage = "out_for_delivery"
                stage_title_en = "Out for Delivery"
                stage_title_hi = "डिलीवरी के लिए रवाना"
                stage_desc_en = f"Rider is on the way ({order.get('rider_vehicle', '')}). Arriving soon!"
                stage_desc_hi = "डिलीवरी पार्टनर आपके पते की ओर बढ़ रहा है। जल्द पहुँच रहा है!"
                progress_pct = 85
            else:
                current_stage = "delivered"
                stage_title_en = "Delivered Successfully"
                stage_title_hi = "सफलतापूर्वक डिलीवर हुआ"
                stage_desc_en = "Your order was delivered in under 10 minutes. Enjoy your groceries!"
                stage_desc_hi = "आपका ऑर्डर 10 मिनट के भीतर डिलीवर कर दिया गया। धन्यवाद!"
                progress_pct = 100

            order["live_tracking"] = {
                "elapsed_seconds": elapsed_sec,
                "remaining_seconds": remaining_sec,
                "remaining_minutes": remaining_sec // 60,
                "current_stage": current_stage,
                "stage_title_en": stage_title_en,
                "stage_title_hi": stage_title_hi,
                "stage_desc_en": stage_desc_en,
                "stage_desc_hi": stage_desc_hi,
                "progress_percentage": progress_pct
            }

            self._send_json({"status": "success", "order": order})
            return

        # Fallback to static file serving
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        body_bytes = self.rfile.read(content_length)
        try:
            payload = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
        except Exception:
            self._send_json({"status": "error", "message": "Invalid JSON body"}, 400)
            return

        if path == "/api/v1/validate-mobile":
            mobile = payload.get("mobile") or payload.get("phone") or ""
            is_valid, res = validate_indian_mobile(mobile)
            if is_valid:
                self._send_json({
                    "status": "success",
                    "valid": True,
                    "mobile": res,
                    "prefix": res[0],
                    "message": "Valid 10-digit Indian mobile number (DoT approved series)."
                })
            else:
                self._send_json({
                    "status": "error",
                    "valid": False,
                    "mobile": mobile,
                    "message": res
                }, 400)
            return

        if path == "/api/v1/cart/calculate":
            items = payload.get("items", [])
            promo_code = (payload.get("promo_code") or "").strip().upper()

            if not items:
                self._send_json({
                    "status": "success",
                    "item_count": 0,
                    "item_total": 0.0,
                    "delivery_fee": 0.0,
                    "handling_fee": 0.0,
                    "discount": 0.0,
                    "grand_total": 0.0,
                    "savings": 0.0,
                    "promo_applied": None
                })
                return

            conn = get_db()
            cur = conn.cursor()

            item_total = 0.0
            total_mrp = 0.0
            calculated_items = []

            for it in items:
                p_id = it.get("product_id")
                qty = int(it.get("quantity", 1))
                if qty <= 0:
                    continue
                row = cur.execute("SELECT * FROM products WHERE id = ?", (p_id,)).fetchone()
                if not row:
                    row = cur.execute("""
                        SELECT id, sku, title_en, title_hi, pack_size, best_price as price, mrp, image_url 
                        FROM master_products WHERE id = ? OR sku = ?
                    """, (p_id, p_id)).fetchone()
                if row:
                    p = dict(row)
                    line_price = round(p["price"] * qty, 2)
                    line_mrp = round(p["mrp"] * qty, 2)
                    item_total += line_price
                    total_mrp += line_mrp
                    calculated_items.append({
                        "product_id": p["id"],
                        "title_en": p["title_en"],
                        "title_hi": p["title_hi"],
                        "pack_size": p["pack_size"],
                        "unit_price": p["price"],
                        "quantity": qty,
                        "line_total": line_price,
                        "image_url": p["image_url"]
                    })
            conn.close()

            item_total = round(item_total, 2)
            total_mrp = round(total_mrp, 2)

            # Blinkit style delivery fee rules: Free above ₹199, else ₹25
            delivery_fee = 0.0 if item_total >= 199.0 or item_total == 0 else 25.0
            handling_fee = 5.0 if item_total > 0 else 0.0

            discount = 0.0
            promo_applied = None

            if promo_code == "QUICK10" and item_total >= 149.0:
                discount = min(100.0, round(item_total * 0.15, 2))
                promo_applied = {"code": "QUICK10", "description": "Flat ₹100 Off (15% Max)", "amount": discount}
            elif promo_code == "SADAHAQ" and item_total >= 99.0:
                discount = 50.0
                promo_applied = {"code": "SADAHAQ", "description": "SadaHaq Special ₹50 Off", "amount": discount}
            elif promo_code == "FREEDEL" and delivery_fee > 0:
                discount = delivery_fee
                promo_applied = {"code": "FREEDEL", "description": "Free Delivery Applied", "amount": discount}

            grand_total = max(0.0, round(item_total + delivery_fee + handling_fee - discount, 2))
            savings = round((total_mrp - item_total) + discount, 2)

            self._send_json({
                "status": "success",
                "item_count": sum(it["quantity"] for it in calculated_items),
                "item_total": item_total,
                "total_mrp": total_mrp,
                "delivery_fee": delivery_fee,
                "handling_fee": handling_fee,
                "discount": discount,
                "grand_total": grand_total,
                "savings": savings,
                "promo_applied": promo_applied,
                "items": calculated_items
            })
            return

        if path == "/api/v1/orders":
            customer_name = (payload.get("customer_name") or "").strip()
            mobile_number = (payload.get("mobile_number") or "").strip()
            address = (payload.get("address") or "").strip()
            pincode = (payload.get("pincode") or "").strip()
            payment_method = (payload.get("payment_method") or "UPI").strip()
            items = payload.get("items", [])
            promo_code = (payload.get("promo_code") or "").strip().upper()

            if not customer_name:
                self._send_json({"status": "error", "message": "Customer name is required."}, 400)
                return

            valid_mob, mob_clean = validate_indian_mobile(mobile_number)
            if not valid_mob:
                self._send_json({"status": "error", "message": mob_clean}, 400)
                return

            if not address or len(address) < 5:
                self._send_json({"status": "error", "message": "Complete delivery address is required."}, 400)
                return

            if not items:
                self._send_json({"status": "error", "message": "Cart is empty."}, 400)
                return

            conn = get_db()
            cur = conn.cursor()

            item_total = 0.0
            order_items_to_insert = []

            for it in items:
                p_id = it.get("product_id")
                qty = int(it.get("quantity", 1))
                if qty <= 0:
                    continue
                row = cur.execute("SELECT * FROM products WHERE id = ?", (p_id,)).fetchone()
                if not row:
                    row = cur.execute("""
                        SELECT id, sku, title_en, title_hi, pack_size, best_price as price, mrp, image_url 
                        FROM master_products WHERE id = ? OR sku = ?
                    """, (p_id, p_id)).fetchone()
                if not row:
                    continue
                p = dict(row)
                line_price = round(p["price"] * qty, 2)
                item_total += line_price
                order_items_to_insert.append((p["id"], qty, p["price"], line_price))

            if not order_items_to_insert:
                conn.close()
                self._send_json({"status": "error", "message": "No valid products in cart."}, 400)
                return

            item_total = round(item_total, 2)
            delivery_fee = 0.0 if item_total >= 199.0 else 25.0
            handling_fee = 5.0
            discount = 0.0

            if promo_code == "QUICK10" and item_total >= 149.0:
                discount = min(100.0, round(item_total * 0.15, 2))
            elif promo_code == "SADAHAQ" and item_total >= 99.0:
                discount = 50.0
            elif promo_code == "FREEDEL" and delivery_fee > 0:
                discount = delivery_fee

            grand_total = max(0.0, round(item_total + delivery_fee + handling_fee - discount, 2))

            order_num = f"SHQ-{random.randint(10000, 99999)}"
            created_at = datetime.datetime.utcnow().isoformat()
            rider = random.choice(RIDERS)

            cur.execute("""
            INSERT INTO orders (
                order_number, customer_name, mobile_number, address, pincode,
                payment_method, item_total, delivery_fee, handling_fee, discount,
                grand_total, promo_code, status, rider_name, rider_phone, rider_vehicle,
                created_at, delivery_eta_minutes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order_num, customer_name, mob_clean, address, pincode or "124001",
                payment_method, item_total, delivery_fee, handling_fee, discount,
                grand_total, promo_code or None, "placed", rider["name"], rider["phone"], rider["vehicle"],
                created_at, 10
            ))

            for oi in order_items_to_insert:
                cur.execute("""
                INSERT INTO order_items (order_number, product_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
                """, (order_num, oi[0], oi[1], oi[2], oi[3]))

            conn.commit()
            conn.close()

            self._send_json({
                "status": "success",
                "message": "Order placed successfully! Delivery within 10 minutes.",
                "order_number": order_num,
                "grand_total": grand_total,
                "payment_method": payment_method,
                "rider": rider,
                "created_at": created_at
            })
            return

        self._send_json({"status": "error", "message": f"Endpoint {path} not found"}, 404)

def run_server():
    server_address = ("0.0.0.0", PORT)
    httpd = http.server.ThreadingHTTPServer(server_address, QuickCommerceHandler)
    print(f"[+] SadaHaq Quick Commerce running on http://0.0.0.0:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("[-] Stopping server.")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
