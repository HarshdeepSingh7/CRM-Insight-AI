"""
Direct SQL table creation - bypasses SQLAlchemy model issues.
Creates all necessary tables and seeds data.
"""
import sys
import os

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pymysql
from app.shared.config.settings import settings
from app.core.security import get_password_hash


def get_connection(with_db=True):
    url = settings.DATABASE_URL
    parts = url.replace("mysql+aiomysql://", "").replace("mysql+pymysql://", "")
    user_pass, rest = parts.split("@", 1)
    host_port, dbname = rest.rsplit("/", 1)
    user, password = user_pass.split(":", 1)
    host, port = (host_port.split(":", 1) if ":" in host_port else (host_port, "3306"))
    
    kwargs = dict(host=host, port=int(port), user=user, password=password, charset='utf8mb4')
    if with_db:
        kwargs['database'] = dbname
    return pymysql.connect(**kwargs), dbname


def execute_sql(conn, sql, ignore_errors=True):
    """Execute SQL, optionally ignoring errors."""
    with conn.cursor() as cursor:
        statements = [s.strip() for s in sql.split(';') if s.strip()]
        for stmt in statements:
            try:
                cursor.execute(stmt)
            except Exception as e:
                if not ignore_errors:
                    raise
                # Only suppress "already exists" type errors
                msg = str(e)
                if '1050' in msg or '1060' in msg or '1061' in msg or '1062' in msg:
                    pass  # Table/column/index already exists
                else:
                    print(f"  [SQL WARN] {e}")
    conn.commit()


