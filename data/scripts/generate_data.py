import os
import random
from datetime import datetime, timedelta
from fpdf import FPDF

# --- CONFIGURATION ---
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)
BASE_B2C_BILLS_PER_DAY = 5  # Base rate
OUTPUT_DIR = os.path.join("data", "raw")

os.makedirs(os.path.join(OUTPUT_DIR, "B2B_Distributors"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_DIR, "B2C_Customers"), exist_ok=True)

# --- MUMBAI DISTRIBUTORS ---
distributors = [
    "Surat Silk Mills Ltd.", 
    "Mumbai Wholesale Textiles - Dadar",
    "Gujarat Laces & Threads Co.", 
    "Navi Mumbai Fabric Suppliers",
    "Zaveri Bazaar Textile Traders",
    "Lalbaug Wholesale Fabrics",
    "Thane Silk House",
    "Bandra Fabric Importers"
]

# Fabric products with Mumbai-specific demand patterns
# wedding_factor: Higher = more demand during wedding season
# festival_factor: Higher = more demand during Ganesh/Diwali
# daily_factor: Baseline demand
products = {
    "Georgette Fabric (Meter)": {"cost": 80, "price": 140, "wedding_factor": 3.0, "festival_factor": 2.5},
    "Chiffon Cloth (Meter)": {"cost": 60, "price": 100, "wedding_factor": 2.5, "festival_factor": 2.0},
    "Cotton Lining/Astar (Meter)": {"cost": 25, "price": 40, "wedding_factor": 1.5, "festival_factor": 1.8},
    "Saree Fall (Piece)": {"cost": 15, "price": 30, "wedding_factor": 4.0, "festival_factor": 3.5},
    "Blouse Piece (Cotton)": {"cost": 70, "price": 120, "wedding_factor": 4.5, "festival_factor": 3.0},
    "Premium Lace Border (Meter)": {"cost": 40, "price": 70, "wedding_factor": 5.0, "festival_factor": 4.0},
    "Velvet Fabric (Meter)": {"cost": 200, "price": 350, "wedding_factor": 4.0, "festival_factor": 2.5},
    "Satin Cloth (Meter)": {"cost": 60, "price": 90, "wedding_factor": 3.5, "festival_factor": 2.0},
    "Zari Work Material (Meter)": {"cost": 300, "price": 450, "wedding_factor": 6.0, "festival_factor": 5.0},
    "Net Fabric (Meter)": {"cost": 120, "price": 180, "wedding_factor": 4.5, "festival_factor": 3.0},
    "Embroidery Thread Box": {"cost": 80, "price": 150, "wedding_factor": 2.0, "festival_factor": 2.0},
    "Piping Lace (Roll)": {"cost": 150, "price": 250, "wedding_factor": 3.0, "festival_factor": 2.5},
    "Mirror Work Fabric": {"cost": 180, "price": 280, "wedding_factor": 5.0, "festival_factor": 4.5},  # Popular in Gujarat/Maharashtra
    "Banarasi Silk (Meter)": {"cost": 800, "price": 1200, "wedding_factor": 6.0, "festival_factor": 3.0},
    "Designer Buttons Set": {"cost": 50, "price": 90, "wedding_factor": 2.5, "festival_factor": 2.0}
}

# --- EXACT FESTIVAL DATES FOR 2024 & 2025 (Mumbai/Maharashtra) ---
FESTIVAL_DATES_2024 = {
    "gudi_padwa": [datetime(2024, 4, 9)],           # Maharashtra New Year
    "akshaya_tritiya": [datetime(2024, 5, 10)],     # Auspicious for gold/clothes
    "holi": [datetime(2024, 3, 25)],                # Festival of colors
    "raksha_bandhan": [datetime(2024, 8, 19)],      # Rakhi
    "ganesh_chaturthi_start": datetime(2024, 9, 7), # 10-day festival
    "ganesh_visarjan": datetime(2024, 9, 17),       # Immersion day - PEAK
    "navratri_start": datetime(2024, 10, 3),        # 9 days
    "dussehra": datetime(2024, 10, 12),             # Vijayadashami
    "dhanteras": datetime(2024, 10, 29),            # Shopping for gold/clothes
    "diwali": datetime(2024, 11, 1),                # Main Diwali day
    "bhai_dooj": datetime(2024, 11, 3),             # Sibling festival
}

