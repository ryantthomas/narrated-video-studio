"""Deterministic messy-but-realistic OLTP source for an online coffee retailer.
Writes src_* tables into demo.duckdb. Same seed -> same data -> same on-screen numbers.

Hand-placed teaching cases (everything else is random):
- Customer A (customer 1001) is in Austin, relocates to Denver on 2026-04-01 (SCD demo).
- Customer A buys product 101 on 2 order lines and returns it 3 times (fact-to-fact fan-out demo).
- ~10% of orders are guest checkouts with NULL customer_id (null-FK demo).
"""
import calendar, datetime as dt, math, pathlib, random, sys
import duckdb

D = dt.date
R = random.Random(42)
db = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).with_name("demo.duckdb"))
db.unlink(missing_ok=True)
con = duckdb.connect(str(db))

def table(name, cols, rows):
    con.execute(f"CREATE TABLE {name} ({cols})")
    if rows: con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(rows[0]))})", rows)

# --- geography (normalized, 4 levels deep) ---
table("src_regions", "region_id INT, region_name TEXT", [(1, "West"), (2, "Central"), (3, "East")])
table("src_states", "state_id INT, state_code TEXT, region_id INT", [(1, "WA", 1), (2, "CO", 1), (3, "TX", 2), (4, "IL", 2), (5, "NY", 3)])
cities = [(1, "Seattle", 1), (2, "Denver", 2), (3, "Austin", 3), (4, "Dallas", 3), (5, "Chicago", 4), (6, "New York", 5)]
table("src_cities", "city_id INT, city_name TEXT, state_id INT", cities)
table("src_stores", "store_id INT, store_name TEXT, city_id INT",
      [(1, "Seattle Roastery", 1), (2, "Denver Roastery", 2), (3, "Austin Roastery", 3), (4, "Chicago Roastery", 5)])

# --- products (normalized, 3 levels) ---
table("src_categories", "category_id INT, category_name TEXT", [(1, "Coffee"), (2, "Equipment"), (3, "Merch")])
table("src_subcategories", "subcategory_id INT, subcategory_name TEXT, category_id INT",
      [(1, "Whole Bean", 1), (2, "Ground", 1), (3, "Brewers", 2), (4, "Grinders", 2), (5, "Apparel", 3), (6, "Mugs", 3)])
products = [  # product_id, sku, name, subcategory_id, list_price
    (101, "WB-ETH-12", "Ethiopia Yirgacheffe 12oz", 1, 19.00), (102, "WB-COL-12", "Colombia Huila 12oz", 1, 17.00),
    (103, "GR-HSE-12", "House Blend Ground 12oz", 2, 14.00), (104, "GR-DEC-12", "Decaf Ground 12oz", 2, 15.00),
    (105, "BR-PRS-01", "French Press", 3, 39.00), (106, "BR-POV-01", "Pour-Over Kit", 3, 32.00),
    (107, "GD-BUR-01", "Burr Grinder", 4, 129.00), (108, "GD-HND-01", "Hand Grinder", 4, 59.00),
    (109, "AP-TEE-01", "Roastery Tee", 5, 25.00), (110, "AP-HAT-01", "Roastery Cap", 5, 22.00),
    (111, "MG-CER-01", "Ceramic Mug", 6, 16.00), (112, "MG-TRV-01", "Travel Mug", 6, 28.00)]
table("src_products", "product_id INT, sku TEXT, product_name TEXT, subcategory_id INT, list_price DECIMAL(10,2)", products)
price = {p[0]: p[4] for p in products}

