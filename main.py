# Import the necessary libraries
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage
import io
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI Shop Analytics Assistant",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-metric {
        border-left-color: #28a745;
    }
    .warning-metric {
        border-left-color: #ffc107;
    }
    .danger-metric {
        border-left-color: #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---

def initialize_sample_data():
    """Initialize sample product data"""
    sample_data = {
        'product_name': ['Beras 5kg', 'Minyak Goreng 1L', 'Gula Pasir 1kg', 'Tepung Terigu 1kg', 'Kopi Sachet', 'Teh Celup', 'Sabun Mandi', 'Shampoo', 'Pasta Gigi'],
        'category': ['Sembako', 'Sembako', 'Sembako', 'Sembako', 'Minuman', 'Minuman', 'Toiletries', 'Toiletries', 'Toiletries'],
        'stock': [50, 30, 40, 25, 200, 150, 35, 20, 45],
        'cost_price': [45000, 12000, 13000, 8000, 1000, 800, 3500, 15000, 8000],
        'selling_price': [52000, 14500, 15000, 9500, 1200, 1000, 4200, 18000, 9500],
        'monthly_sales': [25, 40, 35, 20, 180, 120, 25, 15, 30]
    }
    return pd.DataFrame(sample_data)

def calculate_metrics(df):
    """Calculate business metrics from dataframe"""
    if df.empty:
        return {}
    
    # Create a copy to avoid modifying original dataframe
    df_calc = df.copy()
    
    # Convert numeric columns and handle errors
    numeric_cols = ['stock', 'cost_price', 'selling_price', 'monthly_sales']
    for col in numeric_cols:
        df_calc[col] = pd.to_numeric(df_calc[col], errors='coerce').fillna(0)
    
    # Ensure no division by zero
    df_calc['selling_price'] = df_calc['selling_price'].replace(0, 1)
    
    # Calculate metrics
    df_calc['profit_per_unit'] = df_calc['selling_price'] - df_calc['cost_price']
    df_calc['profit_margin'] = (df_calc['profit_per_unit'] / df_calc['selling_price'] * 100).round(2)
    df_calc['monthly_revenue'] = df_calc['monthly_sales'] * df_calc['selling_price']
    df_calc['monthly_profit'] = df_calc['monthly_sales'] * df_calc['profit_per_unit']
    df_calc['inventory_value'] = df_calc['stock'] * df_calc['cost_price']
    
    metrics = {
        'total_products': len(df_calc),
        'total_inventory_value': df_calc['inventory_value'].sum(),
        'monthly_revenue': df_calc['monthly_revenue'].sum(),
        'monthly_profit': df_calc['monthly_profit'].sum(),
        'avg_profit_margin': df_calc['profit_margin'].mean() if len(df_calc) > 0 else 0,
        'low_stock_items': len(df_calc[df_calc['stock'] <= 10])
    }
    return metrics

def create_analytics_prompt(df, user_question):
    """Create a detailed prompt for the AI assistant"""
    if df.empty:
        return "No product data available. Please add some products first."
    
    # Create a copy and ensure numeric data types
    df_calc = df.copy()
    numeric_cols = ['stock', 'cost_price', 'selling_price', 'monthly_sales']
    for col in numeric_cols:
        df_calc[col] = pd.to_numeric(df_calc[col], errors='coerce').fillna(0)
    
    # Ensure no division by zero
    df_calc['selling_price'] = df_calc['selling_price'].replace(0, 1)
    
    # Calculate comprehensive analytics
    df_calc['profit_per_unit'] = df_calc['selling_price'] - df_calc['cost_price']
    df_calc['profit_margin'] = (df_calc['profit_per_unit'] / df_calc['selling_price'] * 100).round(2)
    df_calc['monthly_revenue'] = df_calc['monthly_sales'] * df_calc['selling_price']
    df_calc['monthly_profit'] = df_calc['monthly_sales'] * df_calc['profit_per_unit']
    df_calc['inventory_value'] = df_calc['stock'] * df_calc['cost_price']
    
    # Create summary statistics
    category_analysis = df_calc.groupby('category').agg({
        'monthly_revenue': 'sum',
        'monthly_profit': 'sum',
        'profit_margin': 'mean',
        'stock': 'sum'
    }).round(2)
    
    top_products = df_calc.nlargest(3, 'monthly_profit')[['product_name', 'monthly_profit', 'profit_margin']]
    low_stock = df_calc[df_calc['stock'] <= 10][['product_name', 'stock']]
    
    prompt = f"""
    You are an expert business analyst assistant for a small shop owner. Analyze the following business data and provide insightful, actionable advice.

    BUSINESS DATA SUMMARY:
    - Total Products: {len(df_calc)}
    - Monthly Revenue: Rp {df_calc['monthly_revenue'].sum():,.0f}
    - Monthly Profit: Rp {df_calc['monthly_profit'].sum():,.0f}
    - Average Profit Margin: {df_calc['profit_margin'].mean():.1f}%
    - Total Inventory Value: Rp {df_calc['inventory_value'].sum():,.0f}
    - Low Stock Items: {len(low_stock)}

    CATEGORY PERFORMANCE:
    {category_analysis.to_string()}

    TOP PERFORMING PRODUCTS (by profit):
    {top_products.to_string()}

    LOW STOCK ALERTS:
    {low_stock.to_string() if not low_stock.empty else "All products have adequate stock"}

    USER QUESTION: {user_question}

    Please provide a comprehensive analysis and actionable recommendations. Focus on:
    1. Direct answer to the user's question
    2. Business insights and patterns
    3. Specific recommendations for improvement
    4. Strategic advice for growth

    Keep your response conversational, practical, and focused on helping the shop owner make better business decisions.
    Use Indonesian language and currency format (Rupiah).
    """
    
    return prompt

# --- MAIN APPLICATION ---

st.title("🏪 AI Shop Analytics Assistant")
st.markdown("**Asisten AI untuk Analisis Bisnis Toko Anda**")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Settings & Configuration")
    
    # Load API Key from environment with fallback
    google_api_key = os.getenv("GOOGLE_API_KEY")
    
    if google_api_key:
        st.success("✅ Google AI API Key loaded from environment")
        # Show masked API key for confirmation
        masked_key = google_api_key[:8] + "*" * (len(google_api_key) - 12) + google_api_key[-4:] if len(google_api_key) > 12 else "*" * len(google_api_key)
        st.info(f"🔑 Using API Key: {masked_key}")
    else:
        st.warning("⚠️ No API Key found in .env file")
        st.markdown("**Fallback: Enter API Key manually**")
        google_api_key = st.text_input(
            "Google AI API Key", 
            type="password", 
            help="Enter your Google AI API key manually",
            placeholder="Enter your API key here..."
        )
        
        if google_api_key:
            st.success("✅ API Key entered manually")
        else:
            st.error("❌ Please provide Google AI API Key to use AI features")

    # st.success("✅ Google AI API Key loaded from environment")
    
    st.markdown("---")
    
    st.header("click '🔄 Load Sample Data' button for demo")
    
    # Sample data option
    if st.button("🔄 Load Sample Data", help="Muat data contoh untuk testing"):
        st.session_state.products_df = initialize_sample_data()
        st.success("Sample data loaded!")
        st.rerun()
    
    # Reset data option
    if st.button("🗑️ Reset All Data", help="Hapus semua data"):
        if 'products_df' in st.session_state:
            del st.session_state.products_df
        if 'messages' in st.session_state:
            del st.session_state.messages
        st.success("All data cleared!")
        st.rerun()

# Initialize dataframe
if 'products_df' not in st.session_state:
    st.session_state.products_df = pd.DataFrame(columns=[
        'product_name', 'category', 'stock', 'cost_price', 'selling_price', 'monthly_sales'
    ])

# Initialize chat messages
if 'messages' not in st.session_state:
    st.session_state.messages = []

# --- MAIN CONTENT TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "➕ Data Entry", "📋 Data Management", "🤖 AI Assistant", "📖 How to Use"])

# --- TAB 1: DASHBOARD ---
with tab1:
    if not st.session_state.products_df.empty:
        df = st.session_state.products_df.copy()
        metrics = calculate_metrics(df)
        
        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card success-metric">
                <h3>Monthly Revenue</h3>
                <h2>Rp {metrics['monthly_revenue']:,.0f}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card success-metric">
                <h3>Monthly Profit</h3>
                <h2>Rp {metrics['monthly_profit']:,.0f}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card {'warning-metric' if metrics['avg_profit_margin'] < 20 else 'success-metric'}">
                <h3>Avg Profit Margin</h3>
                <h2>{metrics['avg_profit_margin']:.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card {'danger-metric' if metrics['low_stock_items'] > 0 else 'success-metric'}">
                <h3>Low Stock Alert</h3>
                <h2>{metrics['low_stock_items']} items</h2>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Revenue by Category")
            # Create a copy for visualization
            df_viz = df.copy()
            numeric_cols = ['stock', 'cost_price', 'selling_price', 'monthly_sales']
            for col in numeric_cols:
                df_viz[col] = pd.to_numeric(df_viz[col], errors='coerce').fillna(0)
            
            df_viz['monthly_revenue'] = df_viz['monthly_sales'] * df_viz['selling_price']
            category_revenue = df_viz.groupby('category')['monthly_revenue'].sum().reset_index()
            
            if not category_revenue.empty and category_revenue['monthly_revenue'].sum() > 0:
                fig = px.pie(category_revenue, values='monthly_revenue', names='category', 
                            title="Monthly Revenue Distribution")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No revenue data to display")
        
        with col2:
            st.subheader("💰 Profit Margin Analysis")
            # Calculate profit margin for visualization
            df_viz['selling_price'] = df_viz['selling_price'].replace(0, 1)  # Avoid division by zero
            df_viz['profit_per_unit'] = df_viz['selling_price'] - df_viz['cost_price']
            df_viz['profit_margin'] = (df_viz['profit_per_unit'] / df_viz['selling_price'] * 100).round(2)
            
            if not df_viz.empty and len(df_viz) > 0:
                fig = px.bar(df_viz.head(10), x='product_name', y='profit_margin', 
                            title="Profit Margin by Product",
                            color='profit_margin',
                            color_continuous_scale='RdYlGn')
                fig.update_layout(xaxis_tickangle=45)  # Correct method for rotating x-axis labels
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No profit margin data to display")
        
        # Top Products Table
        st.subheader("🏆 Top Performing Products")
        df_viz['monthly_profit'] = df_viz['monthly_sales'] * df_viz['profit_per_unit']
        
        if not df_viz.empty and len(df_viz) > 0:
            top_products = df_viz.nlargest(5, 'monthly_profit')[
                ['product_name', 'category', 'monthly_sales', 'monthly_revenue', 'monthly_profit', 'profit_margin']
            ]
            st.dataframe(top_products, use_container_width=True)
        else:
            st.info("No product performance data to display")
        
    else:
        st.info("📝 No data available. Please add some products in the 'Data Entry' tab to see analytics.")

# --- TAB 2: DATA ENTRY ---
with tab2:
    st.header("➕ Add New Product")
    
    col1, col2 = st.columns(2)
    
    with col1:
        product_name = st.text_input("Product Name")
        category = st.selectbox("Category", 
                               ["Sembako", "Minuman", "Snack", "Toiletries", "Electronics", "Clothing", "Other"])
        stock = st.number_input("Current Stock", min_value=0, value=0)
    
    with col2:
        cost_price = st.number_input("Cost Price (Rp)", min_value=0, value=0)
        selling_price = st.number_input("Selling Price (Rp)", min_value=0, value=0)
        monthly_sales = st.number_input("Average Monthly Sales", min_value=0, value=0)
    
    if st.button("💾 Add Product"):
        if product_name and cost_price > 0 and selling_price > 0:
            new_product = {
                'product_name': product_name,
                'category': category,
                'stock': int(stock),
                'cost_price': float(cost_price),
                'selling_price': float(selling_price),
                'monthly_sales': int(monthly_sales)
            }
            st.session_state.products_df = pd.concat([
                st.session_state.products_df, 
                pd.DataFrame([new_product])
            ], ignore_index=True)
            st.success(f"✅ Product '{product_name}' added successfully!")
            st.rerun()
        else:
            st.error("❌ Please fill in all required fields with valid values.")
    
    st.markdown("---")
    
    # CSV Upload
    st.header("📤 Upload CSV Data")
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    
    if uploaded_file is not None:
        try:
            df_upload = pd.read_csv(uploaded_file)
            st.write("Preview of uploaded data:")
            st.dataframe(df_upload.head())
            
            if st.button("📥 Import CSV Data"):
                # Validate columns
                required_cols = ['product_name', 'category', 'stock', 'cost_price', 'selling_price', 'monthly_sales']
                if all(col in df_upload.columns for col in required_cols):
                    # Clean and convert data types
                    df_clean = df_upload[required_cols].copy()
                    
                    # Convert numeric columns
                    numeric_cols = ['stock', 'cost_price', 'selling_price', 'monthly_sales']
                    for col in numeric_cols:
                        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)
                    
                    # Remove rows with invalid product names
                    df_clean = df_clean[df_clean['product_name'].notna() & (df_clean['product_name'] != '')]
                    
                    if not df_clean.empty:
                        st.session_state.products_df = pd.concat([
                            st.session_state.products_df, 
                            df_clean
                        ], ignore_index=True)
                        st.success(f"✅ {len(df_clean)} valid products imported successfully!")
                        st.rerun()
                    else:
                        st.error("❌ No valid data found in CSV file.")
                else:
                    st.error(f"❌ CSV must contain these columns: {', '.join(required_cols)}")
        except Exception as e:
            st.error(f"❌ Error reading CSV: {str(e)}")

# --- TAB 3: DATA MANAGEMENT ---
with tab3:
    st.header("📋 Current Product Data")
    
    if not st.session_state.products_df.empty:
        # Display editable dataframe
        edited_df = st.data_editor(
            st.session_state.products_df,
            num_rows="dynamic",
            use_container_width=True,
            key="product_editor"
        )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Save Changes"):
                st.session_state.products_df = edited_df
                st.success("✅ Changes saved successfully!")
                st.rerun()
        
        with col2:
            # Download current data as CSV
            csv = st.session_state.products_df.to_csv(index=False)
            st.download_button(
                label="⬇️ Download as CSV",
                data=csv,
                file_name="shop_products.csv",
                mime="text/csv"
            )
        
        with col3:
            if st.button("🔄 Refresh Data"):
                st.rerun()
        
        # Show data summary
        st.markdown("---")
        st.subheader("📊 Data Summary")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Products", len(st.session_state.products_df))
        with col2:
            st.metric("Categories", st.session_state.products_df['category'].nunique())
        with col3:
            total_inventory_value = (st.session_state.products_df['stock'] * st.session_state.products_df['cost_price']).sum()
            st.metric("Inventory Value", f"Rp {total_inventory_value:,.0f}")
    
    else:
        st.info("📝 No products data available. Add some products in the 'Data Entry' tab.")

# --- TAB 4: AI ASSISTANT ---
with tab4:
    st.header("🤖 AI Business Assistant")
    
    # Check API key availability
    if not google_api_key:
        st.warning("🔑 Please provide your Google AI API key in the sidebar to use the AI assistant.")
        st.info("💡 You can either set it in your .env file or enter it manually in the sidebar.")
    elif st.session_state.products_df.empty:
        st.info("📊 Please add some product data first to get business insights from the AI assistant.")
    else:
        # Initialize AI agent
        if ("agent" not in st.session_state) or (getattr(st.session_state, "_last_key", None) != google_api_key):
            try:
                llm = ChatGoogleGenerativeAI(
                    model="gemini-2.0-flash-exp",
                    google_api_key=google_api_key,
                    temperature=0.7
                )
                
                st.session_state.agent = create_react_agent(
                    model=llm,
                    tools=[],
                    prompt="You are an expert business analyst and consultant specializing in small retail businesses. Provide actionable, practical advice based on data analysis."
                )
                
                st.session_state._last_key = google_api_key
            except Exception as e:
                st.error(f"❌ Error initializing AI: {str(e)}")
                st.stop()
        
        # Quick question buttons
        st.subheader("💡 Quick Questions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 How can I improve my profits?"):
                question = "How can I improve my profits based on my current product data?"
                st.session_state.messages.append({"role": "user", "content": question})
                
                # Process AI response immediately
                with st.chat_message("user"):
                    st.markdown(question)
                
                try:
                    analytics_prompt = create_analytics_prompt(st.session_state.products_df, question)
                    messages = []
                    for msg in st.session_state.messages[:-1]:
                        if msg["role"] == "user":
                            messages.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "assistant":
                            messages.append(AIMessage(content=msg["content"]))
                    
                    messages.append(HumanMessage(content=analytics_prompt))
                    
                    with st.spinner("🤔 Analyzing your business data..."):
                        response = st.session_state.agent.invoke({"messages": messages})
                    
                    if "messages" in response and len(response["messages"]) > 0:
                        answer = response["messages"][-1].content
                    else:
                        answer = "Maaf, saya tidak bisa menganalisis data Anda saat ini. Silakan coba lagi."
                    
                    with st.chat_message("assistant"):
                        st.markdown(answer)
                    
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                    with st.chat_message("assistant"):
                        st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
        
        with col2:
            if st.button("🏆 What are my best products?"):
                question = "What are my best performing products and why?"
                st.session_state.messages.append({"role": "user", "content": question})
                
                # Process AI response immediately
                with st.chat_message("user"):
                    st.markdown(question)
                
                try:
                    analytics_prompt = create_analytics_prompt(st.session_state.products_df, question)
                    messages = []
                    for msg in st.session_state.messages[:-1]:
                        if msg["role"] == "user":
                            messages.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "assistant":
                            messages.append(AIMessage(content=msg["content"]))
                    
                    messages.append(HumanMessage(content=analytics_prompt))
                    
                    with st.spinner("🤔 Analyzing your business data..."):
                        response = st.session_state.agent.invoke({"messages": messages})
                    
                    if "messages" in response and len(response["messages"]) > 0:
                        answer = response["messages"][-1].content
                    else:
                        answer = "Maaf, saya tidak bisa menganalisis data Anda saat ini. Silakan coba lagi."
                    
                    with st.chat_message("assistant"):
                        st.markdown(answer)
                    
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                    with st.chat_message("assistant"):
                        st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
        
        with col3:
            if st.button("⚠️ Any business risks?"):
                question = "What business risks should I be aware of based on my data?"
                st.session_state.messages.append({"role": "user", "content": question})
                
                # Process AI response immediately
                with st.chat_message("user"):
                    st.markdown(question)
                
                try:
                    analytics_prompt = create_analytics_prompt(st.session_state.products_df, question)
                    messages = []
                    for msg in st.session_state.messages[:-1]:
                        if msg["role"] == "user":
                            messages.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "assistant":
                            messages.append(AIMessage(content=msg["content"]))
                    
                    messages.append(HumanMessage(content=analytics_prompt))
                    
                    with st.spinner("🤔 Analyzing your business data..."):
                        response = st.session_state.agent.invoke({"messages": messages})
                    
                    if "messages" in response and len(response["messages"]) > 0:
                        answer = response["messages"][-1].content
                    else:
                        answer = "Maaf, saya tidak bisa menganalisis data Anda saat ini. Silakan coba lagi."
                    
                    with st.chat_message("assistant"):
                        st.markdown(answer)
                    
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                    with st.chat_message("assistant"):
                        st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
        
        st.markdown("---")
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me anything about your business data..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.markdown(prompt)
            
            try:
                # Create analytics prompt
                analytics_prompt = create_analytics_prompt(st.session_state.products_df, prompt)
                
                # Convert messages for agent
                messages = []
                for msg in st.session_state.messages[:-1]:  # Exclude the current message
                    if msg["role"] == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        messages.append(AIMessage(content=msg["content"]))
                
                # Add the current analytics prompt
                messages.append(HumanMessage(content=analytics_prompt))
                
                # Get AI response
                with st.spinner("🤔 Analyzing your business data..."):
                    response = st.session_state.agent.invoke({"messages": messages})
                
                if "messages" in response and len(response["messages"]) > 0:
                    answer = response["messages"][-1].content
                else:
                    answer = "Maaf, saya tidak bisa menganalisis data Anda saat ini. Silakan coba lagi."
                
                with st.chat_message("assistant"):
                    st.markdown(answer)
                
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                with st.chat_message("assistant"):
                    st.markdown(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# --- TAB 5: HOW TO USE ---
with tab5:
    st.header("📖 How to Use - AI Shop Analytics Assistant")
    
    st.markdown("""
    ## 🎯 **Overview**
    AI Shop Analytics Assistant adalah aplikasi berbasis AI yang membantu pemilik toko kecil untuk:
    - 📊 Menganalisis performa bisnis secara real-time
    - 💰 Menghitung profit margin dan revenue
    - 🤖 Mendapatkan insight dan rekomendasi strategis dari AI
    - 📈 Membuat keputusan bisnis yang data-driven
    
    ---
    
    ## 🚀 **Getting Started**
    
    ### **Load Your Data**
    Ada 3 cara untuk input data:
    
    #### **Option A: Sample Data** 
    - Klik "🔄 Load Sample Data" di sidebar untuk testing
    
    #### **Option B: Manual Entry**
    - Pergi ke tab "➕ Data Entry"
    - Isi form: Product Name, Category, Stock, Cost Price, Selling Price, Monthly Sales
    - Klik "💾 Add Product"
    
    #### **Option C: CSV Upload**
    - Siapkan CSV dengan columns: `product_name`, `category`, `stock`, `cost_price`, `selling_price`, `monthly_sales`
    - Upload di tab "➕ Data Entry"
    - Klik "📥 Import CSV Data"
    
    ---
    
    ## 📊 **Features Explanation**
    
    ### **Dashboard Tab**
    - **KPI Cards**: Revenue, Profit, Margin, Low Stock Alert
    - **Revenue by Category**: Pie chart distribusi pendapatan
    - **Profit Margin Analysis**: Bar chart margin per produk
    - **Top Products**: Tabel produk terbaik berdasarkan profit
    
    ### **Data Management Tab**
    - Edit data langsung dengan data editor
    - Download data sebagai CSV
    - View data summary statistics
    
    ### **AI Assistant Tab**
    - Chat dengan AI untuk business insights
    - Quick questions untuk analisis cepat
    - Rekomendasi strategis berdasarkan data real
    
    ---
    
    ## 🤖 **AI Assistant Capabilities**
    
    AI Assistant dapat membantu dengan:
    
    ### **📈 Business Analytics**
    - "Produk mana yang paling menguntungkan?"
    - "Kategori mana yang perlu ditingkatkan?"
    - "Bagaimana trend penjualan saya?"
    
    ### **💰 Financial Analysis**
    - "Berapa profit margin ideal untuk produk X?"
    - "Produk mana yang perlu dinaikkan harganya?"
    - "Bagaimana cara meningkatkan cash flow?"
    
    ### **📋 Inventory Management**
    - "Produk mana yang perlu direstock?"
    - "Stock mana yang berlebihan?"
    - "Strategi inventory optimization?"
    
    ### **🎯 Strategic Recommendations**
    - "Bagaimana cara meningkatkan profit 20%?"
    - "Produk baru apa yang cocok untuk toko saya?"
    - "Strategi pricing yang optimal?"
    
    ---
    
    ## 💡 **Tips & Best Practices**
    
    ### **Data Quality**
    - ✅ Pastikan data harga dan stock akurat
    - ✅ Update monthly sales secara berkala
    - ✅ Gunakan kategori yang konsisten
    - ✅ Hindari data kosong atau negatif
    
    ### **Analysis**
    - 📊 Review dashboard secara rutin
    - 🔍 Fokus pada produk dengan margin rendah
    - ⚠️ Monitor low stock alerts
    - 📈 Track performance trends over time
    
    ### **AI Interaction**
    - 💬 Ajukan pertanyaan yang spesifik
    - 📝 Berikan context yang jelas
    - 🔄 Follow up dengan pertanyaan detail
    - 💡 Implementasikan rekomendasi AI secara bertahap
    
    ---
    
    ## 📞 **Support & Troubleshooting**
    
    ### **Common Issues**
    
    **Problem**: Data tidak muncul di dashboard
    - **Solution**: Pastikan sudah add/import data di tab "Data Entry"
    
    **Problem**: AI tidak merespon
    - **Solution**: 
      - Check GOOGLE_API_KEY di .env file
      - Atau gunakan manual input di sidebar sebagai fallback
      - Pastikan API key valid dan memiliki quota
    
    **Problem**: "No API Key found in .env file"
    - **Solution**: 
      - Buat file .env di root project dengan `GOOGLE_API_KEY=your_key`
      - Atau gunakan manual input field di sidebar
    
    **Problem**: Chart tidak tampil
    - **Solution**: Pastikan data numeric valid (tidak ada text di kolom angka)
    
    **Problem**: CSV import error
    - **Solution**: Periksa format kolom sesuai template yang disediakan
    
    ### **Data Format Example**
    ```csv
    product_name,category,stock,cost_price,selling_price,monthly_sales
    Beras 5kg,Sembako,50,45000,52000,25
    Minyak Goreng 1L,Sembako,30,12000,14500,40
    ```
    
    ---
    
    ## 🎨 **Advanced Features**
    
    - **Real-time Analytics**: Dashboard update otomatis
    - **Interactive Visualizations**: Hover dan zoom pada charts
    - **Smart Data Validation**: Auto-convert dan clean data
    - **Contextual AI**: AI memahami business context Anda
    - **Export Functionality**: Download data dan reports
    
    ---
    
    **🚀 Ready to optimize your business? Start by loading some data and explore the AI insights!**
    """)

# --- FOOTER ---
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🏪 AI Shop Analytics Assistant | Built with Streamlit & Google AI by Haniff for Hactiv8 Final Project</p>
    <p><small>Developed to help small business owners make data-driven decisions</small></p>
</div>
""", unsafe_allow_html=True)