# Odoo API reference

All Odoo calls go through Deskline unified dispatch:

```
POST /v1/platform/dispatch
{ "serviceId": "odoo", "category": "accounting",
  "resource": "<resource>", "operation": "<operation>",
  "consumerId": "<end user id>", "record": { }, "id": "<record id>",
  "limit": 25, "cursor": "<cursor>", "scopes": ["<resource>:read"] }
```

List responses carry `data` plus a `pagination` block with
`nextCursor` and `hasMore`. Errors use the shared Deskline
envelope: `code`, `message`, `fix`, `guideUrl`, and `details`
with a `requestId`.

## Resources

### accounts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_accounts(limit=, cursor=), list_all_accounts(), iterate_accounts()` |
| get | `get_accounts(record_id)` |
| create | `create_accounts(record)` |
| update | `update_accounts(record_id, record)` |
| void | `void_accounts(record_id)` |
| delete | `delete_accounts(record_id)` |
| batch | `batch_accounts(records, item_operation=)` |

### aged-creditors

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_aged_creditors(limit=, cursor=), list_all_aged_creditors(), iterate_aged_creditors()` |
| get | `get_aged_creditors(record_id)` |
| create | `create_aged_creditors(record)` |
| update | `update_aged_creditors(record_id, record)` |
| void | `void_aged_creditors(record_id)` |
| delete | `delete_aged_creditors(record_id)` |
| batch | `batch_aged_creditors(records, item_operation=)` |

### aged-debtors

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_aged_debtors(limit=, cursor=), list_all_aged_debtors(), iterate_aged_debtors()` |
| get | `get_aged_debtors(record_id)` |
| create | `create_aged_debtors(record)` |
| update | `update_aged_debtors(record_id, record)` |
| void | `void_aged_debtors(record_id)` |
| delete | `delete_aged_debtors(record_id)` |
| batch | `batch_aged_debtors(records, item_operation=)` |

### attachments

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_attachments(limit=, cursor=), list_all_attachments(), iterate_attachments()` |
| get | `get_attachments(record_id)` |
| create | `create_attachments(record)` |
| update | `update_attachments(record_id, record)` |
| void | `void_attachments(record_id)` |
| delete | `delete_attachments(record_id)` |
| batch | `batch_attachments(records, item_operation=)` |

### balance-sheet

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_balance_sheet(limit=, cursor=), list_all_balance_sheet(), iterate_balance_sheet()` |
| get | `get_balance_sheet(record_id)` |
| create | `create_balance_sheet(record)` |
| update | `update_balance_sheet(record_id, record)` |
| void | `void_balance_sheet(record_id)` |
| delete | `delete_balance_sheet(record_id)` |
| batch | `batch_balance_sheet(records, item_operation=)` |

### bank-accounts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bank_accounts(limit=, cursor=), list_all_bank_accounts(), iterate_bank_accounts()` |
| get | `get_bank_accounts(record_id)` |
| create | `create_bank_accounts(record)` |
| update | `update_bank_accounts(record_id, record)` |
| void | `void_bank_accounts(record_id)` |
| delete | `delete_bank_accounts(record_id)` |
| batch | `batch_bank_accounts(records, item_operation=)` |

### bank-feed-accounts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bank_feed_accounts(limit=, cursor=), list_all_bank_feed_accounts(), iterate_bank_feed_accounts()` |
| get | `get_bank_feed_accounts(record_id)` |
| create | `create_bank_feed_accounts(record)` |
| update | `update_bank_feed_accounts(record_id, record)` |
| void | `void_bank_feed_accounts(record_id)` |
| delete | `delete_bank_feed_accounts(record_id)` |
| batch | `batch_bank_feed_accounts(records, item_operation=)` |

### bank-feed-statements

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bank_feed_statements(limit=, cursor=), list_all_bank_feed_statements(), iterate_bank_feed_statements()` |
| get | `get_bank_feed_statements(record_id)` |
| create | `create_bank_feed_statements(record)` |
| update | `update_bank_feed_statements(record_id, record)` |
| void | `void_bank_feed_statements(record_id)` |
| delete | `delete_bank_feed_statements(record_id)` |
| batch | `batch_bank_feed_statements(records, item_operation=)` |

### bill-credit-notes

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bill_credit_notes(limit=, cursor=), list_all_bill_credit_notes(), iterate_bill_credit_notes()` |
| get | `get_bill_credit_notes(record_id)` |
| create | `create_bill_credit_notes(record)` |
| update | `update_bill_credit_notes(record_id, record)` |
| void | `void_bill_credit_notes(record_id)` |
| delete | `delete_bill_credit_notes(record_id)` |
| batch | `batch_bill_credit_notes(records, item_operation=)` |

