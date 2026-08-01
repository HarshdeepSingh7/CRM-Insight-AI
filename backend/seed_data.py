import pymysql
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

conn = pymysql.connect(host='localhost', user='root', password='harsh', database='crm_insight_db')
c = conn.cursor()

# Seed customers
c.execute("SELECT COUNT(*) FROM customers")
count = c.fetchone()[0]
if count == 0:
    c.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
    row = c.fetchone()
    admin_id = row[0] if row else 1
    c.execute(
        """INSERT INTO customers (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, phone_number, customer_type, lifecycle_stage, status) VALUES
        (UUID_TO_BIN(UUID()), 1, %s, 'Alice', 'Thompson', 'alice@techcorp.com', '+1-555-1001', 'enterprise', 'customer', 'active'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Bob', 'Martinez', 'bob@startupco.com', '+1-555-1002', 'smb', 'customer', 'active'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Carol', 'Williams', 'carol@midsize.com', '+1-555-1003', 'smb', 'lead', 'active'),
        (UUID_TO_BIN(UUID()), 1, %s, 'David', 'Chen', 'david@enterprise.com', '+1-555-1004', 'enterprise', 'customer', 'active'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Emma', 'Davis', 'emma@retail.com', '+1-555-1005', 'smb', 'prospect', 'active')""",
        (admin_id, admin_id, admin_id, admin_id, admin_id)
    )
    conn.commit()
    print("Customers seeded OK")
else:
    print(f"Customers exist: {count}")

# Seed leads
c.execute("SELECT COUNT(*) FROM leads")
count = c.fetchone()[0]
if count == 0:
    c.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
    row = c.fetchone()
    admin_id = row[0] if row else 1
    c.execute(
        """INSERT INTO leads (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, company_name, lead_source, lead_score, status) VALUES
        (UUID_TO_BIN(UUID()), 1, %s, 'James', 'Wilson', 'james@prospect.com', 'ProspectCo', 'Website', 75, 'qualified'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Linda', 'Brown', 'linda@growth.com', 'GrowthLabs', 'LinkedIn', 60, 'contacted'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Mark', 'Johnson', 'mark@scale.com', 'ScaleUp Inc', 'Referral', 85, 'new'),
        (UUID_TO_BIN(UUID()), 1, %s, 'Anna', 'Lee', 'anna@innovate.com', 'InnovateCo', 'Event', 45, 'new')""",
        (admin_id, admin_id, admin_id, admin_id)
    )
    conn.commit()
    print("Leads seeded OK")
else:
    print(f"Leads exist: {count}")

# Seed deal stages
c.execute("SELECT COUNT(*) FROM deal_stages")
count = c.fetchone()[0]
if count == 0:
    c.execute("""INSERT INTO deal_stages (uuid, tenant_id, pipeline_id, name, position, probability, status) VALUES
        (UUID_TO_BIN(UUID()), 1, 1, 'Prospecting', 1, 10.00, 'active'),
        (UUID_TO_BIN(UUID()), 1, 1, 'Qualification', 2, 25.00, 'active'),
        (UUID_TO_BIN(UUID()), 1, 1, 'Proposal', 3, 50.00, 'active'),
        (UUID_TO_BIN(UUID()), 1, 1, 'Negotiation', 4, 75.00, 'active'),
        (UUID_TO_BIN(UUID()), 1, 1, 'Closed Won', 5, 100.00, 'active'),
        (UUID_TO_BIN(UUID()), 1, 1, 'Closed Lost', 6, 0.00, 'active')
    """)
    conn.commit()
    print("Deal stages seeded OK")
else:
    print(f"Deal stages exist: {count}")

# Seed deals
c.execute("SELECT COUNT(*) FROM deals")
count = c.fetchone()[0]
if count == 0:
    c.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
    row = c.fetchone()
    admin_id = row[0] if row else 1
    c.execute("SELECT id FROM customers LIMIT 3")
    cust_ids = [r[0] for r in c.fetchall()]
    c.execute("SELECT id FROM deal_stages ORDER BY position LIMIT 4")
    stage_ids = [r[0] for r in c.fetchall()]
    if cust_ids and stage_ids:
        c.execute(
            """INSERT INTO deals (uuid, tenant_id, customer_id, stage_id, assigned_rep_id, title, value, probability, close_date, status) VALUES
            (UUID_TO_BIN(UUID()), 1, %s, %s, %s, 'Enterprise SaaS License', 45000.00, 75.00, DATE_ADD(NOW(), INTERVAL 30 DAY), 'open'),
            (UUID_TO_BIN(UUID()), 1, %s, %s, %s, 'Annual Subscription Renewal', 12500.00, 90.00, DATE_ADD(NOW(), INTERVAL 14 DAY), 'open'),
            (UUID_TO_BIN(UUID()), 1, %s, %s, %s, 'Professional Services Package', 8750.00, 50.00, DATE_ADD(NOW(), INTERVAL 45 DAY), 'open')""",
            (
                cust_ids[0] if len(cust_ids) > 0 else 1, stage_ids[0] if len(stage_ids) > 0 else 1, admin_id,
                cust_ids[1] if len(cust_ids) > 1 else 1, stage_ids[1] if len(stage_ids) > 1 else 1, admin_id,
                cust_ids[2] if len(cust_ids) > 2 else 1, stage_ids[2] if len(stage_ids) > 2 else 1, admin_id,
            )
        )
        conn.commit()
        print("Deals seeded OK")
else:
    print(f"Deals exist: {count}")

# Show all tables
c.execute("SHOW TABLES")
tables = [r[0] for r in c.fetchall()]
print("\nAll tables in DB:")
for t in sorted(tables):
    c.execute(f"SELECT COUNT(*) FROM {t}")
    cnt = c.fetchone()[0]
    print(f"  {t}: {cnt} rows")

conn.close()
print("\nDatabase setup complete!")
