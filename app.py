# Smart Inventory and Billing System - Streamlit GUI

import streamlit as st
import pandas as pd
from datetime import date
from html import escape
from Database import conn
from Customers import Customers
from Products import Products
from Sales import Sales
from Sales_item import SaleItem

CURRENCY = "INR"


# ------------------------------------------------------------------
# Database initialisation
# ------------------------------------------------------------------
def initialize_table():
    try:
        Customers.create_table()
        Products.create_table()
        Sales.create_table()
        SaleItem.create_table()

        # Fix sequence for all tables
        cur = conn.cursor()
        cur.execute("SELECT setval('customers_id_seq',(SELECT MAX(id) FROM Customers))")
        cur.execute("SELECT setval('products_id_seq',(SELECT MAX(id) FROM Products))")
        cur.execute("SELECT setval('sales_id_seq',(SELECT MAX(id) FROM Sales))")
        cur.execute("SELECT setval('sale_items_id_seq',(SELECT MAX(id) FROM Sale_items))")
        conn.commit()
        cur.close()
    except Exception as err:
        conn.rollback()
        st.error(f"Error occurred: {err}")


# ------------------------------------------------------------------
# Theme (Light / Dark / System) + 3D heading styles
# ------------------------------------------------------------------
LIGHT_VARS = """
    --bg: #ffffff; --bg2: #f3f4f8; --text: #1b1f2a; --border: #d5d9e3;
    --input: #ffffff; --head-bg: #eef1f8; --accent: #4f46e5;
    --h-color: #3730a3;
    --h-shadow: 0 1px 0 #a5a8e8, 0 2px 0 #9a9de0, 0 3px 0 #8f92d8, 0 4px 0 #8487d0,
                0 5px 0 #797cc8, 0 6px 0 #6e71c0, 0 7px 8px rgba(0,0,0,.30),
                0 12px 20px rgba(0,0,0,.20);
"""
DARK_VARS = """
    --bg: #0e1117; --bg2: #1a1d27; --text: #f1f3f9; --border: #343948;
    --input: #1f2330; --head-bg: #262b3a; --accent: #818cf8;
    --h-color: #e0e7ff;
    --h-shadow: 0 1px 0 #6366f1, 0 2px 0 #5b5ee6, 0 3px 0 #5154d9, 0 4px 0 #474acc,
                0 5px 0 #3d40bf, 0 6px 0 #3336b2, 0 7px 8px rgba(0,0,0,.7),
                0 12px 22px rgba(99,102,241,.45);
"""

BASE_CSS = """
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: var(--bg) !important; color: var(--text) !important;
}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {
    background-color: var(--bg2) !important;
}
.stApp p, .stApp label, .stApp span, .stApp li, .stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp div[data-testid="stMetricValue"], .stApp div[data-testid="stMetricLabel"],
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stWidgetLabel"] {
    color: var(--text) !important;
}
.stApp input, .stApp textarea, .stApp div[data-baseweb="select"] > div,
.stApp div[data-baseweb="input"] > div, .stApp div[data-baseweb="base-input"] {
    background-color: var(--input) !important; color: var(--text) !important;
    border-color: var(--border) !important;
}
.stApp button[kind="secondary"], .stApp button[kind="secondaryFormSubmit"] {
    background-color: var(--input) !important; color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
.stApp button[kind="secondary"] *, .stApp button[kind="secondaryFormSubmit"] * {
    color: var(--text) !important;
}

/* 3D heading */
.title-3d {
    font-family: 'Segoe UI', Arial Black, Impact, sans-serif;
    font-weight: 900; font-size: 3rem; letter-spacing: 2px; text-align: center;
    margin: 0.2rem 0 1.4rem 0; padding: 0.4rem 0 0.8rem 0; line-height: 1.15;
    color: var(--h-color) !important; text-shadow: var(--h-shadow);
}

.app-sub { text-align: center; letter-spacing: 3px; text-transform: uppercase;
    font-size: 0.8rem; opacity: .75; margin-top: .3rem; color: var(--text); }

/* Tables */
.table-wrap { overflow-x: auto; margin: 0.5rem 0 1rem 0; }
table.app-table {
    width: 100%; border-collapse: collapse; color: var(--text);
    border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
}
table.app-table th {
    background: var(--head-bg); color: var(--text); text-align: left;
    padding: 10px 14px; border-bottom: 2px solid var(--accent);
}
table.app-table td { padding: 9px 14px; border-bottom: 1px solid var(--border); }
table.app-table tr:nth-child(even) td { background: var(--bg2); }

"""

