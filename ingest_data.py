import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert

import os
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(f"postgresql://postgres:{os.getenv("DB_PASSWORD")}@localhost:5432/impact_db")

def upload_incremental_data(file_path):
    df = pd.read_csv(file_path)
    
    # Clean column names to match the database exactly
    df.columns = [c.lower().replace(' ', '_').replace('/', '_') for c in df.columns]

    with engine.connect() as conn:
        for index, row in df.iterrows():
            # This logic performs the "Upsert"
            stmt = insert(beneficiary_profiles_table).values(row.to_dict())
            on_conflict_stmt = stmt.on_conflict_do_update(
                index_elements=['ivf_id'],
                set_=row.to_dict()
            )
            conn.execute(on_conflict_stmt)
            
    print(f"Update Complete: Processed {len(df)} records from {file_path}.")

# To use: upload_incremental_data('daily_update_source7.csv')