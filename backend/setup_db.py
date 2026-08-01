"""
Direct database setup script using SQLAlchemy create_all.
This bypasses Alembic and creates all tables directly.
"""
import asyncio
import sys
import os

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pymysql
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.shared.config.settings import settings
from app.core.security import get_password_hash


def create_database_if_not_exists():
    """Create the MySQL database if it doesn't exist."""
    url = settings.DATABASE_URL
    parts = url.replace("mysql+aiomysql://", "").replace("mysql+pymysql://", "")
    user_pass, rest = parts.split("@", 1)
    host_port, dbname = rest.rsplit("/", 1)
    user, password = user_pass.split(":", 1)
    if ":" in host_port:
        host, port = host_port.split(":", 1)
        port = int(port)
    else:
        host = host_port
        port = 3306

    print(f"Connecting to MySQL at {host}:{port} as {user}...")
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        charset='utf8mb4'
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{dbname}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.commit()
        print(f"[OK] Database '{dbname}' ready.")
    finally:
        conn.close()


async def create_all_tables():
    """Create all tables using SQLAlchemy metadata."""
    # Import all models to register them
    from app.models.base import Base
    import app.models.domain  # noqa - registers all tables

    engine = create_async_engine(settings.DATABASE_URL, echo=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all, checkfirst=True)
    
    await engine.dispose()
    print("[OK] All tables created/verified.")


async def seed_data():
    """Seed demo roles and users."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Roles
            result = await session.execute(text("SELECT COUNT(*) FROM roles"))
            role_count = result.scalar()

            if role_count == 0:
                print("Seeding roles...")
                await session.execute(text("""
                    INSERT INTO roles (uuid, name, description, status, created_at, updated_at)
                    VALUES 
                    (UUID_TO_BIN(UUID()), 'Administrator', 'Full system access', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), 'Sales Manager', 'Sales team management', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), 'Sales Representative', 'Standard sales access', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), 'Marketing Manager', 'Marketing campaign access', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), 'Support Agent', 'Help desk access', 'active', NOW(), NOW())
                """))
                await session.commit()
                print("[OK] Roles seeded.")
            else:
                print(f"[OK] Roles already exist ({role_count}).")

            result = await session.execute(text("SELECT id, name FROM roles WHERE deleted_at IS NULL"))
            roles = {row[1]: row[0] for row in result.fetchall()}

            # Users
            result = await session.execute(text("SELECT COUNT(*) FROM users WHERE email = 'admin@crminsight.ai'"))
            user_count = result.scalar()

            if user_count == 0:
                print("Seeding demo users...")
                admin_hash = get_password_hash("Admin@123")
                manager_hash = get_password_hash("Manager@123")
                sales_hash = get_password_hash("Sales@123")

                admin_role_id = roles.get("Administrator", 1)
                manager_role_id = roles.get("Sales Manager", 2)
                sales_role_id = roles.get("Sales Representative", 3)

                await session.execute(text(f"""
                    INSERT INTO users (uuid, role_id, email, active_email, password_hash, full_name, phone_number, status, created_at, updated_at)
                    VALUES 
                    (UUID_TO_BIN(UUID()), {admin_role_id}, 'admin@crminsight.ai', 'admin@crminsight.ai', '{admin_hash}', 'System Administrator', '+1-555-0100', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), {manager_role_id}, 'manager@crminsight.ai', 'manager@crminsight.ai', '{manager_hash}', 'Sarah Johnson', '+1-555-0101', 'active', NOW(), NOW()),
                    (UUID_TO_BIN(UUID()), {sales_role_id}, 'sales@crminsight.ai', 'sales@crminsight.ai', '{sales_hash}', 'Mike Wilson', '+1-555-0102', 'active', NOW(), NOW())
                """))
                await session.commit()
                print("[OK] Demo users seeded:")
                print("  admin@crminsight.ai / Admin@123 (Administrator)")
                print("  manager@crminsight.ai / Manager@123 (Sales Manager)")
                print("  sales@crminsight.ai / Sales@123 (Sales Representative)")
            else:
                print("[OK] Demo users already exist.")

            # Customers
            result = await session.execute(text("SELECT COUNT(*) FROM customers"))
            cust_count = result.scalar()

            if cust_count == 0:
                print("Seeding demo customers...")
                result = await session.execute(text("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1"))
                admin_id = result.scalar()
                
                if admin_id:
                    await session.execute(text(f"""
                        INSERT INTO customers (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, phone, customer_type, status, created_at, updated_at)
                        VALUES
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Alice', 'Thompson', 'alice@techcorp.com', '+1-555-1001', 'enterprise', 'active', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Bob', 'Martinez', 'bob@startupco.com', '+1-555-1002', 'smb', 'active', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Carol', 'Williams', 'carol@midsize.com', '+1-555-1003', 'smb', 'active', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'David', 'Chen', 'david@enterprise.com', '+1-555-1004', 'enterprise', 'active', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Emma', 'Davis', 'emma@retail.com', '+1-555-1005', 'smb', 'active', NOW(), NOW())
                    """))
                    await session.commit()
                    print("[OK] Demo customers seeded.")
            else:
                print(f"[OK] Customers already exist ({cust_count}).")

            # Seed some demo deals/leads 
            result = await session.execute(text("SELECT COUNT(*) FROM leads"))
            leads_count = result.scalar()

            if leads_count == 0:
                result = await session.execute(text("SELECT id FROM users WHERE email = 'admin@crminsight.ai' LIMIT 1"))
                admin_id = result.scalar()
                if admin_id:
                    await session.execute(text(f"""
                        INSERT INTO leads (uuid, tenant_id, assigned_rep_id, first_name, last_name, email, lead_source, status, created_at, updated_at)
                        VALUES
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'James', 'Wilson', 'james@prospect.com', 'Website', 'new', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Linda', 'Brown', 'linda@growth.com', 'LinkedIn', 'qualified', NOW(), NOW()),
                        (UUID_TO_BIN(UUID()), 1, {admin_id}, 'Mark', 'Johnson', 'mark@scale.com', 'Referral', 'contacted', NOW(), NOW())
                    """))
                    await session.commit()
                    print("[OK] Demo leads seeded.")

        except Exception as e:
            await session.rollback()
            print(f"[WARN] Seed error: {e}")
        finally:
            await engine.dispose()


async def main_async():
    print("=" * 60)
    print("CRM Insight AI - Database Setup")
    print("=" * 60)

    try:
        create_database_if_not_exists()
    except Exception as e:
        print(f"[FAIL] Database creation failed: {e}")
        sys.exit(1)

    try:
        await create_all_tables()
    except Exception as e:
        print(f"[WARN] Table creation error: {e}")

    try:
        await seed_data()
    except Exception as e:
        print(f"[WARN] Seed error: {e}")

    print("=" * 60)
    print("[OK] Setup complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main_async())