BILL_CSS = """
.bill-box {
    background: #ffffff; color: #111111 !important; border: 3px solid #111111;
    border-radius: 6px; padding: 26px 30px; max-width: 640px; margin: 1rem auto;
    font-family: 'Courier New', Courier, monospace; font-size: 1rem;
    box-shadow: 6px 6px 0 rgba(0,0,0,.25);
}
.bill-box * { color: #111111 !important; }
.bill-title { text-align: center; font-weight: 800; font-size: 1.35rem; margin-bottom: 4px; }
.bill-line { border-top: 2px dashed #111111; margin: 10px 0; }
.bill-row { margin: 3px 0; }
.bill-box table { width: 100%; border-collapse: collapse; margin: 6px 0; }
.bill-box th { text-align: left; border-bottom: 1px solid #111111; padding: 4px 0; }
.bill-box td { padding: 4px 0; }
.bill-box th.r, .bill-box td.r { text-align: right; }
.bill-total { font-weight: 800; font-size: 1.1rem; text-align: right; }
.bill-thanks { text-align: center; font-weight: 700; margin-top: 6px; }
"""


def apply_theme(mode: str):
    """mode: 'System', 'Light' or 'Dark'"""
    if mode == "Dark":
        css = f":root {{ {DARK_VARS} }}"
    elif mode == "Light":
        css = f":root {{ {LIGHT_VARS} }}"
    else:  # System -> follow the OS / browser setting
        css = (
            f":root {{ {LIGHT_VARS} }}"
            f"@media (prefers-color-scheme: dark) {{ :root {{ {DARK_VARS} }} }}"
        )
    st.markdown(f"<style>{css}{BASE_CSS}{BILL_CSS}</style>", unsafe_allow_html=True)


def show_table(df: pd.DataFrame):
    """Render a DataFrame as a theme-aware HTML table (no index column)."""
    html = df.to_html(index=False, escape=True, classes="app-table", border=0)
    st.markdown(f'<div class="table-wrap">{html}</div>', unsafe_allow_html=True)


def money(value) -> str:
    return f"{CURRENCY} {float(value):.2f}"


def fetch_invoice(sale_id):
    """Return (sale_row, item_rows) for one sale."""
    cur = conn.cursor()
    cur.execute(
        """SELECT s.id, c.name, s.date, s.total_amount
           FROM sales s JOIN customers c ON s.customer_id = c.id
           WHERE s.id = %s""",
        (sale_id,),
    )
    sale = cur.fetchone()
    items = []
    if sale:
        cur.execute(
            """SELECT p.name, si.quantity, (si.quantity * si.price) AS amount
               FROM sale_items si JOIN products p ON si.product_id = p.id
               WHERE si.sale_id = %s""",
            (sale_id,),
        )
        items = cur.fetchall()
    cur.close()
    return sale, items


def bill_markup(sale, items) -> str:
    rows = "".join(
        f"<tr><td>{escape(str(i[0]))}</td><td class='r'>{i[1]}</td>"
        f"<td class='r'>{money(i[2])}</td></tr>"
        for i in items
    ) or "<tr><td colspan='3'>No items found for this sale.</td></tr>"
    return (
        "<div class='bill-box'>"
        "<div class='bill-title'>Smart Inventory and Billing System</div>"
        "<div class='bill-line'></div>"
        f"<div class='bill-row'>Sale ID: {sale[0]}</div>"
        f"<div class='bill-row'>Sale Date: {sale[2]}</div>"
        f"<div class='bill-row'>Customer Name: {escape(str(sale[1]))}</div>"
        "<div class='bill-line'></div>"
        "<table><thead><tr><th>Product</th><th class='r'>Quantity</th>"
        "<th class='r'>Amount</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
        "<div class='bill-line'></div>"
        f"<div class='bill-total'>Total Amount: {money(sale[3])}</div>"
        "<div class='bill-line'></div>"
        "<div class='bill-thanks'>Thank you for purchasing</div>"
        "</div>"
    )


