
import psycopg
import pandas as pd
import json
import getpass

from pathlib import Path
from pgvector import Vector
from pgvector.psycopg import register_vector


def store_financial_vectors():

    print("=" * 60)
    print("FINANCIAL VECTOR DATABASE STORAGE")
    print("=" * 60)

    project_root = Path(__file__).resolve().parent.parent

    input_file = (
        project_root
        / "TASK_03_VECTOR_PREPARATION"
        / "financial_vectors_prepared.csv"
    )

    if not input_file.exists():

        print("[FAIL] Prepared dataset not found")
        return

    dataframe = pd.read_csv(input_file)

    print("\n[PASS] Prepared dataset loaded")
    print("[INFO] Records found:", len(dataframe))

    print("\nValidating vectors...")

    vectors = dataframe["Embedding"].apply(json.loads)

    if not all(len(vector) == 4 for vector in vectors):

        print("[FAIL] Invalid vector dimensions")
        return

    if not all(
        all(pd.notna(value) for value in vector)
        for vector in vectors
    ):

        print("[FAIL] Invalid vector values")
        return

    print("[PASS] All vectors have four dimensions")

    password = getpass.getpass(
        "\nEnter PostgreSQL password: "
    )

    try:

        with psycopg.connect(
            host="localhost",
            port=5433,
            dbname="financial_vectors",
            user="etl_user",
            password=password,
            connect_timeout=5
        ) as connection:

            register_vector(connection)

            print("\n[PASS] PostgreSQL connection successful")

            with connection.cursor() as cursor:

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS financial_records (

                        id BIGSERIAL PRIMARY KEY,

                        symbol VARCHAR(20) NOT NULL,

                        trade_date DATE NOT NULL,

                        price DOUBLE PRECISION NOT NULL,

                        volume BIGINT NOT NULL,

                        daily_return DOUBLE PRECISION NOT NULL,

                        volume_change DOUBLE PRECISION NOT NULL,

                        price_vs_ma5 DOUBLE PRECISION NOT NULL,

                        volatility_5d DOUBLE PRECISION NOT NULL,

                        embedding VECTOR(4) NOT NULL,

                        UNIQUE (symbol, trade_date)
                    );
                """)

                print("[PASS] Financial records table ready")

                records = []

                for index, row in dataframe.iterrows():

                    record = (

                        row["Symbol"],

                        pd.to_datetime(row["Date"]).date(),

                        float(row["Price"]),

                        int(row["Volume"]),

                        float(row["Daily_Return"]),

                        float(row["Volume_Change"]),

                        float(row["Price_vs_MA5"]),

                        float(row["Volatility_5D"]),

                        Vector(vectors.iloc[index])

                    )

                    records.append(record)

                print("\nInserting financial vectors...")

                cursor.executemany("""

                    INSERT INTO financial_records (

                        symbol,
                        trade_date,
                        price,
                        volume,
                        daily_return,
                        volume_change,
                        price_vs_ma5,
                        volatility_5d,
                        embedding

                    )

                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (symbol, trade_date)

                    DO UPDATE SET

                        price = EXCLUDED.price,
                        volume = EXCLUDED.volume,
                        daily_return = EXCLUDED.daily_return,
                        volume_change = EXCLUDED.volume_change,
                        price_vs_ma5 = EXCLUDED.price_vs_ma5,
                        volatility_5d = EXCLUDED.volatility_5d,
                        embedding = EXCLUDED.embedding;

                """, records)

                print("[PASS] Vector records inserted")

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM financial_records;
                """)

                total_records = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT
                        symbol,
                        trade_date,
                        embedding,
                        vector_dims(embedding)
                    FROM financial_records
                    ORDER BY id
                    LIMIT 5;
                """)

                sample_records = cursor.fetchall()

                print("\nDatabase Verification:")

                print("[INFO] Total stored records:", total_records)

                print("\nSample stored vectors:")

                for record in sample_records:

                    print("\nSymbol:", record[0])

                    print("Date:", record[1])

                    print("Vector:", record[2])

                    print("Dimensions:", record[3])

                if total_records >= len(dataframe):

                    print("\n[PASS] Database storage verified")

                else:

                    print("\n[FAIL] Stored record count is lower than expected")

        print("\n[PASS] Database transaction committed")

        print("\n[PASS] TASK 04 COMPLETED")

    except Exception as error:

        print("\n[FAIL] Vector storage failed")

        print("Reason:", error)


if __name__ == "__main__":

    store_financial_vectors()