### bill-payments

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bill_payments(limit=, cursor=), list_all_bill_payments(), iterate_bill_payments()` |
| get | `get_bill_payments(record_id)` |
| create | `create_bill_payments(record)` |
| update | `update_bill_payments(record_id, record)` |
| void | `void_bill_payments(record_id)` |
| delete | `delete_bill_payments(record_id)` |
| batch | `batch_bill_payments(records, item_operation=)` |

### bills

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_bills(limit=, cursor=), list_all_bills(), iterate_bills()` |
| get | `get_bills(record_id)` |
| create | `create_bills(record)` |
| update | `update_bills(record_id, record)` |
| void | `void_bills(record_id)` |
| delete | `delete_bills(record_id)` |
| batch | `batch_bills(records, item_operation=)` |

### categories

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_categories(limit=, cursor=), list_all_categories(), iterate_categories()` |
| get | `get_categories(record_id)` |
| create | `create_categories(record)` |
| update | `update_categories(record_id, record)` |
| void | `void_categories(record_id)` |
| delete | `delete_categories(record_id)` |
| batch | `batch_categories(records, item_operation=)` |

### companies

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_companies(limit=, cursor=), list_all_companies(), iterate_companies()` |
| get | `get_companies(record_id)` |
| create | `create_companies(record)` |
| update | `update_companies(record_id, record)` |
| void | `void_companies(record_id)` |
| delete | `delete_companies(record_id)` |
| batch | `batch_companies(records, item_operation=)` |

### company-info

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_company_info(limit=, cursor=), list_all_company_info(), iterate_company_info()` |
| get | `get_company_info(record_id)` |
| create | `create_company_info(record)` |
| update | `update_company_info(record_id, record)` |
| void | `void_company_info(record_id)` |
| delete | `delete_company_info(record_id)` |
| batch | `batch_company_info(records, item_operation=)` |

### credit-notes

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_credit_notes(limit=, cursor=), list_all_credit_notes(), iterate_credit_notes()` |
| get | `get_credit_notes(record_id)` |
| create | `create_credit_notes(record)` |
| update | `update_credit_notes(record_id, record)` |
| void | `void_credit_notes(record_id)` |
| delete | `delete_credit_notes(record_id)` |
| batch | `batch_credit_notes(records, item_operation=)` |

### customers

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_customers(limit=, cursor=), list_all_customers(), iterate_customers()` |
| get | `get_customers(record_id)` |
| create | `create_customers(record)` |
| update | `update_customers(record_id, record)` |
| void | `void_customers(record_id)` |
| delete | `delete_customers(record_id)` |
| batch | `batch_customers(records, item_operation=)` |

### departments

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_departments(limit=, cursor=), list_all_departments(), iterate_departments()` |
| get | `get_departments(record_id)` |
| create | `create_departments(record)` |
| update | `update_departments(record_id, record)` |
| void | `void_departments(record_id)` |
| delete | `delete_departments(record_id)` |
| batch | `batch_departments(records, item_operation=)` |

### employees

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_employees(limit=, cursor=), list_all_employees(), iterate_employees()` |
| get | `get_employees(record_id)` |
| create | `create_employees(record)` |
| update | `update_employees(record_id, record)` |
| void | `void_employees(record_id)` |
| delete | `delete_employees(record_id)` |
| batch | `batch_employees(records, item_operation=)` |

### expense-categories

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_expense_categories(limit=, cursor=), list_all_expense_categories(), iterate_expense_categories()` |
| get | `get_expense_categories(record_id)` |
| create | `create_expense_categories(record)` |
| update | `update_expense_categories(record_id, record)` |
| void | `void_expense_categories(record_id)` |
| delete | `delete_expense_categories(record_id)` |
| batch | `batch_expense_categories(records, item_operation=)` |

