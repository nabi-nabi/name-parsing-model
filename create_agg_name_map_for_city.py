import psycopg2
from db_config import DB_CONFIG

# Get user input for city_id
city_id = input("Enter the city_id: ").strip()

try:
    # Connect to atlantis and get schema
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # Query to get schema name
    cur.execute("SELECT schema FROM swarm.cities WHERE city_id = %s;", (city_id,))
    result = cur.fetchone()
    if not result:
        raise ValueError(f"No schema found for city_id {city_id}")
    schema_name = result[0]
    print(f"Schema for city_id {city_id} is {schema_name}")

    # Create table in the specified schema

    table_name = f"{schema_name}.name_map_outputs"
    cur.execute(f"DROP TABLE IF EXISTS {table_name};")

    sql = f"""
    CREATE TABLE {table_name} AS
    WITH labeled AS (
        SELECT
            ae.id AS event_id,
            ae.raw_identities AS input,
            jsonb_array_length(ae.raw_identities) AS raw_identity_count,
            ia.name_map
        FROM platform.assessments_event ae
        JOIN platform.identity_assessments ia
          ON ia.event_id = ae.id
         AND ia.city_id  = %s
         AND ae.city_id  = %s
    )
    SELECT
        event_id,
        input,
        raw_identity_count,
        input->0->>'name' AS name1,
        input->1->>'name' AS name2,
        CONCAT(input->0->>'name', ' ', input->1->>'name') AS combined_name,
        JSONB_BUILD_OBJECT(
            'joint_name_map',
            JSONB_BUILD_OBJECT(
                'name_maps',
                JSONB_AGG(ia.name_map ORDER BY ia.name_map ->> 'full_name')
            )
        ) AS output
    FROM labeled AS ia
    GROUP BY event_id, input, raw_identity_count;
    """

    cur.execute(sql, (city_id, city_id))
    conn.commit()
    print(f"Table created successfully as {table_name}.")

except Exception as e:
    print("Failed to create table:", e)

cur.close()
conn.close()