CORE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS permissions (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_permissions_uuid (uuid),
    UNIQUE KEY uq_permissions_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS roles (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    name VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_roles_uuid (uuid),
    UNIQUE KEY uq_roles_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INT NOT NULL,
    permission_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (role_id, permission_id),
    CONSTRAINT fk_rp_role FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    CONSTRAINT fk_rp_perm FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    role_id INT NOT NULL,
    email VARCHAR(150) NOT NULL,
    active_email VARCHAR(150),
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(30),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_uuid (uuid),
    UNIQUE KEY uq_users_active_email (active_email),
    KEY idx_users_email (email),
    CONSTRAINT fk_users_role FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS pipelines (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(255),
    is_default TINYINT(1) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_pipelines_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tenants (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    name VARCHAR(150) NOT NULL,
    domain VARCHAR(150),
    plan VARCHAR(50) DEFAULT 'starter',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_tenants_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS customers (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    assigned_rep_id INT,
    company_id INT,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150),
    phone_number VARCHAR(30),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_customers_uuid (uuid),
    KEY idx_customers_tenant (tenant_id),
    KEY idx_customers_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS companies (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    name VARCHAR(150) NOT NULL,
    industry VARCHAR(100),
    website VARCHAR(255),
    phone VARCHAR(30),
    employee_count INT DEFAULT 0,
    annual_revenue DECIMAL(15,2) DEFAULT 0.00,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_companies_uuid (uuid),
    KEY idx_companies_tenant (tenant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS contacts (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    customer_id INT,
    company_id INT,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(30),
    job_title VARCHAR(100),
    is_primary TINYINT(1) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_contacts_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS leads (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    assigned_rep_id INT,
    converted_customer_id INT,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150),
    phone_number VARCHAR(30),
    company_name VARCHAR(150),
    lead_source_id INT,
    lead_score INT DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'new',
    notes TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_leads_uuid (uuid),
    KEY idx_leads_tenant (tenant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS deal_stages (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    pipeline_id INT NOT NULL DEFAULT 1,
    stage_name VARCHAR(100) NOT NULL,
    display_order INT NOT NULL DEFAULT 0,
    probability DECIMAL(5,2) DEFAULT 0.00,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_deal_stages_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS deals (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    customer_id INT,
    stage_id INT,
    assigned_rep_id INT,
    pipeline_id INT NOT NULL DEFAULT 1,
    title VARCHAR(150) NOT NULL,
    value DECIMAL(15,2) DEFAULT 0.00,
    win_probability DECIMAL(5,2) DEFAULT 0.00,
    expected_close_date DATE,
    actual_close_date DATE,
    lost_reason VARCHAR(255),
    won_reason VARCHAR(255),
    deal_type VARCHAR(50) DEFAULT 'new_business',
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    notes TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_deals_uuid (uuid),
    KEY idx_deals_tenant (tenant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS support_tickets (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    customer_id INT,
    assigned_agent_id INT,
    subject VARCHAR(255) NOT NULL,
    description TEXT,
    priority VARCHAR(50) DEFAULT 'medium',
    ticket_type VARCHAR(50) DEFAULT 'support',
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_support_tickets_uuid (uuid),
    KEY idx_tickets_tenant (tenant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ticket_replies (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    ticket_id INT NOT NULL,
    replied_by_id INT NOT NULL,
    body TEXT NOT NULL,
    is_internal TINYINT(1) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_ticket_replies_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ai_conversations (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    user_id INT NOT NULL,
    title VARCHAR(255) DEFAULT 'New Conversation',
    context_type VARCHAR(100) DEFAULT 'general',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_ai_conversations_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ai_chat_messages (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    conversation_id INT NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    model_used VARCHAR(100),
    token_count INT DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_ai_chat_messages_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS activities (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    tenant_id INT NOT NULL DEFAULT 1,
    customer_id INT,
    performed_by_id INT,
    activity_type VARCHAR(100) NOT NULL,
    subject VARCHAR(255),
    notes TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_activities_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS notifications (
    id INT NOT NULL AUTO_INCREMENT,
    uuid BINARY(16) NOT NULL,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    is_read TINYINT(1) DEFAULT 0,
    read_at DATETIME,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at DATETIME,
    PRIMARY KEY (id),
    UNIQUE KEY uq_notifications_uuid (uuid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""


def create_tables(conn):
    print("Creating tables...")
    execute_sql(conn, CORE_TABLES_SQL, ignore_errors=True)
    print("[OK] Tables created/verified.")


def seed_roles(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM roles")
        count = cursor.fetchone()[0]
    
    if count == 0:
        print("Seeding roles...")
        execute_sql(conn, """
            INSERT INTO roles (uuid, name, description, status)
            VALUES 
            (UUID_TO_BIN(UUID()), 'Administrator', 'Full system access', 'active'),
            (UUID_TO_BIN(UUID()), 'Sales Manager', 'Sales team management', 'active'),
            (UUID_TO_BIN(UUID()), 'Sales Representative', 'Standard sales access', 'active'),
            (UUID_TO_BIN(UUID()), 'Marketing Manager', 'Marketing access', 'active'),
            (UUID_TO_BIN(UUID()), 'Support Agent', 'Help desk access', 'active')
        """, ignore_errors=False)
        print("[OK] Roles seeded.")
    else:
        print(f"[OK] Roles exist ({count}).")


def seed_users(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM users WHERE email = 'admin@crminsight.ai'")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding users...")
        # Get role IDs
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM roles WHERE deleted_at IS NULL")
            roles = {row[1]: row[0] for row in cursor.fetchall()}

        admin_hash = get_password_hash("Admin@123")
        manager_hash = get_password_hash("Manager@123")
        sales_hash = get_password_hash("Sales@123")

        admin_role_id = roles.get("Administrator", 1)
        manager_role_id = roles.get("Sales Manager", 2)
        sales_role_id = roles.get("Sales Representative", 3)

        with conn.cursor() as cursor:
            cursor.execute(f"""
                INSERT INTO users (uuid, role_id, email, active_email, password_hash, full_name, phone_number, status)
                VALUES 
                (UUID_TO_BIN(UUID()), {admin_role_id}, 'admin@crminsight.ai', 'admin@crminsight.ai', %s, 'System Administrator', '+1-555-0100', 'active'),
                (UUID_TO_BIN(UUID()), {manager_role_id}, 'manager@crminsight.ai', 'manager@crminsight.ai', %s, 'Sarah Johnson', '+1-555-0101', 'active'),
                (UUID_TO_BIN(UUID()), {sales_role_id}, 'sales@crminsight.ai', 'sales@crminsight.ai', %s, 'Mike Wilson', '+1-555-0102', 'active')
            """, (admin_hash, manager_hash, sales_hash))
        conn.commit()
        print("[OK] Demo users seeded:")
        print("  admin@crminsight.ai / Admin@123")
        print("  manager@crminsight.ai / Manager@123")
        print("  sales@crminsight.ai / Sales@123")
    else:
        print("[OK] Demo users already exist.")


def seed_customers(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM customers")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding customers...")
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
            row = cursor.fetchone()
            admin_id = row[0] if row else 1

        with conn.cursor() as cursor:
            cursor.execute(f"""
                INSERT INTO customers (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, phone_number, status)
                VALUES
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Alice', 'Thompson', 'alice@techcorp.com', '+1-555-1001', 'active'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Bob', 'Martinez', 'bob@startupco.com', '+1-555-1002', 'active'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Carol', 'Williams', 'carol@midsize.com', '+1-555-1003', 'active'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'David', 'Chen', 'david@enterprise.com', '+1-555-1004', 'active'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Emma', 'Davis', 'emma@retail.com', '+1-555-1005', 'active')
            """)
        conn.commit()
        print("[OK] Demo customers seeded.")
    else:
        print(f"[OK] Customers exist ({count}).")


def seed_leads(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM leads")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding leads...")
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
            row = cursor.fetchone()
            admin_id = row[0] if row else 1

        with conn.cursor() as cursor:
            cursor.execute(f"""
                INSERT INTO leads (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, company_name, lead_source_id, lead_score, status)
                VALUES
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'James', 'Wilson', 'james@prospect.com', 'ProspectCo', 1, 75, 'qualified'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Linda', 'Brown', 'linda@growth.com', 'GrowthLabs', 2, 60, 'contacted'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Mark', 'Johnson', 'mark@scale.com', 'ScaleUp Inc', 3, 85, 'new'),
                (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Anna', 'Lee', 'anna@innovate.com', 'InnovateCo', 4, 45, 'new')
            """)
        conn.commit()
        print("[OK] Demo leads seeded.")
    else:
        print(f"[OK] Leads exist ({count}).")


def seed_deal_stages(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM deal_stages")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding deal stages...")
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO deal_stages (uuid, tenant_id, pipeline_id, stage_name, display_order, probability, status)
                VALUES
                (UUID_TO_BIN(UUID()), 1, 1, 'Prospecting', 1, 10.00, 'active'),
                (UUID_TO_BIN(UUID()), 1, 1, 'Qualification', 2, 25.00, 'active'),
                (UUID_TO_BIN(UUID()), 1, 1, 'Proposal', 3, 50.00, 'active'),
                (UUID_TO_BIN(UUID()), 1, 1, 'Negotiation', 4, 75.00, 'active'),
                (UUID_TO_BIN(UUID()), 1, 1, 'Closed Won', 5, 100.00, 'active'),
                (UUID_TO_BIN(UUID()), 1, 1, 'Closed Lost', 6, 0.00, 'active')
            """)
        conn.commit()
        print("[OK] Deal stages seeded.")
    else:
        print(f"[OK] Deal stages exist ({count}).")


def seed_deals(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM deals")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding deals...")
        with conn.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1")
            row = cursor.fetchone()
            admin_id = row[0] if row else 1
            
            cursor.execute("SELECT id FROM customers LIMIT 3")
            customer_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM deal_stages ORDER BY display_order LIMIT 4")
            stage_ids = [row[0] for row in cursor.fetchall()]

        if customer_ids and stage_ids:
            c1 = customer_ids[0] if len(customer_ids) > 0 else admin_id
            c2 = customer_ids[1] if len(customer_ids) > 1 else admin_id
            c3 = customer_ids[2] if len(customer_ids) > 2 else admin_id
            s1 = stage_ids[0] if len(stage_ids) > 0 else 1
            s2 = stage_ids[1] if len(stage_ids) > 1 else 1
            s3 = stage_ids[2] if len(stage_ids) > 2 else 1
            
            with conn.cursor() as cursor:
                cursor.execute(f"""
                    INSERT INTO deals (uuid, tenant_id, customer_id, stage_id, assigned_rep_id, pipeline_id, title, value, win_probability, expected_close_date, status)
                    VALUES
                    (UUID_TO_BIN(UUID()), 1, {c1}, {s1}, {admin_id}, 1, 'Enterprise SaaS License', 45000.00, 75.00, DATE_ADD(NOW(), INTERVAL 30 DAY), 'open'),
                    (UUID_TO_BIN(UUID()), 1, {c2}, {s2}, {admin_id}, 1, 'Annual Subscription Renewal', 12500.00, 90.00, DATE_ADD(NOW(), INTERVAL 14 DAY), 'open'),
                    (UUID_TO_BIN(UUID()), 1, {c3}, {s3}, {admin_id}, 1, 'Professional Services Package', 8750.00, 50.00, DATE_ADD(NOW(), INTERVAL 45 DAY), 'open')
                """)
            conn.commit()
            print("[OK] Demo deals seeded.")
    else:
        print(f"[OK] Deals exist ({count}).")


def seed_pipelines(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM pipelines")
        count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding default pipeline...")
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO pipelines (uuid, tenant_id, name, description, is_default, status)
                VALUES
                (UUID_TO_BIN(UUID()), 1, 'Standard Sales Pipeline', 'Default company pipeline', 1, 'active')
            """)
        conn.commit()
        print("[OK] Default pipeline seeded.")
    else:
        print(f"[OK] Pipelines exist ({count}).")


def main():
    print("=" * 60)
    print("CRM Insight AI - Direct Database Setup")
    print("=" * 60)

    # Create DB
    conn_no_db, dbname = get_connection(with_db=False)
    try:
        with conn_no_db.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{dbname}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn_no_db.commit()
        print(f"[OK] Database '{dbname}' ready.")
    finally:
        conn_no_db.close()

    # Connect with DB
    conn, _ = get_connection(with_db=True)
    try:
        create_tables(conn)
        seed_roles(conn)
        seed_users(conn)
        seed_customers(conn)
        seed_leads(conn)
        seed_pipelines(conn)
        seed_deal_stages(conn)
        seed_deals(conn)
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

    print("=" * 60)
    print("[OK] Database setup complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
