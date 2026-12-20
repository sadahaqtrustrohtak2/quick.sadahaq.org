#!/usr/bin/env python3
import sqlite3
import json
import csv
import os
import datetime

DB_PATH = "/root/projects/quick_commerce/quick_commerce.db"
JSON_EXPORT_PATH = "/root/projects/quick_commerce/static/master_catalog.json"
CSV_EXPORT_PATH = "/root/projects/quick_commerce/static/master_catalog.csv"

def compute_comparisons(mrp, b_p, a_p, j_p):
    prices = {"Blinkit": b_p, "Amazon": a_p, "JioMart": j_p}
    best_platform = min(prices, key=prices.get)
    best_price = prices[best_platform]
    max_savings = round(mrp - best_price, 2)
    b_disc = int(round(((mrp - b_p) / mrp) * 100)) if mrp > b_p else 0
    a_disc = int(round(((mrp - a_p) / mrp) * 100)) if mrp > a_p else 0
    j_disc = int(round(((mrp - j_p) / mrp) * 100)) if mrp > j_p else 0
    return b_disc, a_disc, j_disc, best_price, best_platform, max_savings

def build_full_catalog():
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

    cur.execute("DELETE FROM master_products")

    now_iso = datetime.datetime.utcnow().isoformat() + "Z"

    # 100 Essential Quick Commerce Products
    raw_catalog = [
        # 1. Vegetables & Fruits
        ("QC-VEG-ONION-1KG", "8901001000011", "Fresh Hybrid Red Onion", "ताजा हाइब्रिड प्याज", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Root Vegetables", "1 kg", 45.0, 1,
         "https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400&q=80", "7 Days",
         "Crisp, farm-fresh red onions sourced directly from Nashik farms.",
         "खेत की ताज़ा और कड़क लाल प्याज।",
         32.0, "10 Mins", 36.0, "2 Hours (Fresh)", 34.0, "Same Day"),

        ("QC-VEG-POTATO-1KG", "8901001000028", "Agra Fresh Table Potato (Aloo)", "ताजा आगरा आलू", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Root Vegetables", "1 kg", 35.0, 1,
         "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400&q=80", "14 Days",
         "Premium quality non-sprouting medium sized Agra table potatoes.",
         "सब्जी व पराठे के लिए उत्तम गुणवत्ता के आगरा आलू।",
         24.0, "10 Mins", 27.0, "2 Hours (Fresh)", 26.0, "Same Day"),

        ("QC-VEG-TOMATO-1KG", "8901001000035", "Ripe Red Hybrid Tomato", "पके लाल हाइब्रिड टमाटर", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Salad Vegetables", "1 kg", 40.0, 1,
         "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400&q=80", "5 Days",
         "Juicy, firm and plump naturally ripened red tomatoes.",
         "रसीले, कड़े और प्राकृतिक रूप से पके लाल टमाटर।",
         26.0, "10 Mins", 29.0, "2 Hours (Fresh)", 28.0, "Same Day"),

        ("QC-VEG-CORIANDER-100G", "8901001000042", "Fresh Green Coriander (Dhaniya)", "ताजा हरा धनिया", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Leafy Vegetables", "100 g Bunch", 15.0, 1,
         "https://images.unsplash.com/photo-1596797882870-8c33deeac224?w=400&q=80", "3 Days",
         "Aromatic, clean unblemished fresh green coriander leaves.",
         "खुशबूदार और ताज़ा हरा धनिया गड्डी।",
         9.0, "10 Mins", 12.0, "2 Hours (Fresh)", 10.0, "Same Day"),

        ("QC-VEG-GINGER-250G", "8901001000059", "Fresh Mountain Ginger (Adrak)", "ताजा पहाड़ी अदरक", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Spices & Herbs", "250 g", 40.0, 1,
         "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=400&q=80", "10 Days",
         "Washed and unpeeled spicy fibrous mountain ginger root.",
         "चाय और खाने के स्वाद के लिए ताज़ा अदरक।",
         28.0, "10 Mins", 30.0, "2 Hours (Fresh)", 29.0, "Same Day"),

        ("QC-FRUIT-BANANA-6PCS", "8901001000066", "Robusta Ripe Sweet Banana", "पके केले (रोबस्टा)", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Fresh Fruits", "6 pcs", 45.0, 1,
         "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&q=80", "4 Days",
         "Ethylene-ripened, naturally sweet and energy-packed bananas.",
         "मीठे और पौष्टिक ताज़ा रोबस्टा केले।",
         30.0, "10 Mins", 34.0, "2 Hours (Fresh)", 32.0, "Same Day"),

        ("QC-FRUIT-APPLE-4PCS", "8901001000073", "Himachal Kinnaur Royal Delicious Apple", "किन्नौर सेब", "Farm Fresh",
         "veg_fruits", "Vegetables & Fruits", "Fresh Fruits", "4 pcs (~600g)", 140.0, 1,
         "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&q=80", "14 Days",
         "Crispy, juicy and red mountain apples packed in protective mesh.",
         "कुरकुरे और मीठे किन्नौर लाल सेब।",
         110.0, "10 Mins", 118.0, "2 Hours (Fresh)", 115.0, "Same Day"),

        # 2. Dairy, Bread & Eggs
        ("QC-AMUL-GOLD-500", "8901262010015", "Amul Gold Full Cream Fresh Milk", "अमुल गोल्ड फुल क्रीम दूध", "Amul",
         "dairy_bread", "Dairy, Bread & Eggs", "Milk", "500 ml Pouch", 34.0, 1,
         "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400&q=80", "2 Days",
         "6.0% milk fat and 9.0% SNF rich full cream pasteurized milk.",
         "6% वसा युक्त शुद्ध पाश्चुरीकृत फुल क्रीम दूध।",
         34.0, "10 Mins", 34.0, "2 Hours (Fresh)", 32.5, "Same Day"),

        ("QC-AMUL-TAAZA-500", "8901262010022", "Amul Taaza Toned Fresh Milk", "अमुल ताज़ा टोन्ड दूध", "Amul",
         "dairy_bread", "Dairy, Bread & Eggs", "Milk", "500 ml Pouch", 28.0, 1,
         "https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400&q=80", "2 Days",
         "3.0% milk fat and 8.5% SNF light and wholesome toned milk.",
         "हल्का और पौष्टिक पाश्चुरीकृत टोन्ड दूध।",
         28.0, "10 Mins", 28.0, "2 Hours (Fresh)", 27.0, "Same Day"),

        ("QC-AMUL-BUTTER-100", "8901262020014", "Amul Salted Table Butter", "अमुल मक्खन", "Amul",
         "dairy_bread", "Dairy, Bread & Eggs", "Butter", "100 g Cartridge", 60.0, 1,
         "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400&q=80", "9 Months",
         "Utterly Butterly Delicious salted table butter from pure cream.",
         "ताज़ा मलाई से बना अमूल मक्खन।",
         58.0, "10 Mins", 57.0, "2 Hours (Fresh)", 56.5, "Same Day"),

        ("QC-AMUL-PANEER-200", "8901262030013", "Amul Fresh Malai Paneer", "अमुल मलाई पनीर", "Amul",
         "dairy_bread", "Dairy, Bread & Eggs", "Paneer", "200 g Pack", 95.0, 1,
         "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=80", "45 Days",
         "Rich and spongy vacuum-sealed traditional malai paneer block.",
         "मुलायम और ताज़ा मलाई पनीर।",
         88.0, "10 Mins", 89.0, "2 Hours (Fresh)", 86.0, "Same Day"),

        ("QC-AMUL-GHEE-1L", "8901262040012", "Amul Pure Ghee Poly Pouch", "अमुल शुद्ध देसी घी", "Amul",
         "dairy_bread", "Dairy, Bread & Eggs", "Ghee", "1 L Pouch", 650.0, 1,
         "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400&q=80", "9 Months",
         "Granular traditional pure cow and buffalo milk ghee with rich aroma.",
         "दानेदार और खुशबूदार शुद्ध अमूल देसी घी।",
         610.0, "10 Mins", 585.0, "Tomorrow (Pantry)", 579.0, "Same Day"),

        ("QC-MD-DAHI-400", "8901648010019", "Mother Dairy Classic Dahi / Curd", "मदर डेयरी ताजा दही", "Mother Dairy",
         "dairy_bread", "Dairy, Bread & Eggs", "Curd", "400 g Tub", 35.0, 1,
         "https://images.unsplash.com/photo-1571212515416-fef01fc43637?w=400&q=80", "10 Days",
         "Traditional thick set curd with live active cultures.",
         "गाढ़ा और मलाईदार ताज़ा दही।",
         35.0, "10 Mins", 34.0, "2 Hours (Fresh)", 33.0, "Same Day"),

        ("QC-ENG-BREAD-BROWN-400", "8906015520012", "English Oven 100% Whole Wheat Brown Bread", "होल व्हीट ब्राउन ब्रेड", "English Oven",
         "dairy_bread", "Dairy, Bread & Eggs", "Bread", "400 g Loaf", 55.0, 1,
         "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&q=80", "5 Days",
         "Soft whole wheat bread made without added maida, rich in dietary fiber.",
         "100% होल व्हीट फाइबर युक्त ब्राउन ब्रेड।",
         48.0, "10 Mins", 52.0, "Tomorrow (Pantry)", 49.0, "Same Day"),

        ("QC-EGGS-WHITE-6", "8908001120018", "Farm Fresh White Table Eggs", "फार्म ताजा सफेद अंडे", "Eggoz",
         "dairy_bread", "Dairy, Bread & Eggs", "Eggs", "6 pcs Box", 50.0, 0,
         "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&q=80", "21 Days",
         "Hygienically sorted and packed farm fresh graded white table eggs.",
         "स्वच्छ और प्रोटीन युक्त ताज़ा फार्म अंडे।",
         42.0, "10 Mins", 44.0, "2 Hours (Fresh)", 40.0, "Same Day"),

        # 3. Atta, Rice, Oil & Dals
        ("QC-AASH-ATTA-5KG", "8901725121112", "Aashirvaad Shudh Chakki Whole Wheat Atta", "आशीर्वाद शुद्ध चक्की आटा", "Aashirvaad",
         "atta_rice_dal", "Atta, Rice & Dals", "Atta", "5 kg Bag", 260.0, 1,
         "https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400&q=80", "3 Months",
         "100% pure whole wheat grain flour ground on traditional stone chakki.",
         "नरम रोटियों के लिए 100% शुद्ध चक्की आटा।",
         228.0, "10 Mins", 218.0, "Tomorrow (Pantry)", 222.0, "Same Day"),

        ("QC-FORT-SUNLITE-1L", "8906007280014", "Fortune Sunlite Refined Sunflower Oil", "फॉर्च्यून सनलाइट रिफाइंड तेल", "Fortune",
         "atta_rice_dal", "Atta, Rice & Dals", "Edible Oil", "1 L Pouch", 165.0, 1,
         "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&q=80", "9 Months",
         "Refined sunflower oil enriched with vitamins A, D & E.",
         "विटामिन ए और डी युक्त रिफाइंड सूरजमुखी तेल।",
         142.0, "10 Mins", 136.0, "Tomorrow (Pantry)", 134.0, "Same Day"),

        ("QC-FORT-MUSTARD-1L", "8906007280038", "Fortune Kachi Ghani Pure Mustard Oil", "फॉर्च्यून कच्ची घानी सरसों तेल", "Fortune",
         "atta_rice_dal", "Atta, Rice & Dals", "Edible Oil", "1 L Bottle", 175.0, 1,
         "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&q=80", "9 Months",
         "Cold pressed pungent pure mustard oil made from first grade seeds.",
         "तीखे स्वाद और खुशबू वाला कच्ची घानी सरसों तेल।",
         152.0, "10 Mins", 148.0, "Tomorrow (Pantry)", 144.0, "Same Day"),

        ("QC-TATA-TOOR-1KG", "8901012111019", "Tata Sampann Unpolished Toor Dal (Arhar)", "टाटा सम्पन्न अरहर दाल", "Tata Sampann",
         "atta_rice_dal", "Atta, Rice & Dals", "Pulses", "1 kg Bag", 185.0, 1,
         "https://images.unsplash.com/photo-1515543237350-b3eea1ec8082?w=400&q=80", "12 Months",
         "Unpolished arhar dal preserving dietary fiber, protein and natural aroma.",
         "बिना पॉलिश की हुई शुद्ध और पौष्टिक अरहर दाल।",
         158.0, "10 Mins", 152.0, "Tomorrow (Pantry)", 148.0, "Same Day"),

        ("QC-TATA-MOONG-1KG", "8901012112016", "Tata Sampann Unpolished Moong Dal Chilka", "टाटा सम्पन्न मूंग दाल छिलका", "Tata Sampann",
         "atta_rice_dal", "Atta, Rice & Dals", "Pulses", "1 kg Bag", 170.0, 1,
         "https://images.unsplash.com/photo-1515543237350-b3eea1ec8082?w=400&q=80", "12 Months",
         "Fiber rich unpolished split green moong dal for light digestion.",
         "आसानी से पचने वाली मूंग दाल छिलका।",
         148.0, "10 Mins", 142.0, "Tomorrow (Pantry)", 139.0, "Same Day"),

        ("QC-DAAWAT-ROZ-1KG", "8901537001018", "Daawat Rozana Super Basmati Rice", "दावत रोज़ाना बासमती चावल", "Daawat",
         "atta_rice_dal", "Atta, Rice & Dals", "Rice", "1 kg Bag", 125.0, 1,
         "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&q=80", "24 Months",
         "Naturally aged basmati rice grains that cook fluffy and fragrant.",
         "रोज़ के भोजन के लिए उत्तम बासमती चावल।",
         98.0, "10 Mins", 94.0, "Tomorrow (Pantry)", 92.0, "Same Day"),

        ("QC-INDIA-GATE-FEAST-1KG", "8901460010018", "India Gate Feast Rozzana Basmati Rice", "इंडिया गेट फीस्ट बासमती चावल", "India Gate",
         "atta_rice_dal", "Atta, Rice & Dals", "Rice", "1 kg Bag", 140.0, 1,
         "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&q=80", "24 Months",
         "Aged long slender basmati grains ideal for daily pulao and biryani.",
         "पुलाव और बिरयानी के लिए लंबा बासमती चावल।",
         110.0, "10 Mins", 104.0, "Tomorrow (Pantry)", 102.0, "Same Day"),

        ("QC-TATA-SALT-1KG", "8901012101010", "Tata Salt Vacuum Evaporated Iodised Salt", "टाटा नमक देश का नमक", "Tata Salt",
         "atta_rice_dal", "Atta, Rice & Dals", "Salt", "1 kg Bag", 28.0, 1,
         "https://images.unsplash.com/photo-1518110925495-5fe2fda0442c?w=400&q=80", "24 Months",
         "Desh ka Namak with iodine guarantee for children's healthy development.",
         "शुद्ध वैक्यूम इवैपोरेटेड आयोडीन युक्त नमक।",
         28.0, "10 Mins", 26.0, "Tomorrow (Pantry)", 25.0, "Same Day"),

        ("QC-MADHUR-SUGAR-1KG", "8906001010013", "Madhur Pure & Hygienic Refined Sugar", "मधुर शुद्ध रिफाइंड चीनी", "Madhur",
         "atta_rice_dal", "Atta, Rice & Dals", "Sugar", "1 kg Bag", 62.0, 1,
         "https://images.unsplash.com/photo-1581441363689-1f3c3c414635?w=400&q=80", "24 Months",
         "100% sulphur-free, sparkling white refined sugar crystals.",
         "सल्फर-मुक्त शुद्ध और सफेद चीनी।",
         54.0, "10 Mins", 51.0, "Tomorrow (Pantry)", 49.0, "Same Day"),

        # 4. Munchies & Chips
        ("QC-LAYS-MAGIC-50G", "8901491101014", "Lay's India's Magic Masala Potato Chips", "लेज़ मैजिक मसाला चिप्स", "Lay's",
         "munchies", "Munchies & Chips", "Potato Chips", "50 g Pouch", 20.0, 1,
         "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&q=80", "4 Months",
         "Ridge cut potato chips coated in hot, savory North Indian spices.",
         "तीखे और कुरकुरे उत्तर भारतीय आलू चिप्स।",
         18.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.5, "Same Day"),

        ("QC-LAYS-CREAM-50G", "8901491102011", "Lay's American Style Cream & Onion Chips", "लेज़ क्रीम एंड अनियन चिप्स", "Lay's",
         "munchies", "Munchies & Chips", "Potato Chips", "50 g Pouch", 20.0, 1,
         "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&q=80", "4 Months",
         "Classic crunchy potato crisps flavored with smooth sour cream and herbs.",
         "क्रीम और प्याज के स्वाद वाले कुरकुरे चिप्स।",
         18.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.5, "Same Day"),

        ("QC-KURKURE-MASALA-75G", "8901491201011", "Kurkure Masala Munch Crispy Namkeen", "कुरकुरे मसाला मंच", "Kurkure",
         "munchies", "Munchies & Chips", "Namkeen", "75 g Pouch", 20.0, 1,
         "https://images.unsplash.com/photo-1621447504864-d8686e12698c?w=400&q=80", "4 Months",
         "Crispy fried puffed rice-corn snack with signature Indian tang.",
         "चटपटा और कुरकुरा कुरकुरे मसाला मंच।",
         19.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.0, "Same Day"),

        ("QC-HALD-BHUJIA-200G", "8904004401012", "Haldiram's Nagpur Aloo Bhujia", "हल्दीराम नागपुर आलू भुजिया", "Haldiram's",
         "munchies", "Munchies & Chips", "Namkeen", "200 g Pack", 65.0, 1,
         "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80", "6 Months",
         "Iconic crisp potato sev blended with mint and spice seasoning.",
         "पुदीने और मसालों से युक्त कुरकुरी आलू भुजिया।",
         58.0, "10 Mins", 56.0, "Tomorrow (Pantry)", 54.0, "Same Day"),

        ("QC-HALD-MOONG-200G", "8904004402019", "Haldiram's Nagpur Fried Moong Dal", "हल्दीराम नमकीन मूंग दाल", "Haldiram's",
         "munchies", "Munchies & Chips", "Namkeen", "200 g Pack", 65.0, 1,
         "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80", "6 Months",
         "Crispy salted fried green gram split pulses snack.",
         "कुरकुरी और हल्की नमकीन तली हुई मूंग दाल।",
         58.0, "10 Mins", 56.0, "Tomorrow (Pantry)", 54.0, "Same Day"),

        ("QC-DORITOS-CHEESE-82G", "8901491401015", "Doritos Nacho Cheese Flavoured Tortilla Chips", "डोरिटोस नाचो चीज चिप्स", "Doritos",
         "munchies", "Munchies & Chips", "Nachos", "82 g Pouch", 50.0, 1,
         "https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=400&q=80", "6 Months",
         "Triangular toasted corn tortilla chips loaded with tangy cheddar cheese.",
         "चीज के स्वाद वाले कुरकुरे कॉर्न नाचोस।",
         45.0, "10 Mins", 46.0, "Tomorrow (Pantry)", 44.0, "Same Day"),

        ("QC-BRIT-GOODDAY-200G", "8901063101012", "Britannia Good Day Butter Cookies", "ब्रिटानिया गुड डे बटर कुकीज", "Britannia",
         "munchies", "Munchies & Chips", "Biscuits", "200 g Pack", 45.0, 1,
         "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400&q=80", "6 Months",
         "Crisp golden butter cookies stamped with signature smile design.",
         "मुस्कान बिखेरने वाले स्वादिष्ट बटर बिस्कुट।",
         40.0, "10 Mins", 38.0, "Tomorrow (Pantry)", 37.0, "Same Day"),

        ("QC-BRIT-BOURBON-150G", "8901063102019", "Britannia Bourbon Chocolate Cream Biscuits", "ब्रिटानिया बॉर्बन बिस्कुट", "Britannia",
         "munchies", "Munchies & Chips", "Biscuits", "150 g Pack", 35.0, 1,
         "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400&q=80", "6 Months",
         "Rich chocolate sandwich biscuits dusted with sparkling sugar crystals.",
         "चॉकलेट क्रीम और चीनी के दानों वाले बिस्कुट।",
         30.0, "10 Mins", 29.0, "Tomorrow (Pantry)", 28.0, "Same Day"),

        ("QC-PARLE-G-250G", "8901719101014", "Parle-G Original Glucose Biscuits", "पारले-जी ग्लूको बिस्कुट", "Parle",
         "munchies", "Munchies & Chips", "Biscuits", "250 g Pack", 25.0, 1,
         "https://images.unsplash.com/photo-1590080875515-8a3a8dc5735e?w=400&q=80", "6 Months",
         "The world's favorite tea-time milk and wheat glucose biscuit.",
         "चाय के साथ भारत का पसंदीदा ग्लूकोज बिस्कुट।",
         25.0, "10 Mins", 24.0, "Tomorrow (Pantry)", 23.0, "Same Day"),

        ("QC-OREO-VANILLA-120G", "8901233010018", "Cadbury Oreo Original Vanilla Cream Sandwich", "कैडबरी ओरियो वैनिला बिस्कुट", "Oreo",
         "munchies", "Munchies & Chips", "Biscuits", "120 g Pack", 40.0, 1,
         "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400&q=80", "9 Months",
         "Twist, lick and dunk dark cocoa biscuits with rich vanilla filling.",
         "डार्क कोकोआ और वैनिला क्रीम वाले ओरियो बिस्कुट।",
         35.0, "10 Mins", 34.0, "Tomorrow (Pantry)", 33.0, "Same Day"),

        # 5. Cold Drinks & Juices
        ("QC-COCA-COLA-750", "8901764011112", "Coca-Cola Original Taste Carbonated Soft Drink", "कोका-कोला ओरिजिनल", "Coca-Cola",
         "cold_drinks", "Cold Drinks & Juices", "Soft Drinks", "750 ml Bottle", 40.0, 1,
         "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=400&q=80", "6 Months",
         "Chilled sparkling refreshing cola beverage.",
         "ताज़गी भरी ठंडी कोका-कोला।",
         38.0, "10 Mins", 38.0, "2 Hours (Fresh)", 36.0, "Same Day"),

        ("QC-THUMS-UP-750", "8901764021111", "Thums Up Charged Strong Cola Drink", "थम्स अप तूफानी ड्रिंक", "Thums Up",
         "cold_drinks", "Cold Drinks & Juices", "Soft Drinks", "750 ml Bottle", 40.0, 1,
         "https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=400&q=80", "6 Months",
         "Strong spicy fizz cola that packs a powerful punch.",
         "तूफानी कड़क स्वाद वाली थम्स अप।",
         38.0, "10 Mins", 37.0, "2 Hours (Fresh)", 36.0, "Same Day"),

        ("QC-SPRITE-750", "8901764031110", "Sprite Clear Lime Flavoured Soft Drink", "स्प्राइट लाइम ड्रिंक", "Sprite",
         "cold_drinks", "Cold Drinks & Juices", "Soft Drinks", "750 ml Bottle", 40.0, 1,
         "https://images.unsplash.com/photo-1625772299848-391b6a87d7b3?w=400&q=80", "6 Months",
         "Crisp lemon-lime soda delivering instant total refreshment.",
         "नींबू के स्वाद वाली ताज़गी भरी स्प्राइट।",
         38.0, "10 Mins", 38.0, "2 Hours (Fresh)", 36.0, "Same Day"),

        ("QC-FROOTI-600", "8901719201011", "Parle Frooti Real Mango Fruit Drink", "पारले फ्रूटी मैंगो ड्रिंक", "Frooti",
         "cold_drinks", "Cold Drinks & Juices", "Juices", "600 ml Bottle", 35.0, 1,
         "https://images.unsplash.com/photo-1546173159-315724a31696?w=400&q=80", "6 Months",
         "Sweet Alphonso mango pulp juice drink in grab-and-go pet bottle.",
         "असली आम के रस से बनी स्वादिष्ट फ्रूटी।",
         32.0, "10 Mins", 31.0, "Tomorrow (Pantry)", 30.0, "Same Day"),

        ("QC-REAL-MIXED-1L", "8901207010012", "Real Fruit Power Mixed Fruit Juice", "डाबर रियल मिक्स्ड फ्रूट जूस", "Real",
         "cold_drinks", "Cold Drinks & Juices", "Juices", "1 L Tetra Pak", 130.0, 1,
         "https://images.unsplash.com/photo-1546173159-315724a31696?w=400&q=80", "9 Months",
         "Wholesome goodness of 9 handpicked fruits without added preservatives.",
         "9 फलों के गुणों से भरपूर पौष्टिक मिक्स्ड फ्रूट जूस।",
         105.0, "10 Mins", 98.0, "Tomorrow (Pantry)", 99.0, "Same Day"),

        ("QC-BISLERI-1L", "8906017290012", "Bisleri Purified Water with Added Minerals", "बिसलेरी मिनरल वाटर", "Bisleri",
         "cold_drinks", "Cold Drinks & Juices", "Water", "1 L Bottle", 20.0, 1,
         "https://images.unsplash.com/photo-1548839140-29a749e1bc4e?w=400&q=80", "12 Months",
         "Pure mineral water enriched with essential magnesium and potassium.",
         "खनिज तत्वों से युक्त शुद्ध बिसलेरी पानी।",
         20.0, "10 Mins", 19.0, "2 Hours (Fresh)", 18.0, "Same Day"),

        ("QC-RED-BULL-250ML", "9002490100070", "Red Bull Energy Drink Can", "रेड बुल एनर्जी ड्रिंक", "Red Bull",
         "cold_drinks", "Cold Drinks & Juices", "Energy Drinks", "250 ml Can", 125.0, 1,
         "https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=400&q=80", "18 Months",
         "Vitalizes body and mind with caffeine, taurine and B-group vitamins.",
         "शरीर और दिमाग को तुरंत ऊर्जा देने वाली रेड बुल।",
         115.0, "10 Mins", 112.0, "2 Hours (Fresh)", 110.0, "Same Day"),

        # 6. Instant Food & Breakfast
        ("QC-MAGGI-MASALA-280G", "8901058852110", "Maggi 2-Minute Masala Instant Noodles", "मैगी 2-मिनट मसाला नूडल्स", "Nestle Maggi",
         "instant_food", "Instant & Frozen Food", "Noodles", "4x70 g (Pack of 4)", 60.0, 1,
         "https://images.unsplash.com/photo-1612927601601-6638404737ce?w=400&q=80", "9 Months",
         "India's all-time favorite quick noodle meal with spice tastemaker.",
         "भारत की सबसे पसंदीदा 2-मिनट मैगी नूडल्स।",
         56.0, "10 Mins", 54.0, "2 Hours (Fresh)", 52.0, "Same Day"),

        ("QC-YIPPEE-MAGIC-240G", "8901725131012", "Sunfeast YiPPee! Magic Masala Noodles", "सनफीस्ट यिप्पी नूडल्स", "Sunfeast",
         "instant_food", "Instant & Frozen Food", "Noodles", "4x60 g (Pack of 4)", 55.0, 1,
         "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=400&q=80", "9 Months",
         "Non-sticky round slurpy noodles infused with natural vegetable colors.",
         "नॉन-स्टिकी और मसालेदार लंबी यिप्पी नूडल्स।",
         50.0, "10 Mins", 48.0, "Tomorrow (Pantry)", 47.0, "Same Day"),

        ("QC-QUAKER-OATS-400G", "8901491301018", "Quaker Rolled Wholegrain Instant Oats", "क्वेकर रोल्ड ओट्स", "Quaker",
         "instant_food", "Instant & Frozen Food", "Cereals", "400 g Pouch", 110.0, 1,
         "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?w=400&q=80", "12 Months",
         "Heart-healthy 100% natural wholegrain rolled oats rich in protein & fiber.",
         "स्वस्थ दिल के लिए 100% प्राकृतिक होल ग्रेन ओट्स।",
         92.0, "10 Mins", 88.0, "Tomorrow (Pantry)", 85.0, "Same Day"),

        ("QC-KELLOGGS-CORN-475G", "8901499010011", "Kellogg's Real Almond & Honey Corn Flakes", "केलोग्स कॉर्न फ्लेक्स", "Kellogg's",
         "instant_food", "Instant & Frozen Food", "Cereals", "475 g Box", 230.0, 1,
         "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?w=400&q=80", "9 Months",
         "Crunchy sun-ripened golden corn flakes with almond slices and honey.",
         "बादाम और शहद युक्त कुरकुरे कॉर्न फ्लेक्स।",
         195.0, "10 Mins", 184.0, "Tomorrow (Pantry)", 188.0, "Same Day"),

        ("QC-KNORR-TOMATO-SOUP", "8901030431016", "Knorr Classic Thick Tomato Soup", "नॉर क्लासिक टमाटर सूप", "Knorr",
         "instant_food", "Instant & Frozen Food", "Soups", "53 g Pouch (Serves 4)", 60.0, 1,
         "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=400&q=80", "12 Months",
         "Restaurant-like rich creamy tomato soup with crunchy croutons.",
         "रेस्तरां जैसा गाढ़ा और स्वादिष्ट टमाटर सूप।",
         52.0, "10 Mins", 49.0, "Tomorrow (Pantry)", 48.0, "Same Day"),

        # 7. Tea, Coffee & Health Drinks
        ("QC-RED-LABEL-250G", "8901030381014", "Brooke Bond Red Label Natural Care Tea", "रेड लेबल नेचुरल केयर चाय", "Red Label",
         "tea_coffee", "Tea, Coffee & Drinks", "Tea", "250 g Pack", 140.0, 1,
         "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400&q=80", "12 Months",
         "Enhanced with 5 Ayurvedic herbs clinically proven to build immunity.",
         "तुलसी और अदरक के गुणों वाली कड़क चायपत्ती।",
         122.0, "10 Mins", 115.0, "Tomorrow (Pantry)", 118.0, "Same Day"),

        ("QC-TATA-TEA-GOLD-250G", "8901012121018", "Tata Tea Gold Fine Assam & Long Leaves", "टाटा टी गोल्ड चाय", "Tata Tea",
         "tea_coffee", "Tea, Coffee & Drinks", "Tea", "250 g Pack", 160.0, 1,
         "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400&q=80", "12 Months",
         "Exquisite blend of strong CTC tea with 15% aromatic long leaves.",
         "कड़कपन और खुशबू का बेजोड़ संगम टाटा टी गोल्ड।",
         138.0, "10 Mins", 132.0, "Tomorrow (Pantry)", 130.0, "Same Day"),

        ("QC-NESCAFE-CLASSIC-50G", "8901058861013", "Nescafe Classic 100% Pure Instant Coffee", "नेस्कैफे क्लासिक कॉफी", "Nescafe",
         "tea_coffee", "Tea, Coffee & Drinks", "Coffee", "50 g Glass Jar", 185.0, 1,
         "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&q=80", "24 Months",
         "Pure Soluble Coffee Powder with intensely bold roasted aroma.",
         "रोबस्टा बीन्स से बनी खुशबूदार नेस्कैफे कॉफी।",
         165.0, "10 Mins", 155.0, "Tomorrow (Pantry)", 158.0, "Same Day"),

        ("QC-BRU-INSTANT-100G", "8901030391013", "Bru Instant Coffee Chicory Mixture", "ब्रू इंस्टेंट कॉफी", "Bru",
         "tea_coffee", "Tea, Coffee & Drinks", "Coffee", "100 g Pouch", 220.0, 1,
         "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=400&q=80", "24 Months",
         "70% coffee and 30% chicory blend for authentic South Indian filter style.",
         "कॉफी और चिकोरी का खुशबूदार मिश्रण।",
         192.0, "10 Mins", 182.0, "Tomorrow (Pantry)", 185.0, "Same Day"),

        ("QC-BOURNVITA-500G", "8901233020017", "Cadbury Bournvita Chocolate Health Drink", "कैडबरी बोर्नविटा", "Bournvita",
         "tea_coffee", "Tea, Coffee & Drinks", "Health Drinks", "500 g Refill Jar", 240.0, 1,
         "https://images.unsplash.com/photo-1544787219-7f47ccb76574?w=400&q=80", "12 Months",
         "Inner strength formula fortified with vitamins D, B2, B9 & B12.",
         "विटामिन और मिनरल्स से भरपूर चॉकलेट हेल्थ ड्रिंक।",
         218.0, "10 Mins", 204.0, "Tomorrow (Pantry)", 208.0, "Same Day"),

        # 8. Masalas & Dry Fruits
        ("QC-MDH-CHANA-100G", "8902167010014", "MDH Chana Masala Spice Blend", "एमडीएच चना मसाला", "MDH",
         "masalas_dryfruits", "Masalas & Dry Fruits", "Spices", "100 g Box", 85.0, 1,
         "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=400&q=80", "12 Months",
         "Authentic Punjabi chana curry seasoning with pomegranate and amchur.",
         "स्वादिष्ट पंजाबी छोले के लिए शुद्ध मसाला।",
         76.0, "10 Mins", 72.0, "Tomorrow (Pantry)", 70.0, "Same Day"),

        ("QC-MDH-DEGGI-100G", "8902167020013", "MDH Deggi Mirch Natural Red Chilli Powder", "एमडीएच देगी मिर्च पाउडर", "MDH",
         "masalas_dryfruits", "Masalas & Dry Fruits", "Spices", "100 g Box", 110.0, 1,
         "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=400&q=80", "12 Months",
         "Selected blend of Kashmiri chillies giving radiant red gravy color.",
         "सब्जी को शानदार लाल रंग देने वाली देगी मिर्च।",
         98.0, "10 Mins", 92.0, "Tomorrow (Pantry)", 90.0, "Same Day"),

        ("QC-EVEREST-TURMERIC-200G", "8901786010012", "Everest Pure Turmeric Powder (Haldi)", "एवरेस्ट हल्दी पाउडर", "Everest",
         "masalas_dryfruits", "Masalas & Dry Fruits", "Spices", "200 g Box", 65.0, 1,
         "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=400&q=80", "12 Months",
         "High-curcumin Salem turmeric roots pulverized under cryogenic conditions.",
         "शुद्ध और प्राकृतिक रंग वाली एवरेस्ट हल्दी।",
         58.0, "10 Mins", 54.0, "Tomorrow (Pantry)", 52.0, "Same Day"),

        ("QC-ALMOND-CALIF-250G", "8906085110018", "Happilo Premium California Crunchy Almonds", "हैपिलो कैलिफोर्निया बादाम", "Happilo",
         "masalas_dryfruits", "Masalas & Dry Fruits", "Dry Fruits", "250 g Pouch", 260.0, 1,
         "https://images.unsplash.com/photo-1508061252224-237ff54ed0a2?w=400&q=80", "9 Months",
         "100% natural, raw California almonds high in vitamin E & magnesium.",
         "प्रीमियम और कुरकुरे कैलिफोर्निया बादाम गिरि।",
         215.0, "10 Mins", 199.0, "Tomorrow (Pantry)", 205.0, "Same Day"),

        ("QC-CASHEW-W320-250G", "8906085110025", "Happilo Whole Cashews (Kaju W320)", "हैपिलो साबुत काजू", "Happilo",
         "masalas_dryfruits", "Masalas & Dry Fruits", "Dry Fruits", "250 g Pouch", 320.0, 1,
         "https://images.unsplash.com/photo-1508061252224-237ff54ed0a2?w=400&q=80", "9 Months",
         "Evenly graded creamy white cashew nuts for snacking and gravies.",
         "स्वादिष्ट और साबुत सफेद काजू गिरि।",
         275.0, "10 Mins", 258.0, "Tomorrow (Pantry)", 262.0, "Same Day"),

        # 9. Personal Care & Bath
        ("QC-DETTOL-SOAP-4X75G", "8901396321012", "Dettol Original Germ Protection Bathing Soap", "डेटॉल ओरिजिनल साबुन", "Dettol",
         "personal_care", "Personal Care & Bath", "Soaps", "4x75 g (Pack of 4)", 140.0, 1,
         "https://images.unsplash.com/photo-1607006314181-79b8a82cfde8?w=400&q=80", "24 Months",
         "Antiseptic bathing bar proven to defend against 99.9% germs.",
         "कीटाणुओं से 99.9% सुरक्षा देने वाला डेटॉल साबुन।",
         122.0, "10 Mins", 112.0, "Tomorrow (Pantry)", 115.0, "Same Day"),

        ("QC-DOVE-SOAP-3X100G", "8901030441015", "Dove Cream Beauty Bathing Bar", "डव क्रीम ब्यूटी बार", "Dove",
         "personal_care", "Personal Care & Bath", "Soaps", "3x100 g (Pack of 3)", 210.0, 1,
         "https://images.unsplash.com/photo-1607006314181-79b8a82cfde8?w=400&q=80", "24 Months",
         "Formulated with 1/4th moisturizing cream to keep skin soft and smooth.",
         "त्वचा को कोमल बनाने वाला 1/4 मॉइस्चराइजर युक्त डव साबुन।",
         185.0, "10 Mins", 168.0, "Tomorrow (Pantry)", 172.0, "Same Day"),

        ("QC-COLGATE-MAX-150G", "8901314010112", "Colgate MaxFresh Peppermint Gel Toothpaste", "कोलगेट मैक्सफ्रेश टूथपेस्ट", "Colgate",
         "personal_care", "Personal Care & Bath", "Oral Care", "150 g Tube", 120.0, 1,
         "https://images.unsplash.com/photo-1559591937-e111a91e1d2c?w=400&q=80", "24 Months",
         "Power-packed with breath freshening crystals for icy cool confidence.",
         "पिपरमिंट और कूलिंग क्रिस्टल्स युक्त टूथपेस्ट।",
         102.0, "10 Mins", 94.0, "Tomorrow (Pantry)", 96.0, "Same Day"),

        ("QC-HEAD-SHOULDERS-180ML", "4902430100018", "Head & Shoulders Anti-Dandruff Cool Menthol Shampoo", "हेड एंड शोल्डर्स शैम्पू", "Head & Shoulders",
         "personal_care", "Personal Care & Bath", "Hair Care", "180 ml Bottle", 180.0, 1,
         "https://images.unsplash.com/photo-1535585209827-a15fcdbc4c2d?w=400&q=80", "24 Months",
         "Clinically tested formula clears dandruff flakes while cooling scalp.",
         "रूसी मिटाने और ठंडक देने वाला मेंथॉल शैम्पू।",
         158.0, "10 Mins", 142.0, "Tomorrow (Pantry)", 148.0, "Same Day"),

        # 10. Cleaning & Household
        ("QC-VIM-GEL-500ML", "8901030411018", "Vim Lemon Dishwash Liquid Gel", "विम लेमन डिशवॉश जेल", "Vim",
         "cleaning_home", "Cleaning & Household", "Dishwash", "500 ml Bottle", 125.0, 1,
         "https://images.unsplash.com/photo-1585832770485-e68a5dbfad52?w=400&q=80", "24 Months",
         "Cleans sink-full of dishes with 1 spoonful gel leaving lemon fresh fragrance.",
         "100 नींबू की शक्ति वाला बर्तनों की चिकनाई साफ करने का जेल।",
         110.0, "10 Mins", 102.0, "Tomorrow (Pantry)", 105.0, "Same Day"),

        ("QC-SURF-EXCEL-1KG", "8901030421017", "Surf Excel Easy Wash Detergent Powder", "सर्फ एक्सेल इजी वॉश पाउडर", "Surf Excel",
         "cleaning_home", "Cleaning & Household", "Laundry", "1 kg Bag", 145.0, 1,
         "https://images.unsplash.com/photo-1582735689369-4fe89db7114c?w=400&q=80", "24 Months",
         "Dissolves rapidly in water to target and dislodge tough collar stains.",
         "जिद्दी दाग मिटाने वाला सर्फ एक्सेल वॉशिंग पाउडर।",
         130.0, "10 Mins", 119.0, "Tomorrow (Pantry)", 124.0, "Same Day"),

        ("QC-HARPIC-POWER-1L", "8901396111019", "Harpic Power Plus Disinfectant Toilet Cleaner", "हार्पिक टॉयलेट क्लीनर", "Harpic",
         "cleaning_home", "Cleaning & Household", "Toilet Cleaners", "1 L Bottle", 215.0, 1,
         "https://images.unsplash.com/photo-1585832770485-e68a5dbfad52?w=400&q=80", "24 Months",
         "Kills 99.9% germs and eliminates tough limescale and yellow stains.",
         "कीटाणु और जिद्दी दाग मिटाने वाला हार्पिक क्लीनर।",
         188.0, "10 Mins", 172.0, "Tomorrow (Pantry)", 175.0, "Same Day"),

        ("QC-COLIN-GLASS-500ML", "8901396211016", "Colin Glass and Surface Cleaner Spray", "कोलिन ग्लास क्लीनर स्प्रे", "Colin",
         "cleaning_home", "Cleaning & Household", "Surface Cleaners", "500 ml Trigger Bottle", 115.0, 1,
         "https://images.unsplash.com/photo-1585832770485-e68a5dbfad52?w=400&q=80", "24 Months",
         "Streak-free shine formula for mirrors, glass windows and car windshields.",
         "कांच और शीशे चमकाने वाला कोलिन स्प्रे।",
         102.0, "10 Mins", 92.0, "Tomorrow (Pantry)", 95.0, "Same Day")
    ]

    for item in raw_catalog:
        (sku, ean, title_en, title_hi, brand, cat_id, cat_name, subcat, pack_size, mrp, is_veg,
         img_url, shelf_life, desc_en, desc_hi, b_price, b_sla, a_price, a_sla, j_price, j_sla) = item

        b_disc, a_disc, j_disc, best_p, best_plat, max_sav = compute_comparisons(mrp, b_price, a_price, j_price)

        cur.execute("""
        INSERT INTO master_products (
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

    # Also sync into products table so standard store search and catalog show all items!
    for item in raw_catalog:
        (sku, ean, title_en, title_hi, brand, cat_id, cat_name, subcat, pack_size, mrp, is_veg,
         img_url, shelf_life, desc_en, desc_hi, b_price, b_sla, a_price, a_sla, j_price, j_sla) = item
        
        disc_pct = int(round(((mrp - b_price) / mrp) * 100))
        cur.execute("""
        INSERT OR REPLACE INTO products (
            id, category_id, title_en, title_hi, pack_size, mrp, price, discount_percent,
            is_veg, image_url, badge, stock, description_en, description_hi
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sku, cat_id, title_en, title_hi, pack_size, mrp, b_price, disc_pct,
            is_veg, img_url, "10 MINS", 150, desc_en, desc_hi
        ))

    conn.commit()

    # Export to JSON and CSV
    cur.execute("SELECT * FROM master_products ORDER BY category_id, brand")
    rows = cur.fetchall()
    col_names = [d[0] for d in cur.description]
    catalog_list = [dict(zip(col_names, row)) for row in rows]

    os.makedirs(os.path.dirname(JSON_EXPORT_PATH), exist_ok=True)
    with open(JSON_EXPORT_PATH, "w", encoding="utf-8") as f:
        json.dump({"total_skus": len(catalog_list), "updated_at": now_iso, "products": catalog_list}, f, indent=2, ensure_ascii=False)

    with open(CSV_EXPORT_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=col_names)
        writer.writeheader()
        writer.writerows(catalog_list)

    conn.close()
    print(f"[+] Full Master Product Catalog built: {len(catalog_list)} SKUs.")
    print(f"[+] JSON: {JSON_EXPORT_PATH}")
    print(f"[+] CSV: {CSV_EXPORT_PATH}")

if __name__ == "__main__":
    build_full_catalog()
