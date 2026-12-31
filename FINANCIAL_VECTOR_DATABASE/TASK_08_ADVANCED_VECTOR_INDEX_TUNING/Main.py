
import psycopg
from pgvector.psycopg import register_vector
from getpass import getpass
from time import perf_counter
from statistics import mean, median


DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "financial_vectors",
    "user": "etl_user"
}

HNSW_VALUES = [10, 20, 40, 80, 160]
IVFFLAT_VALUES = [1, 2, 5, 10, 25]

REPETITIONS = 3
TOP_K = 5

SEARCH_QUERY = """
SELECT symbol, trade_date
FROM financial_records
ORDER BY embedding <-> %s
LIMIT 5;
"""


def get_results(cursor, query_vector):
    start = perf_counter()

    cursor.execute(SEARCH_QUERY, (query_vector,))
    results = cursor.fetchall()

    elapsed = (perf_counter() - start) * 1000

    return results, elapsed


def calculate_recall(exact_results, approximate_results):
    exact_set = set(exact_results)
    approximate_set = set(approximate_results)

    return len(exact_set.intersection(approximate_set))


def run_exact_search(connection, query_vectors):
    exact_results = []
    timings = []

    with connection.cursor() as cursor:

        cursor.execute("SAVEPOINT exact_test")

        cursor.execute("SET LOCAL enable_indexscan = off")
        cursor.execute("SET LOCAL enable_bitmapscan = off")
        cursor.execute("SET LOCAL enable_seqscan = on")

        for vector in query_vectors:

            # Warm-up
            get_results(cursor, vector)

            query_result = None

            for _ in range(REPETITIONS):
                query_result, elapsed = get_results(
                    cursor, vector
                )
                timings.append(elapsed)

            exact_results.append(query_result)

        cursor.execute("ROLLBACK TO SAVEPOINT exact_test")
        cursor.execute("RELEASE SAVEPOINT exact_test")

    return exact_results, timings


def run_approximate_test(
    connection,
    query_vectors,
    exact_results,
    index_type,
    parameter
):
    timings = []
    total_correct = 0
    total_expected = len(query_vectors) * TOP_K
    plan = []

    with connection.cursor() as cursor:

        cursor.execute("SAVEPOINT tuning_test")

        if index_type == "HNSW":

            cursor.execute(
                "DROP INDEX financial_records_ivfflat_idx"
            )

            cursor.execute("SET LOCAL enable_seqscan = off")
            cursor.execute(
                f"SET LOCAL hnsw.ef_search = {parameter}"
            )

        else:

            cursor.execute(
                "DROP INDEX financial_records_hnsw_idx"
            )

            cursor.execute("SET LOCAL enable_seqscan = off")
            cursor.execute(
                f"SET LOCAL ivfflat.probes = {parameter}"
            )

        # Capture execution plan for the first query
        cursor.execute(
            "EXPLAIN " + SEARCH_QUERY,
            (query_vectors[0],)
        )

        plan = [row[0] for row in cursor.fetchall()]

        for index, vector in enumerate(query_vectors):

            # Warm-up
            get_results(cursor, vector)

            approximate_result = None

            for _ in range(REPETITIONS):

                approximate_result, elapsed = get_results(
                    cursor, vector
                )

                timings.append(elapsed)

            total_correct += calculate_recall(
                exact_results[index],
                approximate_result
            )

        recall = (total_correct / total_expected) * 100

        cursor.execute("ROLLBACK TO SAVEPOINT tuning_test")
        cursor.execute("RELEASE SAVEPOINT tuning_test")

    return {
        "average": mean(timings),
        "median": median(timings),
        "recall": recall,
        "plan": plan
    }