def invoice_html_document(sale, items) -> str:
    """Standalone HTML invoice (open in browser, Ctrl+P to print / save as PDF)."""
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>Invoice {sale[0]}</title>"
        f"<style>body{{background:#f2f2f2;padding:24px;}}{BILL_CSS}</style></head>"
        f"<body>{bill_markup(sale, items)}</body></html>"
    )


def invoice_pdf(sale, items):
    """Return PDF bytes, or None if reportlab is not installed."""
    try:
        import io
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    except ImportError:
        return None

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title=f"Invoice {sale[0]}")
    styles = getSampleStyleSheet()
    data = [["Product", "Quantity", "Amount"]] + [
        [str(i[0]), str(i[1]), money(i[2])] for i in items
    ]
    table = Table(data, colWidths=[260, 80, 100], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5e7f5")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story = [
        Paragraph("Smart Inventory and Billing System", styles["Title"]),
        Paragraph("INVOICE", styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(f"Sale ID: {sale[0]}", styles["Normal"]),
        Paragraph(f"Sale Date: {sale[2]}", styles["Normal"]),
        Paragraph(f"Customer Name: {escape(str(sale[1]))}", styles["Normal"]),
        Spacer(1, 14),
        table,
        Spacer(1, 14),
        Paragraph(f"<b>Total Amount: {money(sale[3])}</b>", styles["Heading3"]),
        Spacer(1, 24),
        Paragraph("Thank you for purchasing", styles["Heading3"]),
    ]
    doc.build(story)
    return buf.getvalue()


# ------------------------------------------------------------------
# Page setup
# ------------------------------------------------------------------
st.set_page_config(page_title="Smart Inventory and Billing System", layout="wide")

# Initialize tables only once per session
if "tables_initialized" not in st.session_state:
    initialize_table()
    st.session_state.tables_initialized = True

# Sidebar: appearance + navigation
st.sidebar.header("🎨 Appearance")
theme_mode = st.sidebar.radio("Background", ["System", "Light", "Dark"], horizontal=True)
apply_theme(theme_mode)

st.sidebar.header("Navigation")
menu_option = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Customers Management",
        "Products Management",
        "Sales Management",
        "Analytics & Reports",
    ],
    label_visibility="collapsed",
)

