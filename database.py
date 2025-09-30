def get_db_connection():
    try:
        return psycopg2.connect(
            host="localhost",
            database="toonify",
            user="postgres",
            password="sindhu@143"
        )
    except psycopg2.OperationalError as e:
        st.error(f"Database connection failed: {e}")
        return None