import sqlite3
import os
import datetime

DB_PATH = "/root/projects/quick_commerce/quick_commerce.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id TEXT PRIMARY KEY,
        name_en TEXT NOT NULL,
        name_hi TEXT NOT NULL,
        icon TEXT NOT NULL,
        sort_order INTEGER DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        category_id TEXT NOT NULL,
        title_en TEXT NOT NULL,
        title_hi TEXT NOT NULL,
        pack_size TEXT NOT NULL,
        mrp REAL NOT NULL,
        price REAL NOT NULL,
        discount_percent INTEGER DEFAULT 0,
        is_veg INTEGER DEFAULT 1,
        image_url TEXT NOT NULL,
        badge TEXT DEFAULT '10 MINS',
        stock INTEGER DEFAULT 100,
        description_en TEXT,
        description_hi TEXT,
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_number TEXT PRIMARY KEY,
        customer_name TEXT NOT NULL,
        mobile_number TEXT NOT NULL,
        address TEXT NOT NULL,
        pincode TEXT NOT NULL,
        payment_method TEXT NOT NULL,
        item_total REAL NOT NULL,
        delivery_fee REAL NOT NULL,
        handling_fee REAL NOT NULL,
        discount REAL NOT NULL,
        grand_total REAL NOT NULL,
        promo_code TEXT,
        status TEXT NOT NULL,
        rider_name TEXT,
        rider_phone TEXT,
        rider_vehicle TEXT,
        created_at TEXT NOT NULL,
        delivery_eta_minutes INTEGER DEFAULT 10
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT NOT NULL,
        product_id TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        total_price REAL NOT NULL,
        FOREIGN KEY (order_number) REFERENCES orders(order_number),
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    """)

    # Seed Categories
    categories = [
        ("veg_fruits", "Vegetables & Fruits", "सब्जियां और फल", "🥦", 1),
        ("dairy_bread", "Dairy, Bread & Eggs", "डेयरी, ब्रेड और अंडे", "🥛", 2),
        ("munchies", "Munchies & Chips", "नमकीन और चिप्स", "🍿", 3),
        ("cold_drinks", "Cold Drinks & Juices", "कोल्ड ड्रिंक्स और जूस", "🥤", 4),
        ("instant_food", "Instant & Frozen Food", "इंस्टेंट और फ्रोजन फूड", "🍜", 5),
        ("tea_coffee", "Tea, Coffee & Drinks", "चाय, कॉफी और पेय", "☕", 6),
        ("atta_rice_dal", "Atta, Rice & Dals", "आटा, चावल और दालें", "🌾", 7),
        ("masalas_dryfruits", "Masalas & Dry Fruits", "मसाले और मेवे", "🌶️", 8),
        ("personal_care", "Personal Care & Bath", "पर्सनल केयर", "🧴", 9),
        ("cleaning_home", "Cleaning & Household", "सफाई और घरेलू सामान", "🧹", 10),
    ]

    cur.executemany("""
    INSERT OR REPLACE INTO categories (id, name_en, name_hi, icon, sort_order)
    VALUES (?, ?, ?, ?, ?)
    """, categories)

    # Seed Products
    products = [
        # Vegetables & Fruits
        ("veg_onion", "veg_fruits", "Fresh Hybrid Onion", "ताजा हाइब्रिड प्याज", "1 kg", 45, 34, 24, 1, 
         "https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400&q=80", "10 MINS", 120, "Farm fresh crisp onions.", "खेत की ताज़ा और कुरकुरी प्याज।"),
        ("veg_potato", "veg_fruits", "Fresh Agra Potato (Aloo)", "ताजा आगरा आलू", "1 kg", 35, 26, 25, 1, 
         "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400&q=80", "10 MINS", 150, "Peeled or fried, best quality Agra potatoes.", "सब्जी व पराठे के लिए उत्तम गुणवत्ता के आलू।"),
        ("veg_tomato", "veg_fruits", "Ripe Red Tomato", "पके लाल देसी टमाटर", "1 kg", 40, 28, 30, 1, 
         "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400&q=80", "10 MINS", 80, "Juicy, firm and naturally red tomatoes.", "रसीले, कड़े और लाल टमाटर।"),
        ("veg_coriander", "veg_fruits", "Fresh Green Coriander (Dhaniya)", "ताजा हरा धनिया", "100 g", 15, 10, 33, 1, 
         "https://images.unsplash.com/photo-1596797882870-8c33deeac224?w=400&q=80", "10 MINS", 200, "Aromatic fresh green coriander bunch.", "खुशबूदार ताज़ा हरा धनिया।"),
        ("veg_ginger", "veg_fruits", "Fresh Ginger (Adrak)", "ताजा अदरक", "250 g", 40, 28, 30, 1, 
         "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=400&q=80", "10 MINS", 90, "Spicy and fibrous fresh ginger root.", "चाय और खाने के लिए ताज़ा अदरक।"),
        ("fruit_banana", "veg_fruits", "Robusta Banana", "पके केले (रोबस्टा)", "6 pcs", 45, 32, 28, 1, 
         "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&q=80", "10 MINS", 100, "Naturally ripened sweet bananas.", "मीठे और पौष्टिक रोबस्टा केले।"),
        ("fruit_apple", "veg_fruits", "Kinnaur Red Apple", "किन्नौर लाल सेब", "4 pcs (approx 600g)", 140, 115, 17, 1, 
         "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&q=80", "10 MINS", 60, "Crispy and sweet Himachal apples.", "कुरकुरे और मीठे सेब।"),

        # Dairy, Bread & Eggs
        ("dairy_amul_gold", "dairy_bread", "Amul Gold Full Cream Fresh Milk", "अमुल गोल्ड फुल क्रीम दूध", "500 ml", 34, 34, 0, 1, 
         "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400&q=80", "10 MINS", 300, "Rich and thick pasteurized full cream milk.", "गाढ़ा और शुद्ध पाश्चुरीकृत दूध।"),
        ("dairy_amul_butter", "dairy_bread", "Amul Salted Butter", "अमुल मक्खन", "100 g", 60, 58, 3, 1, 
         "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400&q=80", "10 MINS", 140, "Classic Indian salted table butter.", "स्वाद में बेमिसाल अमूल मक्खन।"),
        ("dairy_curd", "dairy_bread", "Mother Dairy Classic Curd / Dahi", "मदर डेयरी ताजा दही", "400 g", 35, 35, 0, 1, 
         "https://images.unsplash.com/photo-1571212515416-fef01fc43637?w=400&q=80", "10 MINS", 120, "Creamy, thick and set traditional curd.", "गाढ़ा और स्वादिष्ट ताज़ा दही।"),
        ("dairy_bread_brown", "dairy_bread", "English Oven 100% Whole Wheat Brown Bread", "होल व्हीट ब्राउन ब्रेड", "400 g", 55, 48, 12, 1, 
         "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&q=80", "10 MINS", 80, "Fibre-rich healthy whole wheat loaf.", "फाइबर से भरपूर ब्राउन ब्रेड।"),
        ("dairy_paneer", "dairy_bread", "Amul Fresh Malai Paneer", "अमुल मलाई पनीर", "200 g", 95, 88, 7, 1, 
         "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=80", "10 MINS", 110, "Soft and spongy premium malai paneer.", "मुलायम और ताज़ा मलाई पनीर।"),
        ("dairy_eggs", "dairy_bread", "Farm Fresh White Eggs", "फार्म ताजा सफेद अंडे", "6 pcs", 50, 42, 16, 0, 
         "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&q=80", "10 MINS", 200, "Clean, hygienic, protein-rich eggs.", "प्रोटीन युक्त ताज़ा फार्म अंडे।"),

        # Munchies & Chips
        ("snack_lays_classic", "munchies", "Lay's India's Magic Masala Potato Chips", "लेज़ मैजिक मसाला चिप्स", "50 g", 20, 20, 0, 1, 
         "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&q=80", "10 MINS", 250, "Signature spicy Indian potato chips.", "मसालेदार और कुरकुरे चिप्स।"),
        ("snack_kurkure", "munchies", "Kurkure Masala Munch Crispy Namkeen", "कुरकुरे मसाला मंच", "75 g", 20, 19, 5, 1, 
         "https://images.unsplash.com/photo-1621447504864-d8686e12698c?w=400&q=80", "10 MINS", 180, "Tedha hai par mera hai chatpata snack.", "चटपटा और कुरकुरा स्नैक।"),
        ("snack_haldiram_bhujia", "munchies", "Haldiram's Nagpur Aloo Bhujia", "हल्दीराम आलू भुजिया", "200 g", 65, 58, 10, 1, 
         "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80", "10 MINS", 140, "Crispy and spicy mint-flavored potato sev.", "पुदीने के स्वाद वाली तीखी आलू भुजिया।"),
        ("snack_doritos", "munchies", "Doritos Sweet Chilli Nachos", "डोरिटोस स्वीट चिली नाचोस", "82 g", 50, 45, 10, 1, 
         "https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=400&q=80", "10 MINS", 90, "Crunchy corn tortilla chips with sweet chilli kick.", "कुरकुरे कॉर्न टॉर्टिला नाचोस।"),

        # Cold Drinks & Juices
        ("drink_coca_cola", "drink_coca_cola", "Coca-Cola Original Taste Soft Drink", "कोका-कोला ओरिजिनल", "750 ml", 40, 38, 5, 1, 
         "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400&q=80", "10 MINS", 160, "Chilled refreshing bubbly cola.", "ठंडी और ताज़गी भरी कोका-कोला।"),
        ("drink_thums_up", "cold_drinks", "Thums Up Charged Carbonated Drink", "थम्स अप तूफानी ड्रिंक", "750 ml", 40, 38, 5, 1, 
         "https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=400&q=80", "10 MINS", 140, "Strong taste with thunderous fizz.", "कड़क और तूफानी थम्स अप।"),
        ("drink_frooti", "cold_drinks", "Parle Frooti Mango Drink", "पारले फ्रूटी मैंगो ड्रिंक", "600 ml", 35, 32, 8, 1, 
         "https://images.unsplash.com/photo-1546173159-315724a31696?w=400&q=80", "10 MINS", 120, "Real juicy Alphonso mango refreshment.", "स्वादिष्ट और रसीला आम का रस।"),
        ("drink_bisleri", "cold_drinks", "Bisleri Mineral Water with Minerals", "बिसलेरी मिनरल वाटर", "1 L", 20, 20, 0, 1, 
         "https://images.unsplash.com/photo-1548839140-29a749e1bc4e?w=400&q=80", "10 MINS", 300, "Purified mineral water with added minerals.", "शुद्ध और मिनरल युक्त पानी।"),

        # Instant & Frozen Food
        ("instant_maggi", "instant_food", "Maggi 2-Minute Masala Instant Noodles", "मैगी 2-मिनट मसाला नूडल्स", "4x70 g (Pack of 4)", 60, 56, 6, 1, 
         "https://images.unsplash.com/photo-1612927601601-6638404737ce?w=400&q=80", "10 MINS", 220, "India's favorite classic 2-minute noodle pack.", "भारत की पसंदीदा 2-मिनट मैगी।"),
        ("instant_yippee", "instant_food", "Sunfeast YiPPee! Magic Masala Noodles", "सनफीस्ट यिप्पी नूडल्स", "240 g (Pack of 4)", 55, 50, 9, 1, 
         "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=400&q=80", "10 MINS", 110, "Non-sticky, round slurpy noodles.", "मसालेदार और नॉन-स्टिकी नूडल्स।"),
        ("instant_oats", "instant_food", "Quaker Rolled Wholegrain Instant Oats", "क्वेकर रोल्ड ओट्स", "400 g", 110, 92, 16, 1, 
         "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?w=400&q=80", "10 MINS", 95, "Heart-healthy 100% natural wholegrain oats.", "स्वस्थ दिल के लिए 100% होल ग्रेन ओट्स।"),

        # Tea, Coffee & Drinks
        ("tea_red_label", "tea_coffee", "Brooke Bond Red Label Strong Tea", "रेड लेबल कड़क चाय", "250 g", 130, 115, 11, 1, 
         "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400&q=80", "10 MINS", 150, "Blended with the goodness of quality Assam leaves.", "स्वाद और कड़कपन से भरपूर चायपत्ती।"),
        ("coffee_nescafe", "tea_coffee", "Nescafe Classic 100% Pure Instant Coffee", "नेस्कैफे क्लासिक कॉफी", "50 g", 185, 165, 10, 1, 
         "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&q=80", "10 MINS", 85, "Rich aroma with bold coffee flavor.", "ताज़गी भरी खुशबूदार कॉफी।"),

        # Atta, Rice & Dals
        ("staple_aashirvaad_atta", "atta_rice_dal", "Aashirvaad Shudh Chakki Whole Wheat Atta", "आशीर्वाद शुद्ध चक्की आटा", "5 kg", 260, 228, 12, 1, 
         "https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400&q=80", "10 MINS", 180, "100% whole wheat with natural dietary fibre.", "नरम और फूली हुई रोटियों के लिए चक्की आटा।"),
        ("staple_daawat_rice", "atta_rice_dal", "Daawat Rozana Super Basmati Rice", "दावत रोज़ाना बासमती चावल", "1 kg", 125, 98, 21, 1, 
         "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&q=80", "10 MINS", 140, "Slender, aromatic long grain basmati rice.", "लंबा और खुशबूदार बासमती चावल।"),
        ("staple_toor_dal", "atta_rice_dal", "Tata Sampann Unpolished Toor Dal (Arhar)", "टाटा सम्पन्न अरहर दाल", "1 kg", 180, 155, 13, 1, 
         "https://images.unsplash.com/photo-1515543237350-b3eea1ec8082?w=400&q=80", "10 MINS", 130, "Unpolished, naturally processed protein-packed dal.", "बिना पॉलिश की शुद्ध और पौष्टिक अरहर दाल।"),

        # Masalas & Dry Fruits
        ("masala_mdh_chana", "masalas_dryfruits", "MDH Chana Masala Spice Blend", "एमडीएच चना मसाला", "100 g", 85, 76, 10, 1, 
         "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=400&q=80", "10 MINS", 120, "Authentic Punjabi chana flavor spice mix.", "स्वादिष्ट पंजाबी छोले मसाला।"),
        ("dryfruit_almond", "masalas_dryfruits", "California Crunchy Badam (Almonds)", "कैलिफोर्निया बादाम गिरि", "250 g", 260, 215, 17, 1, 
         "https://images.unsplash.com/photo-1508061252224-237ff54ed0a2?w=400&q=80", "10 MINS", 110, "Premium handpicked crunchy almonds.", "प्रीमियम और स्वादिष्ट कैलिफोर्निया बादाम।"),

        # Personal Care & Bath
        ("care_dettol_soap", "personal_care", "Dettol Original Germ Protection Bathing Soap", "डेटॉल ओरिजिनल साबुन", "4x75 g (Pack of 4)", 140, 122, 12, 1, 
         "https://images.unsplash.com/photo-1607006314181-79b8a82cfde8?w=400&q=80", "10 MINS", 150, "Trusted 99.9% germ defense bathing soap.", "कीटाणुओं से 99.9% सुरक्षा देने वाला साबुन।"),
        ("care_colgate", "personal_care", "Colgate MaxFresh Peppermint Toothpaste", "कोलगेट मैक्सफ्रेश टूथपेस्ट", "150 g", 120, 102, 15, 1, 
         "https://images.unsplash.com/photo-1559591937-e111a91e1d2c?w=400&q=80", "10 MINS", 160, "Cooling peppermint with breath-freshening crystals.", "ताज़ा सांसों के लिए पिपरमिंट टूथपेस्ट।"),

        # Cleaning & Household
        ("clean_vim_gel", "cleaning_home", "Vim Lemon Dishwash Liquid Gel", "विम लेमन डिशवॉश जेल", "500 ml", 125, 110, 12, 1, 
         "https://images.unsplash.com/photo-1585832770485-e68a5dbfad52?w=400&q=80", "10 MINS", 140, "Degreases utensils with power of 100 lemons.", "100 नींबू की शक्ति वाला बर्तन धोने का जेल।"),
        ("clean_surf_excel", "cleaning_home", "Surf Excel Easy Wash Detergent Powder", "सर्फ एक्सेल इजी वॉश पाउडर", "1 kg", 145, 130, 10, 1, 
         "https://images.unsplash.com/photo-1582735689369-4fe89db7114c?w=400&q=80", "10 MINS", 180, "Tough stain removal in 1 stroke.", "जिद्दी दाग मिटाने वाला डिटर्जेंट पाउडर।")
    ]

    cur.executemany("""
    INSERT OR REPLACE INTO products 
    (id, category_id, title_en, title_hi, pack_size, mrp, price, discount_percent, is_veg, image_url, badge, stock, description_en, description_hi)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, products)

    conn.commit()
    conn.close()
    print("[+] Database initialized and seeded successfully.")

if __name__ == "__main__":
    init_db()