### expense-reports

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_expense_reports(limit=, cursor=), list_all_expense_reports(), iterate_expense_reports()` |
| get | `get_expense_reports(record_id)` |
| create | `create_expense_reports(record)` |
| update | `update_expense_reports(record_id, record)` |
| void | `void_expense_reports(record_id)` |
| delete | `delete_expense_reports(record_id)` |
| batch | `batch_expense_reports(records, item_operation=)` |

### expenses

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_expenses(limit=, cursor=), list_all_expenses(), iterate_expenses()` |
| get | `get_expenses(record_id)` |
| create | `create_expenses(record)` |
| update | `update_expenses(record_id, record)` |
| void | `void_expenses(record_id)` |
| delete | `delete_expenses(record_id)` |
| batch | `batch_expenses(records, item_operation=)` |

### fiscal-periods

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_fiscal_periods(limit=, cursor=), list_all_fiscal_periods(), iterate_fiscal_periods()` |
| get | `get_fiscal_periods(record_id)` |
| create | `create_fiscal_periods(record)` |
| update | `update_fiscal_periods(record_id, record)` |
| void | `void_fiscal_periods(record_id)` |
| delete | `delete_fiscal_periods(record_id)` |
| batch | `batch_fiscal_periods(records, item_operation=)` |

### general-ledger-transactions

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_general_ledger_transactions(limit=, cursor=), list_all_general_ledger_transactions(), iterate_general_ledger_transactions()` |
| get | `get_general_ledger_transactions(record_id)` |
| create | `create_general_ledger_transactions(record)` |
| update | `update_general_ledger_transactions(record_id, record)` |
| void | `void_general_ledger_transactions(record_id)` |
| delete | `delete_general_ledger_transactions(record_id)` |
| batch | `batch_general_ledger_transactions(records, item_operation=)` |

### goods-receipts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_goods_receipts(limit=, cursor=), list_all_goods_receipts(), iterate_goods_receipts()` |
| get | `get_goods_receipts(record_id)` |
| create | `create_goods_receipts(record)` |
| update | `update_goods_receipts(record_id, record)` |
| void | `void_goods_receipts(record_id)` |
| delete | `delete_goods_receipts(record_id)` |
| batch | `batch_goods_receipts(records, item_operation=)` |

### invoice-items

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_invoice_items(limit=, cursor=), list_all_invoice_items(), iterate_invoice_items()` |
| get | `get_invoice_items(record_id)` |
| create | `create_invoice_items(record)` |
| update | `update_invoice_items(record_id, record)` |
| void | `void_invoice_items(record_id)` |
| delete | `delete_invoice_items(record_id)` |
| batch | `batch_invoice_items(records, item_operation=)` |

### invoices

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_invoices(limit=, cursor=), list_all_invoices(), iterate_invoices()` |
| get | `get_invoices(record_id)` |
| create | `create_invoices(record)` |
| update | `update_invoices(record_id, record)` |
| void | `void_invoices(record_id)` |
| delete | `delete_invoices(record_id)` |
| batch | `batch_invoices(records, item_operation=)` |

### journal-entries

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_journal_entries(limit=, cursor=), list_all_journal_entries(), iterate_journal_entries()` |
| get | `get_journal_entries(record_id)` |
| create | `create_journal_entries(record)` |
| update | `update_journal_entries(record_id, record)` |
| void | `void_journal_entries(record_id)` |
| delete | `delete_journal_entries(record_id)` |
| batch | `batch_journal_entries(records, item_operation=)` |

### journals

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_journals(limit=, cursor=), list_all_journals(), iterate_journals()` |
| get | `get_journals(record_id)` |
| create | `create_journals(record)` |
| update | `update_journals(record_id, record)` |
| void | `void_journals(record_id)` |
| delete | `delete_journals(record_id)` |
| batch | `batch_journals(records, item_operation=)` |

### ledger-accounts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_ledger_accounts(limit=, cursor=), list_all_ledger_accounts(), iterate_ledger_accounts()` |
| get | `get_ledger_accounts(record_id)` |
| create | `create_ledger_accounts(record)` |
| update | `update_ledger_accounts(record_id, record)` |
| void | `void_ledger_accounts(record_id)` |
| delete | `delete_ledger_accounts(record_id)` |
| batch | `batch_ledger_accounts(records, item_operation=)` |