FESTIVAL_DATES_2025 = {
    "gudi_padwa": [datetime(2025, 3, 30)],
    "akshaya_tritiya": [datetime(2025, 4, 30)],
    "holi": [datetime(2025, 3, 14)],
    "raksha_bandhan": [datetime(2025, 8, 9)],
    "ganesh_chaturthi_start": datetime(2025, 8, 27),
    "ganesh_visarjan": datetime(2025, 9, 6),
    "navratri_start": datetime(2025, 9, 22),
    "dussehra": datetime(2025, 10, 2),
    "dhanteras": datetime(2025, 10, 18),
    "diwali": datetime(2025, 10, 21),
    "bhai_dooj": datetime(2025, 10, 23),
}

# --- MUMBAI-SPECIFIC SEASONALITY ---
# Ganesh Chaturthi is THE biggest festival for Mumbai fabric shops
# People buy new clothes for all 10 days + immersion day

def get_mumbai_seasonality(date):
    """
    Returns (daily_multiplier, is_festival_period, festival_name, is_wedding_season)
    for Mumbai fabric shop context
    """
    year = date.year
    month = date.month
    day = date.day
    
    # Select correct year festival dates
    festivals = FESTIVAL_DATES_2024 if year == 2024 else FESTIVAL_DATES_2025
    
    # Check specific festival dates and surrounding periods
    
    # GANESH CHATURTHI (Biggest Mumbai festival) - 10 days + prep week
    ganesh_start = festivals["ganesh_chaturthi_start"]
    ganesh_end = festivals["ganesh_visarjan"]
    prep_start = ganesh_start - timedelta(days=7)  # 1 week prep shopping
    
    if prep_start <= date <= ganesh_end:
        days_to_start = (date - ganesh_start).days
        days_to_visarjan = (ganesh_end - date).days
        
        if days_to_start < 0:  # Prep week
            return (2.0, True, "Ganesh Prep", False)
        elif days_to_start == 0:  # Day 1
            return (3.5, True, "Ganesh Day 1", False)
        elif days_to_visarjan == 0:  # Visarjan day - PEAK
            return (4.0, True, "Ganesh Visarjan", False)
        elif 0 < days_to_start < 5:  # First half
            return (3.0, True, "Ganesh Festival", False)
        else:  # Second half
            return (2.5, True, "Ganesh Festival", False)
    
    # DIWALI PERIOD (Oct-Nov) - Major shopping season
    dhanteras = festivals["dhanteras"]
    diwali = festivals["diwali"]
    diwali_prep_start = dhanteras - timedelta(days=10)  # 10 days before Dhanteras
    
    if diwali_prep_start <= date <= festivals["bhai_dooj"]:
        if date == dhanteras:
            return (3.5, True, "Dhanteras", False)
        elif date == diwali:
            return (4.0, True, "Diwali", False)
        elif diwali_prep_start <= date < dhanteras:
            return (2.5, True, "Diwali Prep", False)
        else:
            return (2.0, True, "Diwali Week", False)
    
    # NAVRATRI (9 days of dancing = new outfits needed)
    navratri_start = festivals["navratri_start"]
    navratri_end = navratri_start + timedelta(days=8)
    if navratri_start <= date <= navratri_end:
        return (2.5, True, "Navratri", False)
    
    # WEDDING SEASON (Nov-Feb in Mumbai)
    if month in [11, 12, 1, 2]:
        # Peak wedding activity
        if month == 12:  # December - highest
            return (2.0, False, "Wedding Season", True)
        elif month == 11 and day > 15:  # Post-Diwali weddings
            return (2.2, False, "Wedding Season", True)
        else:
            return (1.8, False, "Wedding Season", True)
    
    # GUDI PADWA (Maharashtra New Year - new clothes tradition)
    gudi_padwa = festivals["gudi_padwa"][0]
    if gudi_padwa - timedelta(days=3) <= date <= gudi_padwa + timedelta(days=1):
        if date == gudi_padwa:
            return (2.5, True, "Gudi Padwa", False)
        return (1.8, True, "Gudi Padwa Prep", False)
    
    # HOLI (Colors festival - white clothes needed)
    holi = festivals["holi"][0]
    if holi - timedelta(days=2) <= date <= holi + timedelta(days=1):
        return (1.8, True, "Holi", False)
    
    # RAKSHA BANDHAN
    rakhi = festivals["raksha_bandhan"][0]
    if rakhi - timedelta(days=2) <= date <= rakhi:
        return (1.6, True, "Raksha Bandhan", False)
    
    # AKSHAYA TRITIYA (Auspicious day for purchases)
    akshaya = festivals["akshaya_tritiya"][0]
    if akshaya - timedelta(days=1) <= date <= akshaya:
        return (1.5, True, "Akshaya Tritiya", False)
    
    # MONSOON SLOW PERIOD (June-September, except Ganesh)
    if month in [6, 7]:
        return (0.5, False, "Monsoon Slow", False)
    if month == 8:
        # Pre-Ganesh slow, then picks up
        if date < festivals["ganesh_chaturthi_start"] - timedelta(days=7):
            return (0.6, False, "Pre-Ganesh Slow", False)
    
    # SUMMER (April-May - hot, less shopping)
    if month in [4, 5]:
        return (0.8, False, "Summer", False)
    
    # Regular months
    return (1.0, False, "Regular", False)

