import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------
# Database Connection Helper
# --------------------------
DB_PATH = "Ola_database.db"

def run_sql(query, conn):
    try:
        return pd.read_sql_query(query, conn)
    except Exception as e:
        st.error(f"SQL error: {e}")
        return pd.DataFrame()

# --------------------------
# Load Data Queries
# --------------------------
def load_data():
    conn = sqlite3.connect(DB_PATH)

    queries = {
        "q1": """SELECT * FROM rides WHERE lower(booking_status) IN 
                 ('success','completed','finished','done') ORDER BY date DESC, time DESC LIMIT 1000;""",
        "q2": """SELECT vehicle_type, ROUND(AVG(CAST(ride_distance AS REAL)),2) AS avg_distance_km, 
                 COUNT(*) AS rides_count FROM rides WHERE ride_distance IS NOT NULL 
                 GROUP BY vehicle_type ORDER BY avg_distance_km DESC;""",
        "q3": """SELECT COUNT(*) AS customer_cancelled_rides_by_status,
                 SUM(CASE WHEN lower(canceled_rides_by_customer) IN ('1','yes','true') THEN 1
                     WHEN canceled_rides_by_customer GLOB '[0-9]*' 
                     THEN CAST(canceled_rides_by_customer AS INTEGER) ELSE 0 END) 
                 AS customer_cancelled_sum_if_numeric
                 FROM rides WHERE lower(booking_status) LIKE '%cancel%' 
                 OR lower(canceled_rides_by_customer) IS NOT NULL;""",
        "q4": """SELECT customer_id, COUNT(*) AS total_rides FROM rides 
                 GROUP BY customer_id ORDER BY total_rides DESC LIMIT 5;""",
        "q5": """SELECT COUNT(*) AS driver_cancels_personal_car_reasons FROM rides
                 WHERE (lower(canceled_rides_by_driver) IN ('1','yes','true') AND 
                 (lower(incomplete_rides_reason) LIKE '%personal%' OR lower(incomplete_rides_reason) LIKE '%car%' 
                  OR lower(incomplete_rides_reason) LIKE '%vehicle%'))
                 OR lower(incomplete_rides_reason) LIKE '%personal%'
                 OR lower(incomplete_rides_reason) LIKE '%car%'
                 OR lower(incomplete_rides_reason) LIKE '%vehicle%';""",
        "q6": """SELECT ROUND(MAX(CAST(driver_ratings AS REAL)),2) AS max_rating,
                 ROUND(MIN(CAST(driver_ratings AS REAL)),2) AS min_rating,
                 COUNT(*) AS sample_size FROM rides
                 WHERE lower(vehicle_type) LIKE '%prime%' AND lower(vehicle_type) LIKE '%sedan%' 
                 AND driver_ratings IS NOT NULL;""",
        "q7": """SELECT * FROM rides WHERE lower(payment_method) LIKE '%upi%' 
                 ORDER BY date DESC, time DESC LIMIT 1000;""",
        "q8": """SELECT vehicle_type, ROUND(AVG(CAST(customer_rating AS REAL)),2) AS avg_customer_rating,
                 COUNT(customer_rating) AS rating_count FROM rides
                 WHERE customer_rating IS NOT NULL GROUP BY vehicle_type 
                 ORDER BY avg_customer_rating DESC;""",
        "q9": """SELECT ROUND(SUM(CAST(booking_value AS REAL)),2) AS total_booking_value_completed 
                 FROM rides WHERE lower(booking_status) IN 
                 ('success','completed','finished','done') AND booking_value IS NOT NULL;""",
        "q10": """SELECT booking_id, booking_status, incomplete_rides, incomplete_rides_reason, date, time
                  FROM rides WHERE (incomplete_rides IS NOT NULL AND lower(incomplete_rides) IN ('1','yes','true'))
                  OR (incomplete_rides_reason IS NOT NULL AND TRIM(incomplete_rides_reason) <> '') 
                  ORDER BY date DESC, time DESC LIMIT 1000;"""
    }

    data = {k: run_sql(v, conn) for k, v in queries.items()}
    conn.close()
    return data

data = load_data()

# --------------------------
# Multipage App
# --------------------------
st.set_page_config(page_title="OLA Dashboard", layout="wide")

menu = ["Project Overview", "Power BI Dashboard", "SQL Insights", "Booking Trends", "EDA Visuals"]
choice = st.sidebar.radio("📌 Navigate", menu)