### locations

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_locations(limit=, cursor=), list_all_locations(), iterate_locations()` |
| get | `get_locations(record_id)` |
| create | `create_locations(record)` |
| update | `update_locations(record_id, record)` |
| void | `void_locations(record_id)` |
| delete | `delete_locations(record_id)` |
| batch | `batch_locations(records, item_operation=)` |

### payment-methods

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_payment_methods(limit=, cursor=), list_all_payment_methods(), iterate_payment_methods()` |
| get | `get_payment_methods(record_id)` |
| create | `create_payment_methods(record)` |
| update | `update_payment_methods(record_id, record)` |
| void | `void_payment_methods(record_id)` |
| delete | `delete_payment_methods(record_id)` |
| batch | `batch_payment_methods(records, item_operation=)` |

### payments

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_payments(limit=, cursor=), list_all_payments(), iterate_payments()` |
| get | `get_payments(record_id)` |
| create | `create_payments(record)` |
| update | `update_payments(record_id, record)` |
| void | `void_payments(record_id)` |
| delete | `delete_payments(record_id)` |
| batch | `batch_payments(records, item_operation=)` |

### profit-and-loss

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_profit_and_loss(limit=, cursor=), list_all_profit_and_loss(), iterate_profit_and_loss()` |
| get | `get_profit_and_loss(record_id)` |
| create | `create_profit_and_loss(record)` |
| update | `update_profit_and_loss(record_id, record)` |
| void | `void_profit_and_loss(record_id)` |
| delete | `delete_profit_and_loss(record_id)` |
| batch | `batch_profit_and_loss(records, item_operation=)` |

### projects

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_projects(limit=, cursor=), list_all_projects(), iterate_projects()` |
| get | `get_projects(record_id)` |
| create | `create_projects(record)` |
| update | `update_projects(record_id, record)` |
| void | `void_projects(record_id)` |
| delete | `delete_projects(record_id)` |
| batch | `batch_projects(records, item_operation=)` |

### purchase-orders

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_purchase_orders(limit=, cursor=), list_all_purchase_orders(), iterate_purchase_orders()` |
| get | `get_purchase_orders(record_id)` |
| create | `create_purchase_orders(record)` |
| update | `update_purchase_orders(record_id, record)` |
| void | `void_purchase_orders(record_id)` |
| delete | `delete_purchase_orders(record_id)` |
| batch | `batch_purchase_orders(records, item_operation=)` |

### quotes

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_quotes(limit=, cursor=), list_all_quotes(), iterate_quotes()` |
| get | `get_quotes(record_id)` |
| create | `create_quotes(record)` |
| update | `update_quotes(record_id, record)` |
| void | `void_quotes(record_id)` |
| delete | `delete_quotes(record_id)` |
| batch | `batch_quotes(records, item_operation=)` |

### refunds

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_refunds(limit=, cursor=), list_all_refunds(), iterate_refunds()` |
| get | `get_refunds(record_id)` |
| create | `create_refunds(record)` |
| update | `update_refunds(record_id, record)` |
| void | `void_refunds(record_id)` |
| delete | `delete_refunds(record_id)` |
| batch | `batch_refunds(records, item_operation=)` |

### sales-orders

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_sales_orders(limit=, cursor=), list_all_sales_orders(), iterate_sales_orders()` |
| get | `get_sales_orders(record_id)` |
| create | `create_sales_orders(record)` |
| update | `update_sales_orders(record_id, record)` |
| void | `void_sales_orders(record_id)` |
| delete | `delete_sales_orders(record_id)` |
| batch | `batch_sales_orders(records, item_operation=)` |

### sales-receipts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_sales_receipts(limit=, cursor=), list_all_sales_receipts(), iterate_sales_receipts()` |
| get | `get_sales_receipts(record_id)` |
| create | `create_sales_receipts(record)` |
| update | `update_sales_receipts(record_id, record)` |
| void | `void_sales_receipts(record_id)` |
| delete | `delete_sales_receipts(record_id)` |
| batch | `batch_sales_receipts(records, item_operation=)` |

### subsidiaries

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_subsidiaries(limit=, cursor=), list_all_subsidiaries(), iterate_subsidiaries()` |
| get | `get_subsidiaries(record_id)` |
| create | `create_subsidiaries(record)` |
| update | `update_subsidiaries(record_id, record)` |
| void | `void_subsidiaries(record_id)` |
| delete | `delete_subsidiaries(record_id)` |
| batch | `batch_subsidiaries(records, item_operation=)` |

### suppliers

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_suppliers(limit=, cursor=), list_all_suppliers(), iterate_suppliers()` |
| get | `get_suppliers(record_id)` |
| create | `create_suppliers(record)` |
| update | `update_suppliers(record_id, record)` |
| void | `void_suppliers(record_id)` |
| delete | `delete_suppliers(record_id)` |
| batch | `batch_suppliers(records, item_operation=)` |

