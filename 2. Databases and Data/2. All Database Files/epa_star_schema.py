import sqlite3

# ==========================================
# CONNECT TO DATABASE
# ==========================================

conn = sqlite3.connect("epa_star_schema.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

# ==========================================
# HELPER FUNCTION - PRINT RESULTS AS TABLE
# ==========================================

def print_table(headers, rows):
    rows = [[str(value) if value is not None else "NULL" for value in row]
            for row in rows]

    widths = [
        max(
            len(str(headers[i])),
            max((len(row[i]) for row in rows), default=0)
        )
        for i in range(len(headers))
    ]

    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"

    print(separator)

    print(
        "| " +
        " | ".join(
            str(headers[i]).ljust(widths[i])
            for i in range(len(headers))
        ) +
        " |"
    )

    print(separator)

    for row in rows:
        print(
            "| " +
            " | ".join(
                row[i].ljust(widths[i])
                for i in range(len(row))
            ) +
            " |"
        )

    print(separator)

print("Connected to epa_star_schema.db")


# ==========================================
# CREATE ITEMS DIMENSION
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,

    item_name TEXT NOT NULL,

    item_color TEXT NOT NULL
        CHECK (
            item_color IN (
                'blue',
                'brown',
                'yellow',
                'red'
            )
        )
);
""")

print("Created items table.")

# ==========================================
# CREATE WAREHOUSE DIMENSION
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS warehouse (
    warehouse_id INTEGER PRIMARY KEY AUTOINCREMENT,
    office_name TEXT NOT NULL,
    city TEXT NOT NULL,
    manager_name TEXT NOT NULL
);
""")

print("Created warehouse table.")

# ==========================================
# CREATE DATE DIMENSION
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS date_quarter (
    date_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month INTEGER NOT NULL,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL
);
""")

print("Created date_quarter table.")

# ==========================================
# CREATE EMPLOYEE DIMENSION
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS employee (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    gender TEXT NOT NULL
        CHECK (
            gender IN (
                'male',
                'female',
                'other'
            )
        ),

    office TEXT NOT NULL,
    phone TEXT NOT NULL
);
""")

print("Created employee table.")

# ==========================================
# CREATE CUSTOMER DIMENSION
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT NOT NULL
);
""")

print("Created customer table.")

# ==========================================
# CREATE ORDERS FACT TABLE
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT
        CHECK (order_id >= 0),

    order_profit DECIMAL(10, 2) NOT NULL,
    order_quantity INTEGER NOT NULL,

    item_id INTEGER NOT NULL,
    warehouse_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    date_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,

    FOREIGN KEY (item_id)
        REFERENCES items(item_id),

    FOREIGN KEY (warehouse_id)
        REFERENCES warehouse(warehouse_id),

    FOREIGN KEY (employee_id)
        REFERENCES employee(employee_id),

    FOREIGN KEY (date_id)
        REFERENCES date_quarter(date_id),

    FOREIGN KEY (customer_id)
        REFERENCES customer(customer_id)
);
""")

conn.commit()

print("Created orders table.")

# ==========================================
# CREATE BLUE ITEM ORDERS VIEW
# ==========================================

cursor.execute("""
CREATE VIEW IF NOT EXISTS blue_item_orders AS

SELECT
    o.*

FROM orders o

JOIN items i
    ON o.item_id = i.item_id

WHERE i.item_color = 'blue';
""")

print("Created blue_item_orders view.")

# ==========================================
# CREATE ORDER QUANTITY TRIGGER
# ==========================================

cursor.execute("""
CREATE TRIGGER IF NOT EXISTS order_quantity_check

BEFORE INSERT ON orders

WHEN NEW.order_quantity > 1000

BEGIN

    SELECT RAISE(
        ABORT,
        'Order quantity too high'
    );

END;
""")

conn.commit()

print("Created order quantity validation trigger.")

# ==========================================
# INSERT ITEMS
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO items (
    item_id,
    item_name,
    item_color
)
VALUES
    (1, 'Laptop', 'blue'),
    (2, 'Desktop', 'brown'),
    (3, 'Keyboard', 'yellow'),
    (4, 'Mouse', 'red');
""")

print("Inserted item data.")

# ==========================================
# INSERT WAREHOUSES
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO warehouse (
    warehouse_id,
    office_name,
    city,
    manager_name
)
VALUES
    (1, 'Main Warehouse', 'New York', 'John Doe'),
    (2, 'Secondary Warehouse', 'Los Angeles', 'Jane Smith');
""")