# --------------------------
# 1. Project Overview
# --------------------------
if choice == "Project Overview":
    st.title("🚖 OLA Ride Data Analysis Dashboard")
    
    st.markdown("""
    Welcome to the **OLA Dashboard Project** 🎉  

    This project focuses on analyzing **ride booking data** to extract insights into:
    - Customer behavior & cancellation patterns  
    - Driver performance and cancellation reasons  
    - Payment methods and booking values  
    - Vehicle-wise trends and ratings  

    **Tech Stack Used:**  
    - Python (Streamlit, Pandas, Matplotlib, SQLite3)  
    - Power BI for interactive reporting  
    - SQL for querying and insights generation  

    👉 Use the sidebar to explore dashboards, SQL-based insights, trends, and EDA visuals.
    """)
# --------------------------
# 2. Power BI Dashboard
# --------------------------
elif choice == "Power BI Dashboard":
    st.title("📊 Power BI Report")
    st.markdown(
        """
        <iframe title="ola project" width="1140" height="541.25"
        src="https://app.powerbi.com/reportEmbed?reportId=526d5be3-3653-4d8e-97ef-5a604da0ed9a&autoAuth=true&ctid=3a228923-ebf8-4fd1-8ee9-c7e905780dec"
        frameborder="0" allowFullScreen="true"></iframe>
        """,
        unsafe_allow_html=True
    )

# --------------------------
# 3. SQL Insights
# --------------------------
elif choice == "SQL Insights":
    st.title("🗄️ SQL Insights & Visuals")

    st.subheader("1. Successful Bookings")
    st.dataframe(data["q1"])

    st.subheader("2. Avg Distance per Vehicle")
    st.dataframe(data["q2"])
    fig, ax = plt.subplots()
    ax.bar(data["q2"]["vehicle_type"], data["q2"]["avg_distance_km"])
    plt.xticks(rotation=45)
    st.pyplot(fig)

    st.subheader("3. Customer Cancellations")
    st.write(data["q3"])

    st.subheader("4. Top 5 Customers")
    st.dataframe(data["q4"])

    st.subheader("5. Driver Cancels")
    st.write(data["q5"])

    st.subheader("6. Driver Ratings for Prime Sedan")
    st.write(data["q6"])

    st.subheader("7. UPI Payments")
    st.dataframe(data["q7"])

    st.subheader("8. Avg Customer Rating per Vehicle")
    st.dataframe(data["q8"])

    st.subheader("9. Total Booking Value (Completed)")
    st.write(data["q9"])

    st.subheader("10. Incomplete Rides with Reasons")
    st.dataframe(data["q10"])

# --------------------------
# 4. Booking Trends
# --------------------------
elif choice == "Booking Trends":
    st.title("📈 Booking Trends, Ratings & Revenue")

    # Ratings Trend
    if not data["q8"].empty:
        fig, ax = plt.subplots()
        ax.bar(data["q8"]["vehicle_type"], data["q8"]["avg_customer_rating"])
        plt.xticks(rotation=45)
        st.pyplot(fig)

    # Revenue
    st.metric("Total Revenue (Completed)", f"₹{float(data['q9'].iloc[0,0]):,.2f}")

    # Ride Distance
    if not data["q2"].empty:
        fig, ax = plt.subplots()
        ax.plot(data["q2"]["vehicle_type"], data["q2"]["rides_count"], marker='o')
        plt.xticks(rotation=45)
        st.pyplot(fig)

# --------------------------
# 5. EDA Visuals
# --------------------------
elif choice == "EDA Visuals":
    st.title("🔍 Exploratory Data Analysis")

    conn = sqlite3.connect(DB_PATH)
    df_all = pd.read_sql_query("SELECT * FROM rides LIMIT 5000;", conn)
    conn.close()

    st.subheader("Histogram of Ride Distances")
    fig, ax = plt.subplots()
    df_all["ride_distance"].dropna().astype(float).hist(bins=30, ax=ax)
    st.pyplot(fig)

    st.subheader("Bar Chart of Vehicle Types")
    fig, ax = plt.subplots()
    df_all["vehicle_type"].value_counts().plot(kind="bar", ax=ax)
    st.pyplot(fig)

    st.subheader("Line Chart of Bookings Over Time")
    if "date" in df_all.columns:
        df_all["date"] = pd.to_datetime(df_all["date"], errors="coerce")
        daily = df_all.groupby("date").size()
        fig, ax = plt.subplots()
        daily.plot(ax=ax)
        st.pyplot(fig)
