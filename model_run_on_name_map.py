import psycopg2
from psycopg2.extras import Json, execute_batch
import pandas as pd

from db_config import DB_CONFIG
from run_model import run

# Get user input for city_id
city_id = input("Enter city_id: ").strip()

try:
    # Connect to DB and fetch schema name
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute("SELECT schema FROM swarm.cities WHERE city_id = %s;", (city_id,))
    result = cur.fetchone()
    if not result:
        raise ValueError(f"No schema found for city_id {city_id}")
    schema = result[0]

    print(f"Schema found: {schema}")

    # Read input data from that city's name_map_outputs table
    input_table = f"{schema}.name_map_outputs"
    table_name_only = "name_map_outputs"

    cur.execute("""
        SELECT EXISTS (
            SELECT 1 
            FROM information_schema.tables 
            WHERE table_schema = %s AND table_name = %s
        );
    """, (schema, table_name_only))

    table_exists = cur.fetchone()[0]

    if not table_exists:
        print(f"Table {input_table} does not exist.")
        cur.close()
        conn.close()
        exit(1)


    query = f"SELECT * FROM {input_table}"
    
    df = pd.read_sql(query, conn)

    print("Table scanned!")

    # Apply model
    df["model_output"] = df["combined_name"].apply(run)
    print("Model applied!")

    # Create output table
    output_table = f"{schema}.name_maps_model_outputs"
    cur.execute(f"DROP TABLE IF EXISTS {output_table};")
    print(f"Dropped table if exists: {output_table}")

    output_table = f"{schema}.name_maps_model_outputs"
    cur.execute(f"""
        CREATE TABLE {output_table} (
            event_id INTEGER,
            input JSONB,
            raw_identity_count INTEGER,
            combined_name TEXT,
            output JSONB,
            model_output JSONB
        )
    """)
    conn.commit()
    print(f"Created table {output_table}")


    # Rows to insert
    rows_to_insert = [
        (
            row["event_id"],
            Json(row["input"]),
            row["raw_identity_count"],
            row["combined_name"],
            Json(row["output"]),
            Json(row["model_output"])
        )
        for _, row in df.iterrows()
    ]

    # Insert query
    insert_query = f"""
        INSERT INTO {output_table} (
            event_id, input, raw_identity_count, combined_name, output, model_output
        ) VALUES (%s, %s, %s, %s, %s, %s)
    """

    # Batch insert
    execute_batch(cur, insert_query, rows_to_insert, page_size=100)

    conn.commit()
    print("Data inserted successfully")

except Exception as e:
    print("Error:", e)

cur.close()
conn.close()
