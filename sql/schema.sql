-- One order has many order_items; each order_item points to one menu item.
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menu_items;
DROP TABLE IF EXISTS staffing;

CREATE TABLE menu_items (
    item_id   INTEGER PRIMARY KEY,
    item_name TEXT NOT NULL,
    category  TEXT NOT NULL,
    price     REAL NOT NULL CHECK (price > 0),
    unit_cost REAL NOT NULL CHECK (unit_cost >= 0)
);

CREATE TABLE orders (
    order_id   INTEGER PRIMARY KEY,
    order_date TEXT NOT NULL,              -- YYYY-MM-DD
    order_hour INTEGER NOT NULL CHECK (order_hour BETWEEN 0 AND 23),
    party_size INTEGER NOT NULL CHECK (party_size > 0)
);

CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    item_id  INTEGER NOT NULL REFERENCES menu_items(item_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, item_id)
);

CREATE TABLE staffing (
    work_date TEXT NOT NULL,
    work_hour INTEGER NOT NULL,
    servers   INTEGER NOT NULL CHECK (servers > 0),
    PRIMARY KEY (work_date, work_hour)
);
