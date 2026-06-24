import os
import sys
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

# Add the parent directory to the path so we can import 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app.config import settings
    database_url = settings.database_url
except Exception as e:
    # Fallback to direct reading or default
    database_url = "postgresql://postgres:postgres@127.0.0.1:5433/attendance_tracking"

print(f"Connecting to database: {database_url}")
engine = create_engine(database_url)
Session = sessionmaker(bind=engine)
session = Session()

try:
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print("\n--- DATABASE TABLES ---")
    if not tables:
        print("No tables found in the database.")
    
    for table_name in tables:
        print(f"\n==========================================")
        print(f"TABLE: {table_name}")
        print(f"==========================================")
        
        # Get columns
        columns = inspector.get_columns(table_name)
        print("Columns:")
        for col in columns:
            col_type = str(col['type'])
            nullable = "NULL" if col.get('nullable', True) else "NOT NULL"
            default = f" DEFAULT {col.get('default')}" if col.get('default') is not None else ""
            print(f"  - {col['name']}: {col_type} ({nullable}){default}")
            
        # Get primary keys
        pk = inspector.get_pk_constraint(table_name)
        if pk and pk.get('constrained_columns'):
            print(f"Primary Key: {', '.join(pk['constrained_columns'])}")
            
        # Get foreign keys
        fks = inspector.get_foreign_keys(table_name)
        if fks:
            print("Foreign Keys:")
            for fk in fks:
                print(f"  - {', '.join(fk['constrained_columns'])} -> {fk['referred_table']}.{', '.join(fk['referred_columns'])}")

        # Get row count
        count_res = session.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
        print(f"\nTotal Rows: {count_res}")
        
        # Get sample rows
        if count_res > 0:
            print("\nSample Rows (up to 5):")
            rows = session.execute(text(f"SELECT * FROM {table_name} LIMIT 5")).fetchall()
            # Fetch column headers
            headers = [col['name'] for col in columns]
            
            # Print headers and rows
            print(" | ".join(headers))
            print("-" * 50)
            for row in rows:
                row_str_parts = []
                for val in row:
                    # truncate long representation (e.g. vector embedding)
                    val_str = str(val)
                    if len(val_str) > 30:
                        val_str = val_str[:27] + "..."
                    row_str_parts.append(val_str)
                print(" | ".join(row_str_parts))
        else:
            print("No rows in this table.")
            
except Exception as e:
    print(f"Error reading database: {e}", file=sys.stderr)
finally:
    session.close()