### tax-rates

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_tax_rates(limit=, cursor=), list_all_tax_rates(), iterate_tax_rates()` |
| get | `get_tax_rates(record_id)` |
| create | `create_tax_rates(record)` |
| update | `update_tax_rates(record_id, record)` |
| void | `void_tax_rates(record_id)` |
| delete | `delete_tax_rates(record_id)` |
| batch | `batch_tax_rates(records, item_operation=)` |

### time-entries

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_time_entries(limit=, cursor=), list_all_time_entries(), iterate_time_entries()` |
| get | `get_time_entries(record_id)` |
| create | `create_time_entries(record)` |
| update | `update_time_entries(record_id, record)` |
| void | `void_time_entries(record_id)` |
| delete | `delete_time_entries(record_id)` |
| batch | `batch_time_entries(records, item_operation=)` |

### tracking-categories

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_tracking_categories(limit=, cursor=), list_all_tracking_categories(), iterate_tracking_categories()` |
| get | `get_tracking_categories(record_id)` |
| create | `create_tracking_categories(record)` |
| update | `update_tracking_categories(record_id, record)` |
| void | `void_tracking_categories(record_id)` |
| delete | `delete_tracking_categories(record_id)` |
| batch | `batch_tracking_categories(records, item_operation=)` |

### trial-balance

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_trial_balance(limit=, cursor=), list_all_trial_balance(), iterate_trial_balance()` |
| get | `get_trial_balance(record_id)` |
| create | `create_trial_balance(record)` |
| update | `update_trial_balance(record_id, record)` |
| void | `void_trial_balance(record_id)` |
| delete | `delete_trial_balance(record_id)` |
| batch | `batch_trial_balance(records, item_operation=)` |

### vendors

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_vendors(limit=, cursor=), list_all_vendors(), iterate_vendors()` |
| get | `get_vendors(record_id)` |
| create | `create_vendors(record)` |
| update | `update_vendors(record_id, record)` |
| void | `void_vendors(record_id)` |
| delete | `delete_vendors(record_id)` |
| batch | `batch_vendors(records, item_operation=)` |

### items

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_items(limit=, cursor=), list_all_items(), iterate_items()` |
| get | `get_items(record_id)` |
| create | `create_items(record)` |
| update | `update_items(record_id, record)` |
| void | `void_items(record_id)` |
| delete | `delete_items(record_id)` |
| batch | `batch_items(records, item_operation=)` |

### connections

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_connections(limit=, cursor=), list_all_connections(), iterate_connections()` |
| get | `get_connections(record_id)` |
| create | `create_connections(record)` |
| update | `update_connections(record_id, record)` |
| void | `void_connections(record_id)` |
| delete | `delete_connections(record_id)` |
| batch | `batch_connections(records, item_operation=)` |

### organisations

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_organisations(limit=, cursor=), list_all_organisations(), iterate_organisations()` |
| get | `get_organisations(record_id)` |
| create | `create_organisations(record)` |
| update | `update_organisations(record_id, record)` |
| void | `void_organisations(record_id)` |
| delete | `delete_organisations(record_id)` |
| batch | `batch_organisations(records, item_operation=)` |

### contacts

Operations: list, get, create, update, void, delete and batch.
Custom fields: lossless.

| Operation | Client method |
| --- | --- |
| list | `list_contacts(limit=, cursor=), list_all_contacts(), iterate_contacts()` |
| get | `get_contacts(record_id)` |
| create | `create_contacts(record)` |
| update | `update_contacts(record_id, record)` |
| void | `void_contacts(record_id)` |
| delete | `delete_contacts(record_id)` |
| batch | `batch_contacts(records, item_operation=)` |

## Platform endpoints this client also uses

| Endpoint | Purpose |
| --- | --- |
| POST /v1/platform/dispatch | Every resource operation above |
| GET /v1/platform/coverage | Live coverage list for all connectors |
| GET /v1/end-users, POST /v1/end-users | End users for hosted connect |
| POST /v1/auth-sessions | Hosted connect sessions |
| GET /v1/webhook-endpoints, POST /v1/webhook-endpoints | Webhook endpoints |
| GET /health | Service health |
