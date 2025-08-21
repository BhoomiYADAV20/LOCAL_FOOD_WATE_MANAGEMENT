import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

# ------------------- PAGE CONFIG -------------------
st.set_page_config(
    page_title="Local Food Wastage Management",
    layout="wide",
    page_icon="🍽"
)

# ------------------- CUSTOM STYLES -------------------
def add_styles():
    st.markdown("""
        <style>
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .stApp {
            background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #fbc2eb, #a1c4fd);
            background-size: 400% 400%;
            animation: gradientShift 15s ease infinite;
        }
        .glass-card {
            background: rgba(255, 255, 255, 0.15);
            border-radius: 15px;
            padding: 20px;
            backdrop-filter: blur(8px);
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            margin-bottom: 20px;
        }
        .slider {
            display: flex;
            overflow-x: auto;
            scroll-behavior: smooth;
            padding: 10px 0;
        }
        .slider img {
            height: 180px;
            margin-right: 15px;
            border-radius: 12px;
            object-fit: cover;
            box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
        }
        </style>
    """, unsafe_allow_html=True)

add_styles()

# ------------------- LOAD DATA -------------------
@st.cache_data
def load_data():
    conn = sqlite3.connect("food_wastage_db.sqlite")
    providers = pd.read_sql("SELECT * FROM providers", conn)
    receivers = pd.read_sql("SELECT * FROM receivers", conn)
    food_listings = pd.read_sql("SELECT * FROM food_listings", conn)
    claims = pd.read_sql("SELECT * FROM claims", conn)
    conn.close()
    return providers, receivers, food_listings, claims

providers, receivers, food_listings, claims = load_data()

# ------------------- IMAGE CAROUSEL -------------------
def image_carousel():
    st.markdown("""
        <div class="slider">
            <img src="https://images.unsplash.com/photo-1606787366850-de6330128bfc">
            <img src="https://images.unsplash.com/photo-1504674900247-0877df9cc836">
            <img src="https://images.unsplash.com/photo-1586201375761-83865001e17d">
            <img src="https://images.unsplash.com/photo-1546069901-ba9599a7e63c">
        </div>
    """, unsafe_allow_html=True)

# ------------------- SIDEBAR -------------------
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/1046/1046784.png", width=100)
st.sidebar.title("🍽 Navigation")
page = st.sidebar.radio("", [
    "🏠 Overview",
    "🏭 Providers & Receivers",
    "🥗 Food Listings",
    "🔍 Search & Filters",
    "🗂 Run SQL Queries",
    "📦 Claims Analysis",
    "ℹ️ About"
])

# ------------------- OVERVIEW -------------------
if page == "🏠 Overview":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.title("Local Food Wastage Management System")
    st.markdown("Reducing food wastage with data-driven insights.")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Providers", len(providers))
    col2.metric("Receivers", len(receivers))
    col3.metric("Food Listings", len(food_listings))
    col4.metric("Claims", len(claims))
    st.markdown('</div>', unsafe_allow_html=True)
    image_carousel()
    fig = px.histogram(food_listings, x="Food_Type", title="Food Type Distribution", color="Food_Type")
    st.plotly_chart(fig, use_container_width=True)

