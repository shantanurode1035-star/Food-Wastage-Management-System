import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(page_title="Food Wastage Management System", layout="wide")

conn = sqlite3.connect('food_wastage.db', check_same_thread=False)

providers = pd.read_csv('providers_data.csv')
receivers = pd.read_csv('receivers_data.csv')
food_listings = pd.read_csv('food_listings_data.csv')
claims = pd.read_csv('claims_data.csv')
providers.to_sql('providers', conn, if_exists='replace', index=False)
receivers.to_sql('receivers', conn, if_exists='replace', index=False)
food_listings.to_sql('food_listings', conn, if_exists='replace', index=False)
claims.to_sql('claims', conn, if_exists='replace', index=False)

st.title("Local Food Wastage Management System")

menu = st.sidebar.selectbox("Menu", ["Home", "View Food Listings", "Filter Food", "Providers Contact", "SQL Insights"])

if menu == "Home":
    st.header("Welcome")
    st.write("This app connects food providers with people who need food.")
    providers_count = pd.read_sql_query("SELECT COUNT(*) as count FROM providers", conn)['count'][0]
    receivers_count = pd.read_sql_query("SELECT COUNT(*) as count FROM receivers", conn)['count'][0]
    food_count = pd.read_sql_query("SELECT COUNT(*) as count FROM food_listings", conn)['count'][0]
    claims_count = pd.read_sql_query("SELECT COUNT(*) as count FROM claims", conn)['count'][0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Providers", providers_count)
    col2.metric("Total Receivers", receivers_count)
    col3.metric("Food Listings", food_count)
    col4.metric("Total Claims", claims_count)

elif menu == "View Food Listings":
    st.header("All Food Listings")
    data = pd.read_sql_query("SELECT * FROM food_listings", conn)
    st.dataframe(data)

elif menu == "Filter Food":
    st.header("Filter Food Listings")
    cities = pd.read_sql_query("SELECT DISTINCT Location FROM food_listings", conn)['Location'].tolist()
    food_types = pd.read_sql_query("SELECT DISTINCT Food_Type FROM food_listings", conn)['Food_Type'].tolist()
    selected_city = st.selectbox("Select City", ["All"] + cities)
    selected_type = st.selectbox("Select Food Type", ["All"] + food_types)
    query = "SELECT * FROM food_listings WHERE 1=1"
    if selected_city != "All":
        query += f" AND Location = '{selected_city}'"
    if selected_type != "All":
        query += f" AND Food_Type = '{selected_type}'"
    filtered_data = pd.read_sql_query(query, conn)
    st.write(f"Found {len(filtered_data)} results")
    st.dataframe(filtered_data)

elif menu == "Providers Contact":
    st.header("Provider Contact Directory")
    cities = pd.read_sql_query("SELECT DISTINCT City FROM providers", conn)['City'].tolist()
    selected_city = st.selectbox("Select City", cities)
    query = f"SELECT Name, Type, Address, Contact FROM providers WHERE City = '{selected_city}'"
    data = pd.read_sql_query(query, conn)
    st.dataframe(data)

elif menu == "SQL Insights":
    st.header("Key Insights")
    st.subheader("Top Cities with Most Providers")
    q1 = pd.read_sql_query("SELECT City, COUNT(*) as Total FROM providers GROUP BY City ORDER BY Total DESC LIMIT 10", conn)
    st.bar_chart(q1.set_index('City'))
    st.subheader("Claims Status Distribution")
    q2 = pd.read_sql_query("SELECT Status, COUNT(*) as Total FROM claims GROUP BY Status", conn)
    st.bar_chart(q2.set_index('Status'))
    st.subheader("Most Claimed Meal Types")
    q3 = pd.read_sql_query("SELECT f.Meal_Type, COUNT(c.Claim_ID) as Total FROM claims c JOIN food_listings f ON c.Food_ID = f.Food_ID GROUP BY f.Meal_Type ORDER BY Total DESC", conn)
    st.bar_chart(q3.set_index('Meal_Type'))
