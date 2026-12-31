
import math
import psycopg

from getpass import getpass
from pgvector.psycopg import register_vector
from pgvector import Vector


DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "financial_vectors",
    "user": "etl_user"
}


def get_number(feature_name):

    while True:

        try:
            value = float(input(f"Enter {feature_name}: "))

            if not math.isfinite(value):
                print("[ERROR] Enter a valid finite number.")
                continue

            return value

        except ValueError:
            print("[ERROR] Please enter a numeric value.")


def get_top_k():

    while True:

        try:
            value = int(input("\nNumber of similar records (1-100): "))

            if 1 <= value <= 100:
                return value

            print("[ERROR] Enter a value between 1 and 100.")

        except ValueError:
            print("[ERROR] Please enter a whole number.")


def get_standardization_parameters(cursor):

    cursor.execute("""
        SELECT
            AVG(daily_return),
            STDDEV_SAMP(daily_return),

            AVG(volume_change),
            STDDEV_SAMP(volume_change),

            AVG(price_vs_ma5),
            STDDEV_SAMP(price_vs_ma5),

            AVG(volatility_5d),
            STDDEV_SAMP(volatility_5d)

        FROM financial_records;
    """)

    values = cursor.fetchone()

    means = [
        values[0],
        values[2],
        values[4],
        values[6]
    ]

    standard_deviations = [
        values[1],
        values[3],
        values[5],
        values[7]
    ]

    if any(
        value is None or value == 0
        for value in standard_deviations
    ):
        raise ValueError(
            "Invalid feature standardization parameters."
        )

    return means, standard_deviations


def standardize_features(features, means, standard_deviations):

    standardized = []

    for value, mean_value, std_value in zip(
        features, means, standard_deviations
    ):

        standardized.append(
            (value - mean_value) / std_value
        )

    return standardized


def search_similar_records(cursor, query_vector, top_k):

    query = """
        SELECT
            symbol,
            trade_date,
            price,
            daily_return,
            volume_change,
            price_vs_ma5,
            volatility_5d,
            embedding <-> %s AS distance

        FROM financial_records

        ORDER BY embedding <-> %s

        LIMIT %s;
    """

    cursor.execute(
        query,
        (query_vector, query_vector, top_k)
    )

    return cursor.fetchall()


def display_results(results):

    print("\n" + "=" * 75)
    print("SIMILAR FINANCIAL RECORDS")
    print("=" * 75)

    if not results:
        print("[INFO] No records found.")
        return

    for rank, record in enumerate(results, start=1):

        symbol = record[0]
        trade_date = record[1]
        price = record[2]
        daily_return = record[3]
        volume_change = record[4]
        price_vs_ma5 = record[5]
        volatility = record[6]
        distance = record[7]

        print(f"\nRank: {rank}")
        print(f"Symbol: {symbol}")
        print(f"Trade Date: {trade_date}")
        print(f"Price: {price:.4f}")
        print(f"Daily Return: {daily_return:.6f}")
        print(f"Volume Change: {volume_change:.6f}")
        print(f"Price vs MA5: {price_vs_ma5:.6f}")
        print(f"Volatility 5D: {volatility:.6f}")
        print(f"Euclidean Distance: {distance:.6f}")

        print("-" * 75)


def display_execution_plan(cursor, query_vector, top_k):

    print("\n" + "=" * 75)
    print("QUERY EXECUTION PLAN")
    print("=" * 75)

    query = """
        EXPLAIN
        SELECT symbol, trade_date
        FROM financial_records
        ORDER BY embedding <-> %s
        LIMIT %s;
    """

    cursor.execute(query, (query_vector, top_k))

    plan = [row[0] for row in cursor.fetchall()]

    for line in plan:
        print(line)

    index_used = any(
        "Index Scan using financial_records_hnsw_idx" in line
        or "Index Scan using financial_records_ivfflat_idx" in line
        for line in plan
    )

    if index_used:
        print("\n[PASS] Vector index is being used.")
    else:
        print("\n[INFO] Query planner selected another execution plan.")


def main():

    print("=" * 75)
    print("FINANCIAL VECTOR SEARCH APPLICATION")
    print("=" * 75)

    password = getpass("Enter PostgreSQL password: ")

    DB_CONFIG["password"] = password

    try:

        with psycopg.connect(**DB_CONFIG) as connection:

            register_vector(connection)

            print("\n[PASS] PostgreSQL connection successful")
            print("[PASS] pgvector registered")

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM financial_records;
                """)

                total_records = cursor.fetchone()[0]

                if total_records == 0:
                    raise ValueError("Database contains no records.")

                print(f"[INFO] Available records: {total_records}")

                print("\nEnter your financial features.")

                features = [
                    get_number("Daily Return"),
                    get_number("Volume Change"),
                    get_number("Price vs MA5"),
                    get_number("Volatility 5D")
                ]

                top_k = get_top_k()

                print("\n[INFO] Loading standardization parameters...")

                means, standard_deviations = (
                    get_standardization_parameters(cursor)
                )

                print("[PASS] Standardization parameters loaded")

                standardized_features = standardize_features(
                    features,
                    means,
                    standard_deviations
                )

                query_vector = Vector(standardized_features)

                print("\n" + "=" * 75)
                print("GENERATED FINANCIAL VECTOR")
                print("=" * 75)

                print("Original features:", features)
                print("Standardized vector:", standardized_features)
                print("Vector dimensions:", len(standardized_features))

                # Use the best tested settings from Task 08.
                cursor.execute("SET hnsw.ef_search = 10")
                cursor.execute("SET ivfflat.probes = 2")

                print("\n[PASS] Vector search settings configured")

                results = search_similar_records(
                    cursor,
                    query_vector,
                    top_k
                )

                display_results(results)

                display_execution_plan(
                    cursor,
                    query_vector,
                    top_k
                )

                print("\n" + "=" * 75)
                print("APPLICATION SUMMARY")
                print("=" * 75)

                print(f"Database records: {total_records}")
                print(f"Results retrieved: {len(results)}")
                print("Distance metric: Euclidean (L2)")
                print("Vector dimensions: 4")

                print("\n[PASS] FINANCIAL VECTOR SEARCH COMPLETED")

    except Exception as error:

        print(f"\n[ERROR] {error}")
        print("[INFO] Check PostgreSQL connection and input values.")


if __name__ == "__main__":
    main()
