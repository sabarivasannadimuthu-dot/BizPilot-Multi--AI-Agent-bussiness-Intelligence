# Data dictionary (fictional)

## invoices.csv
invoice IDs, vendor, dates, amount, tax, total, status. Columns: invoice_id, vendor_id, vendor_name, invoice_date, due_date, invoice_amount, tax_amount, total_amount, payment_status, category, description

## expenses.csv
one expense: date, category, amount, department, approval. Columns: expense_id, transaction_date, category, description, amount, department, payment_method, approval_status

## inventory.csv
product, stock, reorder level, cost, price, supplier. Columns: product_id, product_name, category, current_stock, reorder_level, unit_cost, supplier_id, last_updated, selling_price

## sales.csv
one order line: date, product, quantity, discount, revenue, region. Columns: transaction_id, order_date, product_id, product_name, category, quantity, unit_price, discount, total_revenue, region

## vendors.csv
vendor ID, category, example.com email, terms. Columns: vendor_id, vendor_name, vendor_category, contact_email, status, payment_terms

## business_kpis.csv
monthly revenue, expenses, orders, outstanding; inventory value is today's snapshot. Columns: date, total_revenue, total_expenses, order_count, outstanding_invoice_amount, inventory_value
