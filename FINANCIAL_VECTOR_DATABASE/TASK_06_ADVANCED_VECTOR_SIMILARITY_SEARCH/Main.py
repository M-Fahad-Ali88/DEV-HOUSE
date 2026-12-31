"""
TASK 06: ADVANCED VECTOR SIMILARITY SEARCH

Project: Financial Vector Database

OBJECTIVES:
1. Implement Euclidean distance.
2. Implement Cosine distance.
3. Implement Inner Product.
4. Retrieve the five nearest financial records.
5. Compare similarity scores across different metrics.
6. Understand how different metrics affect search rankings.

SIMILARITY METRICS:

1. EUCLIDEAN DISTANCE:
   - PostgreSQL operator: <->
   - Measures straight-line distance.
   - Smaller values indicate closer vectors.

2. COSINE DISTANCE:
   - PostgreSQL operator: <=>
   - Measures directional similarity.
   - Smaller values indicate more similar directions.

3. INNER PRODUCT:
   - PostgreSQL operator: <#>
   - Measures the dot product.
   - PostgreSQL returns the negative inner product.
   - Python negates the result for readability.

QUERY CONFIGURATION:
- Vector dimensions: 4
- Records stored: 24,800
- Results per metric: 5

FINAL RESULTS:
- Euclidean search: SUCCESS
- Cosine search: SUCCESS
- Inner product search: SUCCESS
- Database connection: CLOSED

STATUS: TASK 06 COMPLETED
"""
import psycopg
from pgvector.psycopg import register_vector
from pgvector import Vector
from getpass import getpass


DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "financial_vectors",
    "user": "etl_user",
    "password": getpass("Enter PostgreSQL password: ")
}

QUERY_VECTOR = Vector([-1.46, -0.42, -0.61, -0.40])


def display_results(title, query, params):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    with connection.cursor() as cursor:
        cursor.execute(query, params)

        for symbol, trade_date, score in cursor.fetchall():
            print(
                f"Symbol: {symbol:<10} "
                f"Date: {trade_date} "
                f"Score: {score:.6f}"
            )


connection = None

try:
    connection = psycopg.connect(**DB_CONFIG)
    register_vector(connection)

    print("\n[PASS] PostgreSQL connection successful")
    print("[PASS] pgvector registered")

    l2_query = """
        SELECT symbol, trade_date, embedding <-> %s AS distance
        FROM financial_records
        ORDER BY embedding <-> %s
        LIMIT 5;
    """

    display_results(
        "EUCLIDEAN DISTANCE (L2)",
        l2_query,
        (QUERY_VECTOR, QUERY_VECTOR)
    )

    cosine_query = """
        SELECT symbol, trade_date, embedding <=> %s AS distance
        FROM financial_records
        ORDER BY embedding <=> %s
        LIMIT 5;
    """

    display_results(
        "COSINE DISTANCE",
        cosine_query,
        (QUERY_VECTOR, QUERY_VECTOR)
    )

    inner_product_query = """
        SELECT symbol, trade_date,
               -(embedding <#> %s) AS inner_product
        FROM financial_records
        ORDER BY embedding <#> %s
        LIMIT 5;
    """

    display_results(
        "INNER PRODUCT",
        inner_product_query,
        (QUERY_VECTOR, QUERY_VECTOR)
    )

    print("\n[PASS] All similarity searches completed")

except Exception as error:
    print(f"\n[ERROR] {error}")

finally:
    if connection is not None and not connection.closed:
        connection.close()
        print("[INFO] Database connection closed")
