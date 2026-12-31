
import psycopg
import getpass


def verify_database():

    print("=" * 50)
    print("FINANCIAL VECTOR DATABASE")
    print("POSTGRESQL CONNECTION VERIFICATION")
    print("=" * 50)

    password = getpass.getpass("Enter PostgreSQL password: ")

    try:

        connection = psycopg.connect(
            host="localhost",
            port=5433,
            dbname="financial_vectors",
            user="etl_user",
            password=password,
            connect_timeout=5
        )

        print("\n[PASS] PostgreSQL connection successful")

        cursor = connection.cursor()

        cursor.execute("""
            SELECT current_database(), current_user;
        """)

        database, user = cursor.fetchone()

        print("[PASS] Database:", database)
        print("[PASS] User:", user)

        cursor.execute("""
            SELECT extname, extversion
            FROM pg_extension
            WHERE extname = 'vector';
        """)

        extension = cursor.fetchone()

        if extension:

            print("[PASS] pgvector extension installed")
            print("[INFO] Extension version:", extension[1])

        else:

            print("[FAIL] pgvector extension not installed")

        cursor.execute("SELECT 'vector'::regtype;")

        vector_type = cursor.fetchone()

        print("[PASS] Vector data type:", vector_type[0])

        cursor.close()
        connection.close()

        print("\n[PASS] Database verification completed")

    except Exception as error:

        print("\n[FAIL] Database verification failed")
        print("Reason:", error)


if __name__ == "__main__":

    verify_database()