def main():

    print("=" * 65)
    print("ADVANCED VECTOR INDEX TUNING")
    print("=" * 65)

    password = getpass("Enter PostgreSQL password: ")

    DB_CONFIG["password"] = password

    try:

        with psycopg.connect(**DB_CONFIG) as connection:

            register_vector(connection)

            print("\n[PASS] PostgreSQL connection successful")
            print("[PASS] pgvector registered")

            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT COUNT(*) FROM financial_records"
                )

                total_records = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT DISTINCT ON (symbol) embedding
                    FROM financial_records
                    ORDER BY symbol, trade_date
                    LIMIT 10;
                """)

                query_vectors = [
                    row[0] for row in cursor.fetchall()
                ]

            print(f"[INFO] Stored records: {total_records}")
            print(
                f"[INFO] Query vectors: {len(query_vectors)}"
            )
            print(f"[INFO] Top K: {TOP_K}")
            print(f"[INFO] Repetitions: {REPETITIONS}")

            if len(query_vectors) == 0:
                raise ValueError("No query vectors found.")

            print("\n" + "=" * 65)
            print("EXACT SEARCH BASELINE")
            print("=" * 65)

            exact_results, exact_timings = run_exact_search(
                connection,
                query_vectors
            )

            exact_average = mean(exact_timings)

            print(
                f"Average search time: {exact_average:.4f} ms"
            )

            print(
                f"Median search time: {median(exact_timings):.4f} ms"
            )

            print("\n" + "=" * 65)
            print("HNSW PARAMETER TUNING")
            print("=" * 65)

            hnsw_results = []

            for value in HNSW_VALUES:

                result = run_approximate_test(
                    connection,
                    query_vectors,
                    exact_results,
                    "HNSW",
                    value
                )

                hnsw_results.append((value, result))

                speedup = exact_average / result["average"]

                print(f"\nef_search = {value}")
                print(
                    f"Average time: {result['average']:.4f} ms"
                )
                print(
                    f"Median time: {result['median']:.4f} ms"
                )
                print(
                    f"Recall@5: {result['recall']:.2f}%"
                )
                print(f"Speedup: {speedup:.2f}x")

                print("Execution plan:")
                for line in result["plan"]:
                    print(line)

            print("\n" + "=" * 65)
            print("IVFFLAT PARAMETER TUNING")
            print("=" * 65)

            ivfflat_results = []

            for value in IVFFLAT_VALUES:

                result = run_approximate_test(
                    connection,
                    query_vectors,
                    exact_results,
                    "IVFFLAT",
                    value
                )

                ivfflat_results.append((value, result))

                speedup = exact_average / result["average"]

                print(f"\nprobes = {value}")
                print(
                    f"Average time: {result['average']:.4f} ms"
                )
                print(
                    f"Median time: {result['median']:.4f} ms"
                )
                print(
                    f"Recall@5: {result['recall']:.2f}%"
                )
                print(f"Speedup: {speedup:.2f}x")

                print("Execution plan:")
                for line in result["plan"]:
                    print(line)

            print("\n" + "=" * 65)
            print("FINAL TUNING COMPARISON")
            print("=" * 65)

            print(
                f"\nExact baseline: {exact_average:.4f} ms"
            )

            print("\nHNSW RESULTS")
            print("-" * 65)

            for value, result in hnsw_results:

                print(
                    f"ef_search={value:<4} "
                    f"Time={result['average']:.4f} ms "
                    f"Recall={result['recall']:.2f}%"
                )

            print("\nIVFFLAT RESULTS")
            print("-" * 65)

            for value, result in ivfflat_results:

                print(
                    f"probes={value:<4} "
                    f"Time={result['average']:.4f} ms "
                    f"Recall={result['recall']:.2f}%"
                )

            print("\n" + "=" * 65)
            print("DATABASE VERIFICATION")
            print("=" * 65)

            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT indexname
                    FROM pg_indexes
                    WHERE tablename = 'financial_records'
                    ORDER BY indexname;
                """)

                indexes = [
                    row[0] for row in cursor.fetchall()
                ]

            for index in indexes:
                print(f"[PASS] Index preserved: {index}")

            if (
                "financial_records_hnsw_idx" in indexes
                and "financial_records_ivfflat_idx" in indexes
            ):
                print("\n[PASS] Both vector indexes preserved")
            else:
                print("\n[WARNING] Check vector indexes")

            print("\n[PASS] TASK 08 COMPLETED")

    except Exception as error:

        print(f"\n[ERROR] {error}")
        print("[INFO] Check database connection and indexes.")


if __name__ == "__main__":
    main()
