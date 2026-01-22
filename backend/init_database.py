"""Script to initialize database tables."""

from core.database import init_db, engine
from sqlalchemy import inspect


def check_tables():
    """Check if tables exist in the database."""
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    return existing_tables


def main():
    """Initialize database tables."""
    print("Checking existing tables...")
    existing_tables = check_tables()
    print(f"Existing tables: {existing_tables}")
    
    print("\nCreating database tables...")
    try:
        init_db()
        print("✅ Database tables created successfully!")
        
        # Verify tables were created
        new_tables = check_tables()
        print(f"\nTables in database: {new_tables}")
        
        expected_tables = ["users", "resumes", "analyses", "subscriptions", "companies", "job_postings"]
        for table in expected_tables:
            if table in new_tables:
                print(f"  ✅ {table}")
            else:
                print(f"  ⚠️  {table} (not found)")
                
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        raise


if __name__ == "__main__":
    main()








