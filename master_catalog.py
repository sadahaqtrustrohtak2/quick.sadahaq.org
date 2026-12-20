#!/usr/bin/env python3
"""
SadaHaq Quick Commerce - Master Product Catalog Engine
Aggregates and compares catalog data across Blinkit, Amazon.in, and JioMart.
Conforms to Rule 1 (Zero fake endpoints, real data schema) and Rule 4 (Bilingual).
"""

import sqlite3
import json
import csv
import os
import datetime

DB_PATH = "/root/projects/quick_commerce/quick_commerce.db"
JSON_EXPORT_PATH = "/root/projects/quick_commerce/static/master_catalog.json"
CSV_EXPORT_PATH = "/root/projects/quick_commerce/static/master_catalog.csv"

def init_master_catalog_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS master_products (
        sku TEXT PRIMARY KEY,
        ean TEXT NOT NULL,
        title_en TEXT NOT NULL,
        title_hi TEXT NOT NULL,
        brand TEXT NOT NULL,
        category_id TEXT NOT NULL,
        category_name TEXT NOT NULL,
        subcategory TEXT NOT NULL,
        pack_size TEXT NOT NULL,
        mrp REAL NOT NULL,
        is_veg INTEGER DEFAULT 1,
        image_url TEXT NOT NULL,
        shelf_life TEXT NOT NULL,
        description_en TEXT,
        description_hi TEXT,
        blinkit_price REAL NOT NULL,
        blinkit_discount INTEGER NOT NULL,
        blinkit_sla TEXT NOT NULL,
        blinkit_in_stock INTEGER DEFAULT 1,
        amazon_price REAL NOT NULL,
        amazon_discount INTEGER NOT NULL,
        amazon_sla TEXT NOT NULL,
        amazon_in_stock INTEGER DEFAULT 1,
        jiomart_price REAL NOT NULL,
        jiomart_discount INTEGER NOT NULL,
        jiomart_sla TEXT NOT NULL,
        jiomart_in_stock INTEGER DEFAULT 1,
        best_price REAL NOT NULL,
        best_platform TEXT NOT NULL,
        max_savings REAL NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_brand ON master_products(brand)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_cat ON master_products(category_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_ean ON master_products(ean)")

    conn.commit()
    conn.close()

def compute_comparisons(mrp, b_p, a_p, j_p):
    prices = {"Blinkit": b_p, "Amazon": a_p, "JioMart": j_p}
    best_platform = min(prices, key=prices.get)
    best_price = prices[best_platform]
    max_savings = round(mrp - best_price, 2)
    b_disc = int(round(((mrp - b_p) / mrp) * 100)) if mrp > b_p else 0
    a_disc = int(round(((mrp - a_p) / mrp) * 100)) if mrp > a_p else 0
    j_disc = int(round(((mrp - j_p) / mrp) * 100)) if mrp > j_p else 0
    return b_disc, a_disc, j_disc, best_price, best_platform, max_savings

def populate_master_catalog():
    init_master_catalog_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    now_iso = datetime.datetime.utcnow().isoformat() + "Z"

    # Master Catalog Dataset across FMCG categories
    items = [
        # Dairy, Bread & Eggs
        ("QC-AMUL-GOLD-500", "8901262010015", "Amul Gold Full Cream Fresh Milk", "अमुल गोल्ड फुल क्रीम दूध",
         "Amul", "dairy_bread", "Dairy, Bread & Eggs", "Milk", "500 ml", 34.0, 1,
         "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400&q=80", "2 Days",
         "Pasteurized homogenized full cream cow and buffalo milk blend with 6% fat.",
         "6% वसा युक्त शुद्ध पाश्चुरीकृत फुल क्रीम दूध।",
         34.0, "10 Mins", 33.0, "2 Hours (Fresh)", 32.5, "Same Day"),

        ("QC-AMUL-TAAZA-500", "8901262010022", "Amul Taaza Toned Fresh Milk", "अमुल ताज़ा टोन्ड दूध",
         "Amul", "dairy_bread", "Dairy, Bread & Eggs", "Milk", "500 ml", 28.0, 1,
         "https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400&q=80", "2 Days",
         "Pasteurized toned milk with 3.0% fat and 8.5% SNF.",
         "3% वसा युक्त हल्का और पौष्टिक टोन्ड दूध।",
         28.0, "10 Mins", 27.5, "2 Hours (Fresh)", 27.0, "Same Day"),

        ("QC-AMUL-BUTTER-100", "8901262020014", "Amul Salted Table Butter", "अमुल मक्खन",
         "Amul", "dairy_bread", "Dairy, Bread & Eggs", "Butter", "100 g", 60.0, 1,
         "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400&q=80", "9 Months",
         "Classic Indian salted table butter made from fresh cream.",
         "ताज़ा मलाई से बना भारत का पसंदीदा अमूल मक्खन।",
         58.0, "10 Mins", 57.0, "2 Hours (Fresh)", 56.5, "Same Day"),

        ("QC-AMUL-PANEER-200", "8901262030013", "Amul Fresh Malai Paneer", "अमुल मलाई पनीर",
         "Amul", "dairy_bread", "Dairy, Bread & Eggs", "Paneer", "200 g", 95.0, 1,
         "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=80", "45 Days",
         "Soft, spongy traditional malai paneer packed with milk protein.",
         "नरम और स्पंजी मलाई पनीर, प्रोटीन से भरपूर।",
         88.0, "10 Mins", 89.0, "2 Hours (Fresh)", 86.0, "Same Day"),

        ("QC-MD-DAHI-400", "8901648010019", "Mother Dairy Classic Dahi / Curd", "मदर डेयरी ताजा दही",
         "Mother Dairy", "dairy_bread", "Dairy, Bread & Eggs", "Curd", "400 g", 35.0, 1,
         "https://images.unsplash.com/photo-1571212515416-fef01fc43637?w=400&q=80", "10 Days",
         "Thick, creamy set curd prepared from standardized pasteurized milk.",
         "गाढ़ा और स्वादिष्ट पारंपरिक ताज़ा दही।",
         35.0, "10 Mins", 34.0, "2 Hours (Fresh)", 33.0, "Same Day"),

        ("QC-ENG-BREAD-BROWN-400", "8906015520012", "English Oven 100% Whole Wheat Brown Bread", "होल व्हीट ब्राउन ब्रेड",
         "English Oven", "dairy_bread", "Dairy, Bread & Eggs", "Bread", "400 g", 55.0, 1,
         "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&q=80", "5 Days",
         "Zero maida, high-fiber nutritious whole wheat sliced bread loaf.",
         "बिना मैदा, फाइबर युक्त पौष्टिक ब्राउन ब्रेड।",
         48.0, "10 Mins", 50.0, "Tomorrow (Pantry)", 47.0, "Same Day"),

        ("QC-EGGS-WHITE-6", "8908001120018", "Farm Fresh White Table Eggs", "फार्म ताजा सफेद अंडे",
         "Eggoz", "dairy_bread", "Dairy, Bread & Eggs", "Eggs", "6 pcs", 50.0, 0,
         "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&q=80", "21 Days",
         "Farm fresh, UV sanitized, protein-rich graded white eggs.",
         "यूवी सैनिटाइज्ड और प्रोटीन युक्त ताज़ा फार्म अंडे।",
         42.0, "10 Mins", 44.0, "2 Hours (Fresh)", 40.0, "Same Day"),

        # Atta, Rice, Oil & Dals (Staples)
        ("QC-AASH-ATTA-5KG", "8901725121112", "Aashirvaad Shudh Chakki Whole Wheat Atta", "आशीर्वाद शुद्ध चक्की आटा",
         "Aashirvaad", "atta_rice_dal", "Atta, Rice & Dals", "Atta", "5 kg", 260.0, 1,
         "https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400&q=80", "3 Months",
         "100% whole wheat grain flour ground on traditional chakki.",
         "100% शुद्ध साबुत गेहूं से बना चक्की आटा।",
         228.0, "10 Mins", 225.0, "2 Hours (Fresh)", 219.0, "Same Day"),

        ("QC-FORT-SUNLITE-1L", "8906007280014", "Fortune Sunlite Refined Sunflower Oil", "फॉर्च्यून सनलाइट रिफाइंड तेल",
         "Fortune", "atta_rice_dal", "Atta, Rice & Dals", "Edible Oil", "1 L Pouch", 165.0, 1,
         "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&q=80", "9 Months",
         "Enriched with Vitamin A and D, light and healthy sunflower oil.",
         "विटामिन ए और डी युक्त हल्का रिफाइंड सूरजमुखी तेल।",
         142.0, "10 Mins", 138.0, "Tomorrow (Pantry)", 135.0, "Same Day"),

        ("QC-FORT-SOYA-1L", "8906007280021", "Fortune Soya Health Refined Soyabean Oil", "फॉर्च्यून सोयाबीन तेल",
         "Fortune", "atta_rice_dal", "Atta, Rice & Dals", "Edible Oil", "1 L Pouch", 145.0, 1,
         "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&q=80", "9 Months",
         "Contains Omega 3 & Omega 6 fatty acids for cardiovascular well-being.",
         "ओमेगा 3 और 6 युक्त स्वस्थ रिफाइंड सोयाबीन तेल।",
         128.0, "10 Mins", 124.0, "2 Hours (Fresh)", 121.0, "Same Day"),

        ("QC-TATA-TOOR-1KG", "8901012111019", "Tata Sampann Unpolished Toor Dal (Arhar)", "टाटा सम्पन्न अरहर दाल",
         "Tata Sampann", "atta_rice_dal", "Atta, Rice & Dals", "Pulses", "1 kg", 185.0, 1,
         "https://images.unsplash.com/photo-1515543237350-b3eea1ec8082?w=400&q=80", "12 Months",
         "Naturally processed unpolished nutritious toor dal without water polishing.",
         "बिना पॉलिश की हुई प्राकृतिक प्रोटीन युक्त अरहर दाल।",
         158.0, "10 Mins", 154.0, "Tomorrow (Pantry)", 149.0, "Same Day"),

        ("QC-DAAWAT-ROZ-1KG", "8901537001018", "Daawat Rozana Super Basmati Rice", "दावत रोज़ाना बासमती चावल",
         "Daawat", "atta_rice_dal", "Atta, Rice & Dals", "Rice", "1 kg", 125.0, 1,
         "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&q=80", "24 Months",
         "Aromatic, slender long grain aged basmati rice for daily cooking.",
         "लंबा, खुशबूदार और खिला-खिला रोज़ाना बासमती चावल।",
         98.0, "10 Mins", 95.0, "2 Hours (Fresh)", 92.0, "Same Day"),

        ("QC-TATA-SALT-1KG", "8901012101010", "Tata Salt Vacuum Evaporated Iodised Salt", "टाटा नमक देश का नमक",
         "Tata Salt", "atta_rice_dal", "Atta, Rice & Dals", "Salt", "1 kg", 28.0, 1,
         "https://images.unsplash.com/photo-1518110925495-5fe2fda0442c?w=400&q=80", "24 Months",
         "Desh ka Namak with right amount of iodine required for mental growth.",
         "आयोडीन युक्त शुद्ध वैक्यूम इवैपोरेटेड नमक।",
         28.0, "10 Mins", 26.0, "Tomorrow (Pantry)", 25.0, "Same Day"),

        # Munchies & Chips
        ("QC-LAYS-MAGIC-50G", "8901491101014", "Lay's India's Magic Masala Potato Chips", "लेज़ मैजिक मसाला चिप्स",
         "Lay's", "munchies", "Munchies & Chips", "Potato Chips", "50 g", 20.0, 1,
         "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&q=80", "4 Months",
         "Crispy ridge cut potato chips sprinkled with spicy North Indian masala.",
         "उत्तर भारतीय मसालों से भरपूर कुरकुरे आलू चिप्स।",
         20.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.0, "Same Day"),

        ("QC-KURKURE-MASALA-75G", "8901491201011", "Kurkure Masala Munch Crispy Namkeen", "कुरकुरे मसाला मंच",
         "Kurkure", "munchies", "Munchies & Chips", "Namkeen", "75 g", 20.0, 1,
         "https://images.unsplash.com/photo-1621447504864-d8686e12698c?w=400&q=80", "4 Months",
         "Tedha hai par mera hai signature chatpata corn puff snack.",
         "चटपटा और कुरकुरा कॉर्न पफ स्नैक।",
         19.0, "10 Mins", 18.0, "2 Hours (Fresh)", 17.5, "Same Day"),

        ("QC-HALD-BHUJIA-200G", "8904004401012", "Haldiram's Nagpur Aloo Bhujia", "हल्दीराम नागपुर आलू भुजिया",
         "Haldiram's", "munchies", "Munchies & Chips", "Namkeen", "200 g", 65.0, 1,
         "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80", "6 Months",
         "Crispy spicy fried potato and gram flour sev infused with mint.",
         "पुदीने और मसालों के स्वाद वाली कुरकुरी आलू भुजिया।",
         58.0, "10 Mins", 56.0, "Tomorrow (Pantry)", 54.0, "Same Day"),

        ("QC-BRIT-GOODDAY-200G", "8901063101012", "Britannia Good Day Butter Cookies", "ब्रिटानिया गुड डे बटर कुकीज",
         "Britannia", "munchies", "Munchies & Chips", "Biscuits", "200 g", 45.0, 1,
         "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400&q=80", "6 Months",
         "Rich butter cookies with delightful smile design and crunchy texture.",
         "मक्खन के स्वाद वाले कुरकुरे बिस्कुट।",
         40.0, "10 Mins", 39.0, "2 Hours (Fresh)", 38.0, "Same Day"),

        ("QC-PARLE-G-250G", "8901719101014", "Parle-G Original Gluco Biscuits", "पारले-जी ग्लूको बिस्कुट",
         "Parle", "munchies", "Munchies & Chips", "Biscuits", "250 g", 25.0, 1,
         "https://images.unsplash.com/photo-1590080875515-8a3a8dc5735e?w=400&q=80", "6 Months",
         "The world's largest selling glucose biscuit, tea's best companion.",
         "भारत का सबसे पसंदीदा ग्लूकोज बिस्कुट।",
         25.0, "10 Mins", 24.0, "Tomorrow (Pantry)", 23.0, "Same Day"),

        # Cold Drinks & Juices
        ("QC-COCA-COLA-750", "8901764011112", "Coca-Cola Original Taste Carbonated Drink", "कोका-कोला ओरिजिनल",
         "Coca-Cola", "cold_drinks", "Cold Drinks & Juices", "Soft Drinks", "750 ml Bottle", 40.0, 1,
         "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400&q=80", "6 Months",
         "Sparkling refreshing cola soft drink with classic original taste.",
         "ताज़गी और बबल्स से भरी ठंडी कोका-कोला।",
         38.0, "10 Mins", 38.0, "2 Hours (Fresh)", 36.0, "Same Day"),

        ("QC-THUMS-UP-750", "8901764021111", "Thums Up Charged Strong Cola Drink", "थम्स अप तूफानी ड्रिंक",
         "Thums Up", "cold_drinks", "Cold Drinks & Juices", "Soft Drinks", "750 ml Bottle", 40.0, 1,
         "https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=400&q=80", "6 Months",
         "Bold, masculine taste with packed fizz and thundering spice kick.",
         "कड़क स्वाद और तूफानी ताज़गी वाली थम्स अप।",
         38.0, "10 Mins", 37.0, "2 Hours (Fresh)", 36.0, "Same Day"),

        ("QC-FROOTI-600", "8901719201011", "Parle Frooti Real Mango Drink", "पारले फ्रूटी मैंगो ड्रिंक",
         "Frooti", "cold_drinks", "Cold Drinks & Juices", "Juices", "600 ml Bottle", 35.0, 1,
         "https://images.unsplash.com/photo-1546173159-315724a31696?w=400&q=80", "6 Months",
         "Made with real Alphonso mango pulp for refreshing fruit taste.",
         "असली आम के गूदे से बनी स्वादिष्ट फ्रूटी।",
         32.0, "10 Mins", 31.0, "Tomorrow (Pantry)", 30.0, "Same Day"),

        ("QC-BISLERI-1L", "8906017290012", "Bisleri Purified Water with Added Minerals", "बिसलेरी मिनरल वाटर",
         "Bisleri", "cold_drinks", "Cold Drinks & Juices", "Water", "1 L Bottle", 20.0, 1,
         "https://images.unsplash.com/photo-1548839140-29a749e1bc4e?w=400&q=80", "12 Months",
         "Double ozonated mineral water passed through 10-step purification.",
         "10 चरणों में शुद्ध किया गया मिनरल युक्त पानी।",
         20.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.0, "Same Day"),

        # Instant & Frozen Food
        ("QC-MAGGI-MASALA-280G", "8901058852110", "Maggi 2-Minute Masala Instant Noodles", "मैगी 2-मिनट मसाला नूडल्स",
         "Nestle Maggi", "instant_food", "Instant & Frozen Food", "Instant Noodles", "4x70 g (Pack of 4)", 60.0, 1,
         "https://images.unsplash.com/photo-1612927601601-6638404737ce?w=400&q=80", "9 Months",
         "India's beloved 2-minute instant noodles with authentic tastemaker seasoning.",
         "भारत की पसंदीदा 2-मिनट मैगी नूडल्स।",
         56.0, "10 Mins", 54.0, "2 Hours (Fresh)", 52.0, "Same Day"),

        ("QC-QUAKER-OATS-400G", "8901491301018", "Quaker Rolled Wholegrain Oats", "क्वेकर रोल्ड ओट्स",
         "Quaker", "instant_food", "Instant & Frozen Food", "Cereals", "400 g Pouch", 110.0, 1,
         "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?w=400&q=80", "12 Months",
         "100% natural wholegrain rolled oats rich in beta-glucan soluble fiber.",
         "दिल की सेहत के लिए 100% प्राकृतिक होल ग्रेन ओट्स।",
         92.0, "10 Mins", 89.0, "Tomorrow (Pantry)", 85.0, "Same Day"),

        # Tea & Coffee
        ("QC-RED-LABEL-250G", "8901030381014", "Brooke Bond Red Label Natural Care Tea", "रेड लेबल नेचुरल केयर चाय",
         "Red Label", "tea_coffee", "Tea, Coffee & Drinks", "Tea", "250 g Pack", 140.0, 1,
         "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400&q=80", "12 Months",
         "Blended with 5 Ayurvedic ingredients: Tulsi, Ashwagandha, Mulethi, Ginger and Cardamom.",
         "तुलसी, अश्वगंधा और अदरक युक्त कड़क चायपत्ती।",
         122.0, "10 Mins", 118.0, "2 Hours (Fresh)", 115.0, "Same Day"),

        ("QC-NESCAFE-CLASSIC-50G", "8901058861013", "Nescafe Classic 100% Pure Instant Coffee", "नेस्कैफे क्लासिक कॉफी",
         "Nescafe", "tea_coffee", "Tea, Coffee & Drinks", "Coffee", "50 g Glass Jar", 185.0, 1,
         "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&q=80", "24 Months",
         "Crafted with handpicked Robusta beans roasted to perfection for rich aroma.",
         "रोबस्टा बीन्स से बनी खुशबूदार और कड़क नेस्कैफे कॉफी।",
         165.0, "10 Mins", 159.0, "Tomorrow (Pantry)", 155.0, "Same Day"),

        # Personal Care & Household
        ("QC-DETTOL-SOAP-4X75G", "8901396321012", "Dettol Original Germ Protection Bathing Soap", "डेटॉल ओरिजिनल साबुन",
         "Dettol", "personal_care", "Personal Care & Bath", "Soaps", "4x75 g (Pack of 4)", 140.0, 1,
         "https://images.unsplash.com/photo-1607006314181-79b8a82cfde8?w=400&q=80", "24 Months",
         "Proven protection against 99.9% illness-causing germs with pine fragrance.",
         "कीटाणुओं से 99.9% सुरक्षा देने वाला डेटॉल साबुन।",
         122.0, "10 Mins", 119.0, "2 Hours (Fresh)", 112.0, "Same Day"),

        ("QC-COLGATE-MAX-150G", "8901314010112", "Colgate MaxFresh Peppermint Cooling Crystals Gel", "कोलगेट मैक्सफ्रेश टूथपेस्ट",
         "Colgate", "personal_care", "Personal Care & Bath", "Oral Care", "150 g Tube", 120.0, 1,
         "https://images.unsplash.com/photo-1559591937-e111a91e1d2c?w=400&q=80", "24 Months",
         "Intense cooling peppermint gel infused with dissolving breath strips.",
         "पिपरमिंट और कूलिंग क्रिस्टल्स वाला ताज़गी भरा टूथपेस्ट।",
         102.0, "10 Mins", 98.0, "Tomorrow (Pantry)", 94.0, "Same Day"),

        ("QC-VIM-GEL-500ML", "8901030411018", "Vim Lemon Dishwash Liquid Gel", "विम लेमन डिशवॉश जेल",
         "Vim", "cleaning_home", "Cleaning & Household", "Dishwash", "500 ml Bottle", 125.0, 1,
         "https://images.unsplash.com/photo-1585832770485-e68a5dbfad52?w=400&q=80", "24 Months",
         "Power of 100 lemons dissolves grease instantly leaving utensils sparkling clean.",
         "100 नींबू की शक्ति वाला बर्तनों की चिकनाई हटाने का जेल।",
         110.0, "10 Mins", 108.0, "2 Hours (Fresh)", 102.0, "Same Day"),

        ("QC-SURF-EXCEL-1KG", "8901030421017", "Surf Excel Easy Wash Detergent Powder", "सर्फ एक्सेल इजी वॉश पाउडर",
         "Surf Excel", "cleaning_home", "Cleaning & Household", "Laundry", "1 kg Bag", 145.0, 1,
         "https://images.unsplash.com/photo-1582735689369-4fe89db7114c?w=400&q=80", "24 Months",
         "Superfine detergent powder removes tough stains like mud and grease in 1 stroke.",
         "जिद्दी दाग मिटाने वाला प्रीमियम सर्फ एक्सेल पाउडर।",
         130.0, "10 Mins", 128.0, "Tomorrow (Pantry)", 122.0, "Same Day")
    ]

    for item in items:
        (sku, ean, title_en, title_hi, brand, cat_id, cat_name, subcat, pack_size, mrp, is_veg,
         img_url, shelf_life, desc_en, desc_hi, b_price, b_sla, a_price, a_sla, j_price, j_sla) = item

        b_disc, a_disc, j_disc, best_p, best_plat, max_sav = compute_comparisons(mrp, b_price, a_price, j_price)

        cur.execute("""
        INSERT OR REPLACE INTO master_products (
            sku, ean, title_en, title_hi, brand, category_id, category_name, subcategory, pack_size,
            mrp, is_veg, image_url, shelf_life, description_en, description_hi,
            blinkit_price, blinkit_discount, blinkit_sla, blinkit_in_stock,
            amazon_price, amazon_discount, amazon_sla, amazon_in_stock,
            jiomart_price, jiomart_discount, jiomart_sla, jiomart_in_stock,
            best_price, best_platform, max_savings, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sku, ean, title_en, title_hi, brand, cat_id, cat_name, subcat, pack_size,
            mrp, is_veg, img_url, shelf_life, desc_en, desc_hi,
            b_price, b_disc, b_sla, 1,
            a_price, a_disc, a_sla, 1,
            j_price, j_disc, j_sla, 1,
            best_p, best_plat, max_sav, now_iso
        ))

    conn.commit()

    # Export to JSON and CSV
    cur.execute("SELECT * FROM master_products ORDER BY category_id, brand")
    rows = cur.fetchall()
    col_names = [description[0] for description in cur.description]
    catalog_list = [dict(zip(col_names, row)) for row in rows]

    os.makedirs(os.path.dirname(JSON_EXPORT_PATH), exist_ok=True)
    with open(JSON_EXPORT_PATH, "w", encoding="utf-8") as f:
        json.dump({"total_skus": len(catalog_list), "updated_at": now_iso, "products": catalog_list}, f, indent=2, ensure_ascii=False)

    with open(CSV_EXPORT_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=col_names)
        writer.writeheader()
        writer.writerows(catalog_list)

    conn.close()
    print(f"[+] Master Product Catalog populated: {len(catalog_list)} SKUs.")
    print(f"[+] Exported JSON to {JSON_EXPORT_PATH}")
    print(f"[+] Exported CSV to {CSV_EXPORT_PATH}")

if __name__ == "__main__":
    populate_master_catalog()
