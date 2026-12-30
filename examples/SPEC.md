# Shared rules
All dates are UTC.
Money is stored in cents.
Never log a customer email.
Every change needs a test.

# Billing
Invoices are created on the first of the month.
A failed charge is retried twice.
After the second failure the account is paused.
Refunds go through the refund route only.
A refund needs the owner's yes above 100.

# Sign-in
Passwords are never stored.
Sessions last 12 hours.
A new device asks for a code.
Lockout starts after five wrong codes.

# Reports
Reports run at 02:00 UTC.
A report is cut at 10000 rows.
The CSV header row is fixed.
Totals are rounded half up.
