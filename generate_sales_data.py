import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# -------------------- Configuration --------------------
NUM_ROWS = 1000
OUTPUT_FILE = "sales_data.csv"
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# -------------------- Algerian First Names (Latin script) --------------------
FIRST_NAMES = [
    "Mohamed", "Ahmed", "Ali", "Hassan", "Hussein", "Abdallah", "Abderrahmane",
    "Abdelkrim", "Fatima", "Zahra", "Samia", "Nadia", "Leila", "Saad", "Nour",
    "Jamila", "Youssef", "Ibrahim", "Ismail", "Moussa", "Issa", "Saleh",
    "Rachid", "Rabah", "Khalid", "Said", "Omar", "Hamza", "Bilal", "Anis",
    "Ilyas", "Malek", "Maryam", "Assia", "Naima", "Hanane", "Chaima",
    "Hind", "Aicha", "Sarah", "Yacine", "Amine", "Nabil", "Mourad",
    "Djamal", "Farid", "Karim", "Mahdi", "Younes", "Sofiane"
]

# -------------------- Algerian Last Names (Latin script) --------------------
LAST_NAMES = [
    "Benali", "Benomar", "Bensalem", "Benkhalifa", "Benyahia", "Benissa",
    "Bouzid", "Boualem", "Bouhenak", "Bouchama", "Bouhlia", "Bouabdallah",
    "Abdelaloui", "Belkacem", "Hanachi", "Zitouni", "Mechaci", "Mimouni",
    "Kherfi", "Zermani", "Chaouch", "Allouche", "Mazari", "Hamla", "Lamouri",
    "Kadi", "Madi", "Bedoui", "Sahraoui", "Djebli", "Boujemaa", "Taleb",
    "Hanifi", "Abidi", "Belkebir", "Bennesser", "Bensassi", "Bencharifa"
]

# -------------------- Product Catalogue --------------------
PRODUCTS = {
    "Laptop": {"ref": "LT", "base_price": 800.00},
    "Desktop PC": {"ref": "PC", "base_price": 600.00},
    "Monitor 24\"": {"ref": "MN24", "base_price": 150.00},
    "Monitor 27\"": {"ref": "MN27", "base_price": 250.00},
    "Keyboard (Mechanical)": {"ref": "KB-M", "base_price": 80.00},
    "Keyboard (Standard)": {"ref": "KB-S", "base_price": 25.00},
    "Mouse (Gaming)": {"ref": "MS-G", "base_price": 60.00},
    "Mouse (Standard)": {"ref": "MS-S", "base_price": 15.00},
    "External Hard Drive 1TB": {"ref": "HD-1T", "base_price": 120.00},
    "External Hard Drive 2TB": {"ref": "HD-2T", "base_price": 180.00},
    "SSD 512GB": {"ref": "SSD-512", "base_price": 90.00},
    "SSD 1TB": {"ref": "SSD-1T", "base_price": 150.00},
    "RAM 8GB DDR4": {"ref": "RAM-8D4", "base_price": 40.00},
    "RAM 16GB DDR4": {"ref": "RAM-16D4", "base_price": 70.00},
    "RAM 32GB DDR5": {"ref": "RAM-32D5", "base_price": 130.00},
    "Graphics Card RTX 3060": {"ref": "GPU-3060", "base_price": 350.00},
    "Graphics Card RTX 4060": {"ref": "GPU-4060", "base_price": 450.00},
    "Graphics Card RTX 4070": {"ref": "GPU-4070", "base_price": 600.00},
    "Power Supply 650W": {"ref": "PSU-650", "base_price": 80.00},
    "Power Supply 850W": {"ref": "PSU-850", "base_price": 120.00},
    "Motherboard ATX": {"ref": "MB-ATX", "base_price": 150.00},
    "Motherboard Mini-ITX": {"ref": "MB-MITX", "base_price": 120.00},
    "Printer Laser": {"ref": "PR-L", "base_price": 200.00},
    "Printer Inkjet": {"ref": "PR-I", "base_price": 100.00},
    "Webcam HD": {"ref": "WC-HD", "base_price": 50.00},
    "Webcam 4K": {"ref": "WC-4K", "base_price": 100.00},
    "USB-C Hub": {"ref": "USB-HUB", "base_price": 40.00},
    "External DVD Drive": {"ref": "DVD-EXT", "base_price": 30.00},
}

product_names = list(PRODUCTS.keys())

# -------------------- Algerian Wilayas (unchanged) --------------------
WILAYAS = [
    "Adrar", "Chlef", "Laghouat", "Oum El Bouaghi", "Batna", "Béjaïa", "Biskra",
    "Béchar", "Blida", "Bouira", "Tamanrasset", "Tébessa", "Tlemcen", "Tiaret",
    "Tizi Ouzou", "Alger", "Djelfa", "Jijel", "Sétif", "Saïda", "Skikda",
    "Sidi Bel Abbès", "Annaba", "Guelma", "Constantine", "Médéa", "Mostaganem",
    "M'Sila", "Mascara", "Ouargla", "Oran", "El Bayadh", "Illizi", "Bordj Bou Arréridj",
    "Boumerdès", "El Tarf", "Tindouf", "Tissemsilt", "El Oued", "Khenchela",
    "Souk Ahras", "Tipaza", "Mila", "Aïn Defla", "Naâma", "Aïn Témouchent",
    "Ghardaïa", "Relizane", "Timimoun", "Bordj Badji Mokhtar", "Ouled Djellal",
    "Béni Abbès", "In Salah", "In Guezzam", "Touggourt", "Djanet", "El M'Ghair",
    "El Meniaa"
]

# -------------------- Helper Functions --------------------
def generate_order_id(idx):
    return f"ORD-{idx:04d}"

def generate_order_date():
    start = datetime(2024, 1, 1)
    end = datetime(2025, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)

def get_product_details(product_name):
    info = PRODUCTS[product_name]
    return info["ref"], info["base_price"]

def generate_reference(product_ref):
    # Simple random alphanumeric suffix
    suffix = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=8))
    return f"{product_ref}-{suffix}"

# -------------------- Generate Data --------------------
data = []
for i in range(1, NUM_ROWS + 1):
    order_id = generate_order_id(i)
    order_date = generate_order_date().strftime("%Y-%m-%d")
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    product = random.choice(product_names)
    product_ref, base_price = get_product_details(product)
    product_ref_full = generate_reference(product_ref)
    quantity = random.randint(1, 5)
    unit_price = round(base_price * random.uniform(0.9, 1.1), 2)
    total = round(quantity * unit_price, 2)

    status = random.choices(
        ['Delivered', 'Shipped', 'Processing', 'Cancelled'],
        weights=[0.6, 0.2, 0.15, 0.05]
    )[0]

    payment = random.choice(['Credit Card', 'PayPal', 'Bank Transfer', 'Cash'])
    wilaya = random.choice(WILAYAS)

    data.append([
        order_id, order_date, first_name, last_name, product,
        product_ref_full, quantity, unit_price, total,
        status, payment, wilaya
    ])

# -------------------- Create DataFrame & Save --------------------
columns = [
    "Order ID", "Order Date", "First Name", "Last Name",
    "Product Name", "Product Reference", "Quantity",
    "Unit Price ($)", "Total ($)", "Order Status",
    "Payment Method", "Wilaya"
]

df = pd.DataFrame(data, columns=columns)
df.to_csv(OUTPUT_FILE, index=False)

print(f"✅ {OUTPUT_FILE} generated successfully!")