
import psycopg
from pgvector.psycopg import register_vector
from pgvector import Vector
from getpass import getpass
from time import perf_counter
from statistics import median


DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "financial_vectors",
    "user": "etl_user",
    "password": getpass("Enter PostgreSQL password: ")
}

QUERY_VECTOR = Vector([-1.46, -0.42, -0.61, -0.40])

SEARCH_QUERY = """
    SELECT
        symbol,
        trade_date,
        embedding <-> %s AS distance
    FROM financial_records
    ORDER BY embedding <-> %s
    LIMIT 5;
"""

REPEAT_COUNT = 10


def execute_search(cursor):
    cursor.execute(SEARCH_QUERY, (QUERY_VECTOR, QUERY_VECTOR))
    return cursor.fetchall()


def get_plan(cursor):
    cursor.execute(
        "EXPLAIN ANALYZE " + SEARCH_QUERY,
        (QUERY_VECTOR, QUERY_VECTOR)
    )

    return [row[0] for row in cursor.fetchall()]


def benchmark(connection, name, setup_commands):
    savepoint = "benchmark_test" 

    with connection.cursor() as cursor:
        cursor.execute(f"SAVEPOINT {savepoint}")

        try:
            for command in setup_commands:
                cursor.execute(command)

            plan = get_plan(cursor)

            execute_search(cursor)

            timings = []
            results = []

            for _ in range(REPEAT_COUNT):
                start = perf_counter()
                results = execute_search(cursor)
                end = perf_counter()

                timings.append((end - start) * 1000)

            average_time = sum(timings) / len(timings)
            median_time = median(timings)

            print("\n" + "=" * 65)
            print(name)
            print("=" * 65)

            print(f"Average time: {average_time:.4f} ms")
            print(f"Median time:  {median_time:.4f} ms")

            print("\nExecution plan:")

            for line in plan:
                if (
                    "Index Scan" in line
                    or "Seq Scan" in line
                    or "Execution Time" in line
                    or "Sort" in line
                ):
                    print(line.strip())

            print("\nNearest records:")

            for symbol, trade_date, distance in results:
                print(
                    f"{symbol:<10} "
                    f"{trade_date} "
                    f"Distance: {distance:.6f}"
                )

            return {
                "results": results,
                "average": average_time,
                "median": median_time
            }

        finally:
            cursor.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
            cursor.execute(f"RELEASE SAVEPOINT {savepoint}")


def calculate_recall(exact_results, approximate_results):
    exact_ids = {
        (row[0], row[1])
        for row in exact_results
    }

    approximate_ids = {
        (row[0], row[1])
        for row in approximate_results
    }

    matches = len(exact_ids.intersection(approximate_ids))

    return (matches / 5) * 100


connection = None

try:
    connection = psycopg.connect(**DB_CONFIG)
    register_vector(connection)

    print("\n[PASS] PostgreSQL connection successful")
    print("[PASS] pgvector registered")
    print(f"[INFO] Records in dataset: 24800")
    print(f"[INFO] Benchmark repetitions: {REPEAT_COUNT}")

    exact = benchmark(
        connection,
        "EXACT VECTOR SEARCH",
        [
            "SET LOCAL enable_indexscan = off",
            "SET LOCAL enable_bitmapscan = off",
            "SET LOCAL enable_seqscan = on"
        ]
    )

    hnsw = benchmark(
        connection,
        "HNSW VECTOR SEARCH",
        [
            "DROP INDEX financial_records_ivfflat_idx",
            "SET LOCAL enable_seqscan = off",
            "SET LOCAL hnsw.ef_search = 40"
        ]
    )

    ivfflat = benchmark(
        connection,
        "IVFFLAT VECTOR SEARCH",
        [
            "DROP INDEX financial_records_hnsw_idx",
            "SET LOCAL enable_seqscan = off",
            "SET LOCAL ivfflat.probes = 1"
        ]
    )

    hnsw_recall = calculate_recall(
        exact["results"],
        hnsw["results"]
    )

    ivfflat_recall = calculate_recall(
        exact["results"],
        ivfflat["results"]
    )

    print("\n" + "=" * 65)
    print("FINAL PERFORMANCE COMPARISON")
    print("=" * 65)

    print(f"Exact search:   {exact['average']:.4f} ms")
    print(f"HNSW search:    {hnsw['average']:.4f} ms")
    print(f"IVFFlat search: {ivfflat['average']:.4f} ms")

    print("\nRECALL@5")
    print(f"HNSW recall:    {hnsw_recall:.2f}%")
    print(f"IVFFlat recall: {ivfflat_recall:.2f}%")

    print("\n[PASS] All benchmarks completed")
    print("[INFO] Index changes rolled back")
    print("[INFO] Both original indexes are preserved")

except Exception as error:
    print(f"\n[ERROR] {error}")

finally:
    if connection is not None:
        if not connection.closed:
            connection.rollback()
            connection.close()

        print("[INFO] Database connection closed")