# --- customers: current-state table + change history (CDC log) ---
first = ["Ava", "Liam", "Noah", "Emma", "Olivia", "Ethan", "Sofia", "Lucas", "Mia", "Leo", "Zoe", "Owen", "Isla", "Eli", "Nora", "Kai", "Ruby", "Jack", "Ivy", "Theo"]
last = ["Patel", "Garcia", "Kim", "Nguyen", "Smith", "Lopez", "Okafor", "Rossi", "Haddad", "Novak", "Silva", "Brooks"]
start = D(2025, 1, 1)
def label(i):  # 0 -> A, 25 -> Z, 26 -> AA ... (generic, professional account labels; always unique)
    return chr(65 + i) if i < 26 else chr(64 + i // 26) + chr(65 + i % 26)
cust = {1001: ["Customer A", 3, "R"]}  # Austin, Retail
for i in range(1002, 1041):
    _ = (R.choice(first), R.choice(last)); cust[i] = [f"Customer {label(i - 1001)}", R.randint(1, 6), R.choice("RRRW")]
history = [(cid, c[1], c[2], start) for cid, c in cust.items()]
history.append((1001, 2, "R", D(2026, 4, 1)))  # Customer A relocates Austin -> Denver
for cid in R.sample(range(1002, 1041), 3):    # a few other realistic changes
    history.append((cid, R.choice([x for x in range(1, 7) if x != cust[cid][1]]), cust[cid][2], D(2026, R.randint(2, 5), R.randint(1, 28))))
cur = {}
for cid, city, seg, frm in sorted(history, key=lambda h: h[3]): cur[cid] = (city, seg)
table("src_customers", "customer_id INT, customer_name TEXT, email TEXT, city_id INT, segment_code TEXT",
      [(cid, c[0], c[0].lower().replace(" ", ".") + f"{cid}@example.com", cur[cid][0], cur[cid][1]) for cid, c in cust.items()])
table("src_customer_history", "customer_id INT, city_id INT, segment_code TEXT, valid_from DATE", history)

# --- orders, lines, returns ---
orders, lines, returns = [], [], []
def add_order(oid, cid, store, day, items, pay=None, gift=None, coupon=None):
    ts = dt.datetime.combine(day, dt.time(R.randint(7, 20), R.randint(0, 59)))
    ship = ts + dt.timedelta(days=R.randint(1, 3), hours=R.randint(0, 8))
    deliv = ship + dt.timedelta(days=R.randint(2, 5))
    pay = pay or R.choice(["CC", "CC", "CC", "CA", "GC"])
    # business rule: coupons can't be combined with gift-card payment
    coupon = coupon if coupon is not None else (pay != "GC" and R.random() < 0.25)
    orders.append((f"SO-{oid}", cid, store, ts, ship, deliv,
                   pay, gift or ("Y" if R.random() < 0.1 else "N"), "FIVEOFF" if coupon else None))
    for n, (pid, qty) in enumerate(items, 1):
        # "$5 off your order", applied to the first line
        disc = min(5.00, qty * price[pid]) if (coupon and n == 1) else 0.00
        lines.append((f"SO-{oid}", n, pid, qty, price[pid], disc))

oid, day = 10001, D(2026, 1, 1)
random_customers = list(range(1002, 1041))
while day <= D(2026, 6, 30):
    for _ in range(R.randint(1, 6)):
        cid = None if R.random() < 0.10 else R.choice(random_customers)
        items = [(R.choice([p[0] for p in products[1:]]), R.randint(1, 3)) for _ in range(R.randint(1, 4))]
        add_order(oid, cid, R.randint(1, 4), day, items); oid += 1
    day += dt.timedelta(days=1)

# Customer A's hand-placed orders (only A buys product 101, so the fan-out case is isolated)
for d_, items in [(D(2026, 2, 10), [(101, 3), (111, 1)]), (D(2026, 3, 15), [(101, 3)]),
                  (D(2026, 1, 20), [(105, 1)]), (D(2026, 5, 5), [(112, 2)])]:
    add_order(oid, 1001, 3, d_, items, pay="CC", gift="N", coupon=False); oid += 1
a_101 = [(o, n) for (o, n, pid, *_ ) in lines if pid == 101]
for (o, n), rd in zip([a_101[0], a_101[0], a_101[1]], [D(2026, 2, 20), D(2026, 3, 1), D(2026, 3, 25)]):
    returns.append((f"RT-{len(returns)+1:05d}", o, n, rd, 1, price[101]))

# random returns (~4% of other lines), never more than purchased
for (o, n, pid, qty, up, disc) in lines:
    if pid != 101 and R.random() < 0.04:
        rq = R.randint(1, qty)
        odate = next(x[3] for x in orders if x[0] == o).date()
        returns.append((f"RT-{len(returns)+1:05d}", o, n, odate + dt.timedelta(days=R.randint(3, 20)), rq, round((up - disc / qty) * rq, 2)))

# The demo world is "as of" 2026-06-30: nothing may be dated after the load.
AS_OF = D(2026, 6, 30)
returns = [r for r in returns if r[3] <= AS_OF]
table("src_orders", "order_number TEXT, customer_id INT, store_id INT, ordered_at TIMESTAMP, shipped_at TIMESTAMP, delivered_at TIMESTAMP, payment_type_code TEXT, is_gift CHAR(1), coupon_code TEXT", orders)
table("src_order_lines", "order_number TEXT, line_number INT, product_id INT, quantity INT, unit_price DECIMAL(10,2), discount_amount DECIMAL(10,2)", lines)
table("src_returns", "return_number TEXT, order_number TEXT, line_number INT, return_date DATE, return_quantity INT, refund_amount DECIMAL(10,2)", returns)

# --- loyalty points ledger (source of the semi-additive balance) ---
ledger = []
for (o, cid, *_rest) in orders:
    if cid is None: continue
    net = sum(q * up - d for (oo, n, p, q, up, d) in lines if oo == o)
    ledger.append((cid, _rest[1].date(), math.floor(net), "earn"))
bal = {}
for row in sorted(ledger, key=lambda r: r[1]):
    bal[row[0]] = bal.get(row[0], 0) + row[2]
for cid in sorted(bal):
    if bal[cid] > 150 and cid != 1001:
        ledger.append((cid, D(2026, R.randint(4, 6), R.randint(1, 28)), -100, "redeem"))
table("src_loyalty_ledger", "customer_id INT, txn_date DATE, points INT, txn_type TEXT", ledger)

# --- promotions (for the factless coverage demo) ---
table("src_promotions", "promotion_id INT, promotion_name TEXT, product_id INT, start_date DATE, end_date DATE", [
    (1, "Spring Espresso Week", 102, D(2026, 3, 9), D(2026, 3, 15)),
    (2, "Grinder Days", 107, D(2026, 4, 6), D(2026, 4, 19)),
    (3, "Grinder Days", 108, D(2026, 4, 6), D(2026, 4, 19)),
    (4, "Mug Month", 111, D(2026, 5, 1), D(2026, 5, 31))])

# --- company holiday calendar (computed, not hand-typed) ---
def nth_weekday(y, m, wd, n):  # n=-1 -> last
    days = [d for d in calendar.Calendar().itermonthdates(y, m) if d.month == m and d.weekday() == wd]
    return days[n if n < 0 else n - 1]
y = 2026
table("src_holidays", "holiday_date DATE, holiday_name TEXT", [
    (D(y, 1, 1), "New Year's Day"), (nth_weekday(y, 1, 0, 3), "Martin Luther King Jr. Day"),
    (nth_weekday(y, 2, 0, 3), "Presidents' Day"), (nth_weekday(y, 5, 0, -1), "Memorial Day"),
    (D(y, 6, 19), "Juneteenth"), (D(y, 7, 4), "Independence Day"), (nth_weekday(y, 9, 0, 1), "Labor Day"),
    (nth_weekday(y, 11, 3, 4), "Thanksgiving"), (D(y, 12, 25), "Christmas Day")])

con.close()
print(f"source: {len(orders)} orders, {len(lines)} lines, {len(returns)} returns, {len(cust)} customers -> {db}")