# ------------------- PROVIDERS & RECEIVERS -------------------
elif page == "🏭 Providers & Receivers":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("City-Wise Distribution")
    prov_city = providers.groupby("City").size().reset_index(name="Providers")
    recv_city = receivers.groupby("City").size().reset_index(name="Receivers")
    merged = pd.merge(prov_city, recv_city, on="City", how="outer").fillna(0)
    fig = px.bar(merged, x="City", y=["Providers", "Receivers"], barmode="group",
                 color_discrete_sequence=["#ff9800", "#4caf50"])
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(merged)
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------- FOOD LISTINGS -------------------
elif page == "🥗 Food Listings":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Meal Type Distribution")
    fig = px.pie(food_listings, names="Meal_Type", title="Meal Types")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(food_listings)
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------- SEARCH & FILTERS -------------------
elif page == "🔍 Search & Filters":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Search & Filters - Food Listings")

    city = st.selectbox("City", options=["All"] + sorted(food_listings['Location'].dropna().unique()))
    provider_names = pd.merge(food_listings[['Provider_ID']], providers[['Provider_ID', 'Name']], on="Provider_ID", how="left")
    provider_map = dict(zip(provider_names['Provider_ID'], provider_names['Name']))
    provider = st.selectbox("Provider", options=["All"] + sorted(provider_map.values()))
    food_type = st.multiselect("Food Type", options=sorted(food_listings['Food_Type'].dropna().unique()))
    meal_type = st.multiselect("Meal Type", options=sorted(food_listings['Meal_Type'].dropna().unique()))

    df_filtered = food_listings.copy()
    if city != "All":
        df_filtered = df_filtered[df_filtered['Location'] == city]
    if provider != "All":
        pid = [pid for pid, name in provider_map.items() if name == provider][0]
        df_filtered = df_filtered[df_filtered['Provider_ID'] == pid]
    if food_type:
        df_filtered = df_filtered[df_filtered['Food_Type'].isin(food_type)]
    if meal_type:
        df_filtered = df_filtered[df_filtered['Meal_Type'].isin(meal_type)]

    st.write(f"### {len(df_filtered)} results found")
    st.dataframe(df_filtered)
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------- SQL QUERIES -------------------
elif page == "🗂 Run SQL Queries":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Run SQL Queries")

    queries = {
        "Providers & Receivers per city": """
            SELECT City,
                   (SELECT COUNT(*) FROM providers p WHERE p.City = c.City) AS num_providers,
                   (SELECT COUNT(*) FROM receivers r WHERE r.City = c.City) AS num_receivers
            FROM (
                SELECT City FROM providers
                UNION
                SELECT City FROM receivers
            ) c
            GROUP BY City;
        """,
        "Top provider type by listings": """
            SELECT Provider_Type, COUNT(*) AS listings_count
            FROM food_listings
            GROUP BY Provider_Type
            ORDER BY listings_count DESC;
        """,
        "Most claimed meal type": """
            SELECT Meal_Type, COUNT(*) AS claims_count
            FROM food_listings f
            JOIN claims c ON f.Food_ID = c.Food_ID
            GROUP BY Meal_Type
            ORDER BY claims_count DESC;
        """,
        "Expired food items": """
            SELECT Food_Name, Quantity, Expiry_Date
            FROM food_listings
            WHERE Expiry_Date < DATE('now');
        """,
        "Claims over time": """
            SELECT DATE(Timestamp) AS date, COUNT(*) AS claims_count
            FROM claims
            GROUP BY DATE(Timestamp)
            ORDER BY DATE(Timestamp);
        """
    }

    query_choice = st.selectbox("Choose a query", list(queries.keys()))
    if st.button("Run Query"):
        conn = sqlite3.connect("food_wastage_db.sqlite")
        df_result = pd.read_sql(queries[query_choice], conn)
        conn.close()
        st.dataframe(df_result)
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------- CLAIMS ANALYSIS -------------------
elif page == "📦 Claims Analysis":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Claims Over Time")
    claims['date'] = pd.to_datetime(claims['Timestamp']).dt.date
    claims_count = claims.groupby("date").size().reset_index(name="Count")
    fig = px.line(claims_count, x="date", y="Count", markers=True)
    st.plotly_chart(fig, use_container_width=True)
    st.header("Status Breakdown")
    fig2 = px.bar(claims['Status'].value_counts().reset_index(),
                  x="index", y="Status", title="Claims Status", color="index")
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------- ABOUT -------------------
elif page == "ℹ️ About":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.title("About This Project")
    st.markdown("""
    ### Reducing Food Wastage with Technology
    The **Local Food Wastage Management System** connects surplus food providers with receivers, 
    ensuring excess food reaches those in need instead of being wasted.  
    With **data analytics, interactive dashboards, and real-time tracking**, the project empowers communities 
    to make smarter decisions in distributing food resources.
    """)

    col1, col2, col3 = st.columns(3)
    col1.image("https://images.unsplash.com/photo-1565958011702-44e6b8d1f0d3?auto=format&fit=crop&w=800&q=80", use_container_width=True)
    col2.image("https://images.unsplash.com/photo-1556912173-3bb406ef7e77?auto=format&fit=crop&w=800&q=80", use_container_width=True)
    col3.image("https://images.unsplash.com/photo-1524592094714-0f0654e20314?auto=format&fit=crop&w=800&q=80", use_container_width=True)

    st.markdown("""
    ---
    **Key Features:**  
    ✅ Live tracking of providers, receivers, and claims  
    ✅ Advanced filtering & insights  
    ✅ Visual analytics with Plotly charts  
    ✅ Smooth, modern, and responsive design
    """)
    st.markdown('</div>', unsafe_allow_html=True)