def get_b2b_pattern(date):
    """
    B2B distributors stock up BEFORE retail peaks
    Returns: (should_order, num_invoices, quantity_multiplier)
    """
    year = date.year
    month = date.month
    day = date.day
    
    festivals = FESTIVAL_DATES_2024 if year == 2024 else FESTIVAL_DATES_2025
    ganesh_start = festivals["ganesh_chaturthi_start"]
    diwali = festivals["diwali"]
    
    # Heavy stocking before Ganesh (July-Aug)
    if ganesh_start - timedelta(days=45) <= date <= ganesh_start - timedelta(days=7):
        if date.weekday() == 0:  # Monday deliveries
            return (True, random.randint(2, 4), 2.5)  # Multiple distributors, high qty
    
    # Regular Ganesh period replenishment
    if ganesh_start - timedelta(days=7) <= date <= festivals["ganesh_visarjan"]:
        if day in [1, 8, 15, 22]:
            return (True, 1, 1.5)
    
    # Diwali stocking (Sept-Oct)
    if diwali - timedelta(days=60) <= date <= diwali - timedelta(days=10):
        if date.weekday() in [0, 3]:  # Mon/Thu deliveries
            return (True, random.randint(2, 3), 2.0)
    
    # Wedding season stocking (Oct-Jan)
    if month in [10, 11, 12, 1]:
        if day in [1, 10, 20]:
            return (True, 1, 1.8 if month in [11, 12] else 1.3)
    
    # Regular months - bi-weekly
    if day in [5, 20]:
        return (True, 1, 1.0)
    
    return (False, 0, 1.0)

class InvoicePDF(FPDF):
    def header(self):
        pass

def draw_table_row(pdf, col1, col2, col3, col4, is_header=False):
    if is_header:
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(50, 80, 140)
        pdf.set_text_color(255, 255, 255)
    else:
        pdf.set_font("Arial", '', 10)
        pdf.set_fill_color(240, 240, 240) if pdf.get_y() % 20 > 10 else pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(0, 0, 0)
    
    pdf.cell(80, 8, col1, border=1, fill=True)
    pdf.cell(30, 8, col2, border=1, align='C', fill=True)
    pdf.cell(40, 8, col3, border=1, align='R', fill=True)
    pdf.cell(40, 8, col4, border=1, align='R', fill=True)
    pdf.ln()