print("Inserted warehouse data.")

# ==========================================
# INSERT DATE DIMENSION
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO date_quarter (
    date_id,
    month,
    year,
    quarter
)
VALUES
    (1, 1, 2022, 1),
    (2, 4, 2022, 2),
    (3, 7, 2022, 3),
    (4, 10, 2022, 4);
""")

print("Inserted date data.")

# ==========================================
# INSERT EMPLOYEES
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO employee (
    employee_id,
    name,
    gender,
    office,
    phone
)
VALUES
    (
        1,
        'Alice Johnson',
        'female',
        'Headquarters',
        '1234567890'
    ),
    (
        2,
        'Bob Brown',
        'male',
        'Remote',
        '0987654321'
    );
""")

print("Inserted employee data.")

# ==========================================
# INSERT CUSTOMERS
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO customer (
    customer_id,
    name,
    address,
    phone
)
VALUES
    (
        1,
        'Charlie Corp',
        '123 Elm St, Somewhere',
        '555-0011'
    ),
    (
        2,
        'Delta Inc',
        '456 Oak Rd, Anywhere',
        '555-0022'
    );
""")

print("Inserted customer data.")

# ==========================================
# INSERT ORDERS
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO orders (
    order_id,
    order_profit,
    order_quantity,
    item_id,
    warehouse_id,
    employee_id,
    date_id,
    customer_id
)
VALUES
    (
        1,
        500.00,
        10,
        1,
        1,
        1,
        1,
        1
    ),
    (
        2,
        300.00,
        5,
        2,
        2,
        2,
        2,
        2
    );
""")

conn.commit()

print("Inserted order data.")

# ==========================================
# VERIFY TABLE COUNTS
# ==========================================

print("\n--- DATABASE SUMMARY ---")

tables = [
    "items",
    "warehouse",
    "date_quarter",
    "employee",
    "customer",
    "orders"
]

for table in tables:
    cursor.execute(
        f"SELECT COUNT(*) FROM {table};"
    )

    count = cursor.fetchone()[0]

    print(f"{table}: {count} records")

# ==========================================
# TEST BLUE ITEM VIEW
# ==========================================

print("\n--- BLUE ITEM ORDERS ---")

cursor.execute("""
SELECT *
FROM blue_item_orders;
""")

for row in cursor.fetchall():
    print(row)

# ==========================================
# TEST QUANTITY TRIGGER
# ==========================================

print("\n--- TRIGGER TEST ---")

try:

    cursor.execute("""
    INSERT INTO orders (
        order_profit,
        order_quantity,
        item_id,
        warehouse_id,
        employee_id,
        date_id,
        customer_id
    )
    VALUES (
        1000.00,
        1500,
        1,
        1,
        1,
        1,
        1
    );
    """)

    conn.commit()

except sqlite3.IntegrityError as error:

    print("Order correctly rejected:")
    print(error)


# ==========================================
# TASK 1 - INNER JOIN
# ==========================================

print("\n--- BLUE ITEM ORDERS - INNER JOIN ---")

cursor.execute("""
SELECT
    o.order_id,
    o.order_quantity,
    i.item_name,
    i.item_color
FROM orders o
INNER JOIN items i
    ON o.item_id = i.item_id
WHERE i.item_color = 'blue';
""")

results = cursor.fetchall()

print_table(
    ["Order ID", "Quantity", "Item", "Colour"],
    results
)


# ==========================================
# TASK 2 - LEFT JOIN
# ==========================================

print("\n--- EMPLOYEES AND ORDERS - LEFT JOIN ---")

cursor.execute("""
SELECT
    e.name,
    e.office,
    o.order_id
FROM employee e
LEFT JOIN orders o
    ON e.employee_id = o.employee_id;
""")

results = cursor.fetchall()

print_table(
    ["Employee", "Office", "Order ID"],
    results
)
# ==========================================
# TASK 3 - RIGHT JOIN EQUIVALENT
# ==========================================

print("\n--- ALL ORDERS AND CUSTOMER DETAILS ---")

cursor.execute("""
SELECT
    o.order_id,
    c.name,
    c.phone
FROM orders o
LEFT JOIN customer c
    ON c.customer_id = o.customer_id;
""")

results = cursor.fetchall()

print_table(
    ["Order ID", "Customer", "Phone"],
    results
)