# 3D heading that changes with the selected tab
APP_NAME = "Smart Inventory and Billing System"
PAGE_TITLES = {
    "Dashboard": APP_NAME,
    "Customers Management": "Customers Management",
    "Products Management": "Products Management",
    "Sales Management": "Sales Management",
    "Analytics & Reports": "Analytics & Reports",
}
if menu_option != "Dashboard":
    st.markdown(f'<div class="app-sub">{APP_NAME}</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="title-3d">{escape(PAGE_TITLES[menu_option])}</div>',
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
if menu_option == "Dashboard":
    st.write("Welcome to the Smart Inventory and Billing System!")

    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM customers")
        customer_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM products")
        product_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM sales")
        sales_count = cur.fetchone()[0]
        cur.close()

        summary = pd.DataFrame(
            {
                "Records": ["Total Products", "Total Sales", "Total Customers"],
                "Count": [product_count, sales_count, customer_count],
            }
        )
        show_table(summary)
    except Exception:
        conn.rollback()
        st.warning("Database statistics not available yet.")


# ------------------------------------------------------------------
# Customers Management
# ------------------------------------------------------------------
elif menu_option == "Customers Management":

    customer_action = st.radio(
        "Select Action:",
        ["View All Customers", "Add New Customers", "Update Customers", "Delete Customers"],
        horizontal=True,
    )

    if customer_action == "View All Customers":
        st.subheader("All Customers")
        try:
            customers = Customers.get_all_customers()
            if customers:
                df = pd.DataFrame(
                    [(c[0], c[1], c[2]) for c in customers],
                    columns=["ID", "Name", "Contact"],
                )
                show_table(df)
            else:
                st.info("No customers found.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")

    elif customer_action == "Add New Customers":
        st.subheader("Add New Customers")
        with st.form("add_customer_form"):
            name = st.text_input("Customers Name")
            contact = st.text_input("Contact Information")
            submitted = st.form_submit_button("Add Customers")

            if submitted:
                if name and contact:
                    try:
                        Customers.insert_customer(name, contact)
                        st.success(f"Customers '{name}' added successfully!")
                        cur = conn.cursor()
                        cur.execute("SELECT setval('customers_id_seq', (SELECT MAX(id) FROM customers))")
                        conn.commit()
                        cur.close()
                    except Exception as e:
                        st.error(f"Error adding customer: {e}")
                else:
                    st.warning("Please fill in all fields.")

    elif customer_action == "Update Customers":
        st.subheader("Update Customers")
        try:
            customers = Customers.get_all_customers()
            if customers:
                customer_ids = [customer[0] for customer in customers]
                selected_id = st.selectbox("Select Customers to Update", customer_ids)

                if selected_id:
                    cur = conn.cursor()
                    cur.execute("SELECT * FROM customers WHERE id = %s", (selected_id,))
                    customer = cur.fetchone()
                    cur.close()

                    if customer:
                        with st.form("update_customer_form"):
                            name = st.text_input("Customers Name", value=customer[1])
                            contact = st.text_input("Contact Information", value=customer[2])
                            submitted = st.form_submit_button("Update Customers")

                            if submitted:
                                try:
                                    Customers.update_customer(selected_id, name, contact)
                                    st.success(f"Customers '{name}' updated successfully!")
                                except Exception as e:
                                    st.error(f"Error updating customer: {e}")
            else:
                st.info("No customers available to update.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")

    elif customer_action == "Delete Customers":
        st.subheader("Delete Customers")
        try:
            customers = Customers.get_all_customers()
            if customers:
                customer_options = {f"{c[1]} (ID: {c[0]})": c[0] for c in customers}
                selected_customer = st.selectbox("Select Customers to Delete", list(customer_options.keys()))

                if st.button("Delete Customers"):
                    if selected_customer:
                        customer_id = customer_options[selected_customer]
                        try:
                            Customers.delete_customer(customer_id)
                            st.success(f"Customers '{selected_customer}' deleted successfully!")
                            cur = conn.cursor()
                            cur.execute("SELECT setval('customers_id_seq', (SELECT MAX(id) FROM customers))")
                            conn.commit()
                            cur.close()
                        except Exception as e:
                            st.error(f"Error deleting customer: {e}")
                    else:
                        st.warning("Please select a customer to delete.")
            else:
                st.info("No customers available to delete.")
        except Exception as e:
            st.error(f"Error retrieving customers: {e}")


# ------------------------------------------------------------------
# Products Management
# ------------------------------------------------------------------
elif menu_option == "Products Management":

    product_action = st.radio(
        "Select Action:",
        ["View All Products", "Add New Products", "Update Products", "Delete Products"],
        horizontal=True,
    )

    if product_action == "View All Products":
        st.subheader("All Products")
        try:
            products = Products.products_list()
            if products:
                df = pd.DataFrame(
                    [(p[0], p[1], p[2], money(p[3]), p[4]) for p in products],
                    columns=["ID", "Name", "Description", "Price", "Quantity"],
                )
                show_table(df)
            else:
                st.info("No products found.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")

    elif product_action == "Add New Products":
        st.subheader("Add New Products")
        with st.form("add_product_form"):
            name = st.text_input("Products Name")
            description = st.text_area("Description")
            price = st.number_input("Price", min_value=0.0, step=0.01)
            quantity = st.number_input("Quantity", min_value=0, step=1)
            submitted = st.form_submit_button("Add Products")

            if submitted:
                if name and price >= 0 and quantity >= 0:
                    try:
                        Products.insert_product(name, description, price, quantity)
                        st.success(f"Products '{name}' added successfully!")
                        cur = conn.cursor()
                        cur.execute("SELECT setval('products_id_seq', (SELECT MAX(id) FROM products))")
                        conn.commit()
                        cur.close()
                    except Exception as e:
                        st.error(f"Error adding product: {e}")
                else:
                    st.warning("Please fill in all required fields correctly.")

    elif product_action == "Update Products":
        st.subheader("Update Products")
        try:
            products = Products.products_list()
            if products:
                product_ids = [product[0] for product in products]
                selected_id = st.selectbox("Select Products to Update", product_ids)

                if selected_id:
                    product = Products.products_byID(selected_id)

                    if product:
                        with st.form("update_product_form"):
                            name = st.text_input("Products Name", value=product[1])
                            description = st.text_area("Description", value=product[2])
                            price = st.number_input("Price", min_value=0.0, step=0.01, value=float(product[3]))
                            quantity = st.number_input("Quantity", min_value=0, step=1, value=int(product[4]))
                            submitted = st.form_submit_button("Update Products")

                            if submitted:
                                try:
                                    Products.update_product(selected_id, name, description, price, quantity)
                                    st.success(f"Products '{name}' updated successfully!")
                                except Exception as e:
                                    st.error(f"Error updating product: {e}")
            else:
                st.info("No products available to update.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")

    elif product_action == "Delete Products":
        st.subheader("Delete Products")
        try:
            products = Products.products_list()
            if products:
                product_options = {f"{p[1]} (ID: {p[0]})": p[0] for p in products}
                selected_product = st.selectbox("Select Products to Delete", list(product_options.keys()))

                if st.button("Delete Products"):
                    if selected_product:
                        product_id = product_options[selected_product]
                        try:
                            Products.delete_product(product_id)
                            st.success(f"Products '{selected_product}' deleted successfully!")
                            cur = conn.cursor()
                            cur.execute("SELECT setval('products_id_seq', (SELECT MAX(id) FROM products))")
                            conn.commit()
                            cur.close()
                        except Exception as e:
                            st.error(f"Error deleting product: {e}")
                    else:
                        st.warning("Please select a product to delete.")
            else:
                st.info("No products available to delete.")
        except Exception as e:
            st.error(f"Error retrieving products: {e}")


# ------------------------------------------------------------------
# Sales Management
# ------------------------------------------------------------------
elif menu_option == "Sales Management":

    sales_action = st.radio(
        "Select Action:",
        ["Create New Sale", "View All Sales", "Generate Bill"],
        horizontal=True,
    )

    if sales_action == "Create New Sale":
        st.subheader("Create New Sale")

        try:
            customers = Customers.get_all_customers()
            if customers:
                customer_dict = {f"{c[1]} (ID: {c[0]})": c[0] for c in customers}
                selected_customer = st.selectbox("Select Customers", list(customer_dict.keys()))

                if selected_customer:
                    customer_id = customer_dict[selected_customer]

                    with st.form("create_sale_form"):
                        sale_date = st.date_input("Sale Date", date.today())
                        submitted = st.form_submit_button("Create Sale")

                        if submitted:
                            try:
                                cur = conn.cursor()
                                cur.execute(
                                    """INSERT INTO sales (customer_id, date, total_amount)
                                       VALUES (%s, %s, %s) RETURNING id""",
                                    (customer_id, sale_date, 0.0),
                                )
                                sale_id = cur.fetchone()[0]
                                conn.commit()
                                cur.close()

                                cur = conn.cursor()
                                cur.execute("SELECT setval('sales_id_seq', (SELECT MAX(id) FROM sales))")
                                conn.commit()
                                cur.close()

                                st.success(f"Sale created successfully with ID: {sale_id}")
                                st.session_state.new_sale_id = sale_id
                            except Exception as e:
                                st.error(f"Error creating sale: {e}")

                    # Add items to sale
                    if "new_sale_id" in st.session_state:
                        st.markdown("---")
                        st.subheader("Add Items to Sale")

                        products = Products.products_list()
                        if products:
                            product_dict = {f"{p[1]} (ID: {p[0]})": p[0] for p in products}
                            selected_product = st.selectbox("Select Products", list(product_dict.keys()))

                            if selected_product:
                                product_id = product_dict[selected_product]
                                product_details = Products.products_byID(product_id)

                                if product_details:
                                    default_price = float(product_details[3])
                                    default_quantity = 1

                                    with st.form("add_item_form"):
                                        quantity = st.number_input("Quantity", min_value=1, value=default_quantity)
                                        price = st.number_input(
                                            "Price per Item", min_value=0.0, value=default_price, step=0.01
                                        )
                                        submitted_item = st.form_submit_button("Add Item to Sale")

                                        if submitted_item:
                                            try:
                                                cur = conn.cursor()
                                                cur.execute(
                                                    """INSERT INTO sale_items (sale_id, product_id, quantity, price)
                                                       VALUES (%s, %s, %s, %s)""",
                                                    (st.session_state.new_sale_id, product_id, quantity, price),
                                                )
                                                conn.commit()
                                                cur.close()

                                                cur = conn.cursor()
                                                cur.execute(
                                                    "SELECT setval('sale_items_id_seq', (SELECT MAX(id) FROM sale_items))"
                                                )
                                                conn.commit()
                                                cur.close()

                                                new_quantity = product_details[4] - quantity
                                                Products.update_product(product_id, quantity=new_quantity)

                                                st.success("Item added to sale successfully!")
                                            except Exception as e:
                                                st.error(f"Error adding item to sale: {e}")

                                    if st.button("Finish Sale"):
                                        try:
                                            cur = conn.cursor()
                                            cur.execute(
                                                "SELECT SUM(quantity * price) FROM sale_items WHERE sale_id = %s",
                                                (st.session_state.new_sale_id,),
                                            )
                                            total_amount = cur.fetchone()[0] or 0.0

                                            cur.execute(
                                                "UPDATE sales SET total_amount = %s WHERE id = %s",
                                                (total_amount, st.session_state.new_sale_id),
                                            )
                                            conn.commit()
                                            cur.close()

                                            st.success(f"Sale completed! Total amount: {money(total_amount)}")
                                            del st.session_state.new_sale_id
                                        except Exception as e:
                                            st.error(f"Error finalizing sale: {e}")
                        else:
                            st.info("No products available. Please add products first.")
                else:
                    st.info("Please select a customer.")
            else:
                st.info("No customers available. Please add customers first.")
        except Exception as e:
            st.error(f"Error retrieving data: {e}")

    elif sales_action == "View All Sales":
        st.subheader("All Sales")
        try:
            cur = conn.cursor()
            cur.execute(
                """SELECT s.id, c.name, s.date, s.total_amount
                   FROM sales s JOIN customers c ON s.customer_id = c.id
                   ORDER BY s.date DESC"""
            )
            sales = cur.fetchall()
            cur.close()

            if sales:
                df = pd.DataFrame(
                    [(s[0], s[1], str(s[2]), money(s[3])) for s in sales],
                    columns=["Sale ID", "Customer", "Date", "Total Amount"],
                )
                show_table(df)
            else:
                st.info("No sales found.")
        except Exception as e:
            conn.rollback()
            st.error(f"Error retrieving sales: {e}")

    elif sales_action == "Generate Bill":
        st.subheader("Generate Bill")
        try:
            cur = conn.cursor()
            cur.execute("SELECT id FROM sales ORDER BY id DESC")
            sales = cur.fetchall()
            cur.close()

            if sales:
                sale_ids = [s[0] for s in sales]
                selected_sale_id = st.selectbox("Select Sale ID", sale_ids)

                if st.button("Generate Bill"):
                    st.session_state.bill_sale_id = selected_sale_id

                bill_id = st.session_state.get("bill_sale_id")
                if bill_id is not None:
                    sale, items = fetch_invoice(bill_id)
                    if sale:
                        st.markdown(bill_markup(sale, items), unsafe_allow_html=True)

                        col1, col2 = st.columns(2)
                        pdf_bytes = invoice_pdf(sale, items)
                        with col1:
                            if pdf_bytes:
                                st.download_button(
                                    "⬇️ Download Invoice (PDF)",
                                    data=pdf_bytes,
                                    file_name=f"invoice_{sale[0]}.pdf",
                                    mime="application/pdf",
                                )
                            else:
                                st.caption("PDF needs reportlab: run  pip install reportlab")
                        with col2:
                            st.download_button(
                                "⬇️ Download Invoice (HTML)",
                                data=invoice_html_document(sale, items),
                                file_name=f"invoice_{sale[0]}.html",
                                mime="text/html",
                            )
                    else:
                        st.warning("Sale not found.")
            else:
                st.info("No sales available.")
        except Exception as e:
            conn.rollback()
            st.error(f"Error generating bill: {e}")


# ------------------------------------------------------------------
# Analytics & Reports
# ------------------------------------------------------------------
elif menu_option == "Analytics & Reports":
    report = st.radio(
        "Select Report:",
        ["Customer Sales Report", "Sales by Date Range", "Top Selling Products", "Low Stock Alert"],
        horizontal=True,
    )

    # ---- Sales report of one customer ----
    if report == "Customer Sales Report":
        st.subheader("Customer Sales Report")
        try:
            customers = Customers.get_all_customers()
            if customers:
                customer_dict = {f"{c[1]} (ID: {c[0]})": c[0] for c in customers}
                selected_customer = st.selectbox("Select Customer", list(customer_dict.keys()))
                customer_id = customer_dict[selected_customer]

                cur = conn.cursor()
                cur.execute(
                    """SELECT id, date, total_amount FROM sales
                       WHERE customer_id = %s ORDER BY date DESC""",
                    (customer_id,),
                )
                rows = cur.fetchall()
                cur.close()

                if rows:
                    col1, col2 = st.columns(2)
                    col1.metric("Total Sales", len(rows))
                    col2.metric("Total Purchases", money(sum(float(r[2]) for r in rows)))
                    df = pd.DataFrame(
                        [(r[0], str(r[1]), money(r[2])) for r in rows],
                        columns=["Sale ID", "Date", "Total Amount"],
                    )
                    show_table(df)
                else:
                    st.info("This customer has no purchase history.")
            else:
                st.info("No customers available.")
        except Exception as e:
            conn.rollback()
            st.error(f"Error generating customer report: {e}")

    # ---- Sales in a specific duration ----
    elif report == "Sales by Date Range":
        st.subheader("Sales by Date Range")
        col1, col2 = st.columns(2)
        start_date = col1.date_input("Start Date", date.today())
        end_date = col2.date_input("End Date", date.today())

        if start_date > end_date:
            st.warning("Start date must not be after end date.")
        else:
            try:
                cur = conn.cursor()
                cur.execute(
                    """SELECT s.id, c.name, s.date, s.total_amount
                       FROM sales s JOIN customers c ON s.customer_id = c.id
                       WHERE s.date BETWEEN %s AND %s
                       ORDER BY s.date DESC""",
                    (start_date, end_date),
                )
                rows = cur.fetchall()
                cur.close()

                if rows:
                    col1, col2 = st.columns(2)
                    col1.metric("Total Sales", len(rows))
                    col2.metric("Total Revenue", money(sum(float(r[3]) for r in rows)))
                    df = pd.DataFrame(
                        [(r[0], r[1], str(r[2]), money(r[3])) for r in rows],
                        columns=["Sale ID", "Customer", "Date", "Total Amount"],
                    )
                    show_table(df)
                else:
                    st.info("No sales found for the selected date range.")
            except Exception as e:
                conn.rollback()
                st.error(f"Error retrieving sales data: {e}")

    # ---- Top selling products ----
    elif report == "Top Selling Products":
        st.subheader("Top Selling Products")
        try:
            cur = conn.cursor()
            cur.execute(
                """SELECT p.name, SUM(si.quantity) AS total_quantity
                   FROM sale_items si
                   JOIN products p ON si.product_id = p.id
                   GROUP BY p.name, p.id
                   ORDER BY total_quantity DESC
                   LIMIT 10"""
            )
            rows = cur.fetchall()
            cur.close()

            if rows:
                df = pd.DataFrame(
                    [(i + 1, r[0], int(r[1])) for i, r in enumerate(rows)],
                    columns=["Rank", "Product", "Units Sold"],
                )
                show_table(df)
            else:
                st.info("No sales data available.")
        except Exception as e:
            conn.rollback()
            st.error(f"Error retrieving top selling products: {e}")

    # ---- Low stock alert ----
    elif report == "Low Stock Alert":
        st.subheader("Low Stock Alert")
        threshold = st.number_input("Show products with quantity below:", min_value=1, value=10, step=1)
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT id, name, quantity FROM products WHERE quantity < %s ORDER BY quantity ASC",
                (threshold,),
            )
            rows = cur.fetchall()
            cur.close()

            if rows:
                df = pd.DataFrame(rows, columns=["ID", "Product", "Units Remaining"])
                show_table(df)
            else:
                st.success("No low stock items. All products are well-stocked!")
        except Exception as e:
            conn.rollback()
            st.error(f"Error retrieving low stock products: {e}")