def generate_b2b_invoice(date, invoice_num, qty_multiplier=1.0):
    distributor = random.choice(distributors)
    pdf = InvoicePDF()
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 20)
    pdf.set_text_color(50, 80, 140)
    pdf.cell(100, 10, distributor, ln=0)
    pdf.set_font("Arial", 'B', 24)
    pdf.set_text_color(150, 170, 210)
    pdf.cell(90, 10, "TAX INVOICE", ln=1, align='R')
    
    # Meta
    pdf.set_font("Arial", '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(100, 6, "Wholesale Market, Mumbai", ln=0)
    pdf.cell(90, 6, f"DATE: {date.strftime('%Y-%m-%d')}", ln=1, align='R')
    pdf.cell(100, 6, "GST: 27AABCU9603R1ZX", ln=0)
    pdf.cell(90, 6, f"INVOICE #: B2B-{invoice_num}", ln=1, align='R')
    pdf.ln(10)
    
    # Bill To
    pdf.set_fill_color(50, 80, 140)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(80, 6, " BILL TO", fill=True, ln=1)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", '', 10)
    pdf.cell(80, 5, "Tiara Matching Center", ln=1)
    pdf.cell(80, 5, "Shop #5, Navi Mumbai, Maharashtra", ln=1)
    pdf.cell(80, 5, "GST: 27AABCT1234R1Z5", ln=1)
    pdf.ln(10)
    
    # Table Header
    draw_table_row(pdf, "DESCRIPTION", "QTY", "UNIT COST", "AMOUNT", is_header=True)
    
    # Determine season for product selection
    mult, is_fest, fest_name, is_wedding = get_mumbai_seasonality(date)
    
    subtotal = 0
    num_items = random.randint(4, 8)
    
    # Weight products by season
    if is_fest and "Ganesh" in fest_name:
        weights = [products[p]["festival_factor"] for p in products]
    elif is_wedding:
        weights = [products[p]["wedding_factor"] for p in products]
    else:
        weights = None
    
    if weights:
        selected_items = random.choices(list(products.keys()), weights=weights, k=num_items)
    else:
        selected_items = random.sample(list(products.keys()), num_items)
    
    for item in selected_items:
        # B2B quantities with seasonal multiplier
        base_qty = random.randint(40, 150)
        qty = int(base_qty * qty_multiplier)
        
        cost = products[item]["cost"]
        amount = qty * cost
        subtotal += amount
        draw_table_row(pdf, item, str(qty), f"Rs. {cost:.2f}", f"Rs. {amount:.2f}")
    
    # Totals with GST
    pdf.ln(5)
    cgst = subtotal * 0.025  # 2.5% CGST
    sgst = subtotal * 0.025  # 2.5% SGST (Maharashtra)
    total = subtotal + cgst + sgst
    
    pdf.set_x(120)
    pdf.cell(30, 8, "Subtotal", border=1)
    pdf.cell(40, 8, f"Rs. {subtotal:.2f}", border=1, align='R', ln=1)
    pdf.set_x(120)
    pdf.cell(30, 8, "CGST (2.5%)", border=1)
    pdf.cell(40, 8, f"Rs. {cgst:.2f}", border=1, align='R', ln=1)
    pdf.set_x(120)
    pdf.cell(30, 8, "SGST (2.5%)", border=1)
    pdf.cell(40, 8, f"Rs. {sgst:.2f}", border=1, align='R', ln=1)
    pdf.set_x(120)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(30, 10, "TOTAL", border=1, fill=True)
    pdf.cell(40, 10, f"Rs. {total:.2f}", border=1, align='R', ln=1)
    
    # Filename with season tag
    mult, is_fest, fest_name, is_wedding = get_mumbai_seasonality(date)
    season_tag = ""
    if is_fest:
        season_tag = f"_{fest_name.replace(' ', '_')}"
    elif is_wedding:
        season_tag = "_Wedding"
    
    filepath = os.path.join(OUTPUT_DIR, "B2B_Distributors", 
                           f"INV_{date.strftime('%Y%m%d')}{season_tag}_{invoice_num}.pdf")
    pdf.output(filepath)
    return total

def generate_b2c_bill(date, bill_num):
    pdf = InvoicePDF()
    pdf.add_page()
    
    mult, is_fest, fest_name, is_wedding = get_mumbai_seasonality(date)
    
    # Header
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(190, 10, "TIARA MATCHING CENTER", ln=1, align='C')
    pdf.set_font("Arial", '', 10)
    pdf.cell(190, 6, "Fabric & Tailoring Materials - Navi Mumbai", ln=1, align='C')
    pdf.cell(190, 6, "GST: 27AABCT1234R1Z5 | Phone: 022-2774-XXXX", ln=1, align='C')
    pdf.ln(5)
    
    # Meta
    pdf.set_font("Arial", '', 10)
    pdf.cell(100, 6, f"Customer: Walk-in Customer", ln=0)
    pdf.cell(90, 6, f"Date: {date.strftime('%Y-%m-%d %H:%M')}", ln=1, align='R')
    pdf.cell(190, 6, f"Receipt #: B2C-{bill_num}", ln=1, align='R')
    
    if is_fest or is_wedding:
        pdf.set_text_color(200, 0, 0)
        pdf.cell(190, 6, f"** {fest_name} Special **", ln=1, align='C')
        pdf.set_text_color(0, 0, 0)
    
    pdf.ln(5)
    
    # Table Header
    draw_table_row(pdf, "ITEM", "QTY", "RATE", "TOTAL", is_header=True)
    
    # Number of items based on season
    if is_fest and "Ganesh" in fest_name:
        num_items = random.randint(3, 7)  # Festival shoppers buy variety
    elif is_fest and "Diwali" in fest_name:
        num_items = random.randint(4, 8)  # Diwali = heavy shopping
    elif is_wedding:
        num_items = random.randint(3, 6)
    else:
        num_items = random.randint(1, 3)
    
    # Product selection weighted by season
    if is_fest:
        weights = [products[p]["festival_factor"] for p in products]
    elif is_wedding:
        weights = [products[p]["wedding_factor"] for p in products]
    else:
        weights = [1.0] * len(products)
    
    selected_items = random.choices(list(products.keys()), weights=weights, k=num_items)
    
    total_amount = 0
    for item in selected_items:
        # Quantity logic
        if is_fest and "Diwali" in fest_name:
            qty = random.randint(3, 10)  # Bulk buying for family
        elif is_fest and "Ganesh" in fest_name:
            qty = random.randint(2, 8)  # Multiple outfits for 10 days
        elif is_wedding:
            qty = random.randint(2, 6)  # Wedding outfit materials
        else:
            qty = random.randint(1, 3)  # Regular repair work
        
        price = products[item]["price"]
        amount = qty * price
        total_amount += amount
        draw_table_row(pdf, item, str(qty), f"Rs. {price:.2f}", f"Rs. {amount:.2f}")
    
    # Totals
    pdf.ln(2)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(150, 10, "GRAND TOTAL", border=1, align='R')
    pdf.cell(40, 10, f"Rs. {total_amount:.2f}", border=1, align='R', ln=1)
    
    # Footer message based on season
    pdf.ln(10)
    pdf.set_font("Arial", 'I', 10)
    if "Ganesh" in fest_name:
        msg = "Ganpati Bappa Morya! Thank you for shopping at Tiara!"
    elif "Diwali" in fest_name:
        msg = "Happy Diwali! May your celebrations be bright and beautiful!"
    elif "Gudi" in fest_name:
        msg = "Gudi Padwyachya Hardik Shubhechha! (Happy Gudi Padwa!)"
    elif is_wedding:
        msg = "Best wishes for the wedding celebrations!"
    else:
        msg = "Thank you for choosing Tiara Matching Center!"
    pdf.cell(190, 6, msg, align='C')
    
    # Filename
    season_tag = ""
    if is_fest:
        season_tag = f"_{fest_name.replace(' ', '_')}"
    elif is_wedding:
        season_tag = "_Wedding"
    
    filepath = os.path.join(OUTPUT_DIR, "B2C_Customers", 
                           f"BILL_{date.strftime('%Y%m%d')}{season_tag}_{bill_num}.pdf")
    pdf.output(filepath)
    return total_amount

# --- EXECUTION ENGINE ---
print("=" * 70)
print("MUMBAI FABRIC SHOP - SEASONAL DATA GENERATOR")
print("Period: 2024-2025 | Location: Navi Mumbai, Maharashtra")
print("=" * 70)
print("\nFestival Calendar Loaded:")
print("  2024: Ganesh Chaturthi (Sept 7-17), Diwali (Nov 1)")
print("  2025: Ganesh Chaturthi (Aug 27-Sept 6), Diwali (Oct 21)")
print("  Wedding Season: Nov-Feb (Peak: Dec-Jan)")
print("  Gudi Padwa: Maharashtra New Year")
print("-" * 70)

current_date = START_DATE
b2b_counter = 1000
b2c_counter = 50000
total_b2b = 0
total_b2c = 0
total_b2b_revenue = 0
total_b2c_revenue = 0

# Monthly tracking
monthly_stats = {}

while current_date <= END_DATE:
    year_month = current_date.strftime("%Y-%m")
    if year_month not in monthly_stats:
        monthly_stats[year_month] = {"b2c": 0, "b2b": 0, "b2c_rev": 0, "b2b_rev": 0}
    
    # Get seasonality for the day
    mult, is_fest, fest_name, is_wedding = get_mumbai_seasonality(current_date)
    
    # --- B2C CUSTOMER BILLS ---
    # Calculate daily count
    daily_bills = int(BASE_B2C_BILLS_PER_DAY * mult)
    
    # Weekend boost (Sat/Sun more footfall)
    if current_date.weekday() >= 5:
        daily_bills = int(daily_bills * 1.25)
    
    # Ganesh Visarjan and Diwali day - shops open late, heavy rush
    if fest_name in ["Ganesh Visarjan", "Diwali"]:
        daily_bills = int(daily_bills * 1.5)
    
    daily_bills = max(1, daily_bills)
    
    for _ in range(daily_bills):
        # Time distribution based on season
        if is_fest and "Ganesh" in fest_name:
            # Extended hours during Ganesh festival
            hour = random.choice(list(range(9, 22)))
        elif is_fest and "Diwali" in fest_name:
            hour = random.choice(list(range(9, 22)))
        elif current_date.month in [5, 6, 7]:  # Summer/Monsoon - shorter hours
            hour = random.choice(list(range(11, 20)))
        else:
            hour = random.choice(list(range(10, 21)))
        
        transaction_time = current_date + timedelta(hours=hour, minutes=random.randint(0, 59))
        revenue = generate_b2c_bill(transaction_time, b2c_counter)
        b2c_counter += 1
        total_b2c += 1
        total_b2c_revenue += revenue
        monthly_stats[year_month]["b2c"] += 1
        monthly_stats[year_month]["b2c_rev"] += revenue
    
    # --- B2B DISTRIBUTOR INVOICES ---
    should_order, num_invoices, qty_mult = get_b2b_pattern(current_date)
    
    if should_order:
        for _ in range(num_invoices):
            revenue = generate_b2b_invoice(current_date, b2b_counter, qty_mult)
            b2b_counter += 1
            total_b2b += 1
            total_b2b_revenue += revenue
            monthly_stats[year_month]["b2b"] += 1
            monthly_stats[year_month]["b2b_rev"] += revenue
    
    current_date += timedelta(days=1)

# --- FINAL REPORT ---
print("\n" + "=" * 70)
print("GENERATION COMPLETE - MUMBAI SEASONALITY ANALYSIS")
print("=" * 70)
print(f"Total B2B Invoices: {total_b2b:,}")
print(f"Total B2C Bills: {total_b2c:,}")
print(f"Total B2B Revenue: Rs. {total_b2b_revenue:,.2f}")
print(f"Total B2C Revenue: Rs. {total_b2c_revenue:,.2f}")
print(f"Grand Total Revenue: Rs. {(total_b2b_revenue + total_b2c_revenue):,.2f}")

print("\nMonthly Breakdown (showing Mumbai seasonality):")
print("-" * 70)
print(f"{'Month':<10} {'B2C Bills':<12} {'B2C Revenue':<15} {'B2B Inv':<10} {'B2B Revenue':<15} {'Indicator'}")
print("-" * 70)

for ym in sorted(monthly_stats.keys()):
    stats = monthly_stats[ym]
    month_name = datetime.strptime(ym, "%Y-%m").strftime("%b %Y")
    
    # Determine indicator
    year = int(ym[:4])
    month = int(ym[5:7])
    
    festivals = FESTIVAL_DATES_2024 if year == 2024 else FESTIVAL_DATES_2025
    ganesh_month = festivals["ganesh_chaturthi_start"].month
    diwali_month = festivals["diwali"].month
    
    if month == ganesh_month:
        indicator = "GANESH CHATURTHI"
    elif month == diwali_month:
        indicator = "DIWALI PEAK"
    elif month in [11, 12, 1, 2]:
        indicator = "Wedding Season"
    elif month in [6, 7]:
        indicator = "Monsoon Slow"
    elif month == 3 and year == 2024:
        indicator = "Holi"
    elif month == 3 and year == 2025:
        indicator = "Holi+GudiPadwa"
    else:
        indicator = "Regular"
    
    print(f"{month_name:<10} {stats['b2c']:<12} Rs.{stats['b2c_rev']:>12,.0f} {stats['b2b']:<10} Rs.{stats['b2b_rev']:>12,.0f} {indicator}")

print("-" * 70)
print(f"\nFiles saved to: {OUTPUT_DIR}")
print("B2B files tagged with festival names for easy identification")
print("B2C files include seasonal markers")