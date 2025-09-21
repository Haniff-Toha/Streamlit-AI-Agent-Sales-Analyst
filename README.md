# Streamlit-AI-Agent-Sales-Analyst

# 🏪 AI Shop Analytics Assistant
[Try demo in Streamlit cloud](https://app-ai-agent-sales-analyst-b4cuqmsusxg9valuac5rvn.streamlit.app/)

## 🎯 Overview

AI Shop Analytics Assistant adalah solusi komprehensif untuk analisis bisnis toko kecil yang menggabungkan:
- 📊 **Real-time Analytics Dashboard** - KPI monitoring dan visualisasi interaktif
- 💰 **Financial Analysis** - Profit margin, revenue tracking, dan cost analysis
- 🤖 **AI-Powered Insights** - Rekomendasi strategis dari Google Gemini AI
- 📈 **Data-Driven Decisions** - Business intelligence untuk pertumbuhan bisnis

## ✨ Key Features

### 📊 **Analytics Dashboard**
- **KPI Cards**: Monthly Revenue, Profit, Profit Margin, Low Stock Alerts
- **Interactive Charts**: Revenue by Category, Profit Margin Analysis
- **Performance Tables**: Top performing products ranking
- **Real-time Updates**: Data refresh otomatis

### 📝 **Data Management**
- **Multiple Input Methods**: Manual form, CSV upload, sample data
- **Editable Data Grid**: Direct editing dengan validation
- **Data Export**: Download as CSV untuk backup/sharing
- **Smart Validation**: Auto data cleaning dan type conversion

### 🤖 **AI Assistant**
- **Natural Language Queries**: Chat dalam Bahasa Indonesia
- **Quick Analysis Buttons**: Instant business insights
- **Strategic Recommendations**: AI-powered business advice
- **Contextual Understanding**: AI memahami data bisnis Anda

### 🔧 **Technical Features**
- **Environment Integration**: Secure API key management via .env
- **Fallback Mechanism**: Manual API key input jika .env tidak tersedia
- **Error Handling**: Robust error handling dan user feedback
- **Responsive Design**: Mobile-friendly interface

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
git clone [https://github.com/your-username/ai-shop-analytics.git](https://github.com/Haniff-Toha/Streamlit-AI-Agent-Sales-Analyst)
cd Streamlit-AI-Agent-Sales-Analyst

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Setup

#### Option A: Environment File (Recommended)
```bash
# Create .env file in project root
echo "GOOGLE_API_KEY=your_google_api_key_here" > .env
```

#### Option B: Manual Input (Fallback)
- App akan menampilkan input field jika .env tidak ditemukan
- Masukkan API key langsung di sidebar aplikasi

### 3. Run Application

```bash
streamlit run main.py
```

## 📦 Dependencies

```txt
streamlit>=1.28.0
pandas>=1.5.0
plotly>=5.15.0
numpy>=1.24.0
langchain-google-genai>=1.0.0
langgraph>=0.0.40
python-dotenv>=1.0.0
```

## 📚 How to Use

### 🔄 **Load Data**

#### Sample Data (Quick Test)
1. Click "🔄 Load Sample Data" di sidebar
2. Explore dashboard dan AI features

#### Manual Entry
1. Pergi ke tab "➕ Data Entry"
2. Isi form produk: nama, kategori, stock, harga beli, harga jual, penjualan bulanan
3. Click "💾 Add Product"

#### CSV Upload
1. Siapkan CSV dengan format:
```csv
product_name,category,stock,cost_price,selling_price,monthly_sales
Beras 5kg,Sembako,50,45000,52000,25
Minyak Goreng 1L,Sembako,30,12000,14500,40
```
2. Upload di tab "➕ Data Entry"
3. Click "📥 Import CSV Data"

### 📊 **Analytics Dashboard**
- Monitor KPI real-time
- Analyze revenue distribution by category
- Review profit margin per product
- Track top performing products

### 🤖 **AI Assistant Interaction**

#### Quick Questions
- "📈 How can I improve my profits?"
- "🏆 What are my best products?"
- "⚠️ Any business risks?"

#### Custom Queries
- "Produk mana yang harga jualnya perlu dinaikkan?"
- "Bagaimana optimasi inventory untuk kategori Sembako?"
- "Strategi apa untuk meningkatkan profit margin 20%?"
- "Analisis cash flow dan rekomendasi improvement"

## 🏗️ Project Structure

```
ai-shop-analytics/
│
├── main.py                 # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables (create this)
├── .env.example          # Environment template
└── README.md             # Project documentation

```

## 🔑 API Key Setup

### Get Google AI API Key
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Create new project atau gunakan existing
3. Generate API key
4. Copy key untuk setup environment

### Setup Options

#### Environment File (.env)
```env
GOOGLE_API_KEY=your_actual_api_key_here
```

#### Manual Input
- Jika .env tidak tersedia, aplikasi akan menampilkan input field
- Masukkan API key di sidebar
- Key tersimpan selama session aktif

## 💡 Use Cases

### 🏪 **Retail Stores**
- Inventory management optimization
- Pricing strategy analysis
- Sales performance tracking
- Supplier negotiation insights

### 🛒 **Grocery Shops**
- Product category performance
- Seasonal demand analysis
- Stock level optimization
- Profit margin improvement

### 🏭 **Small Businesses**
- Financial health monitoring
- Growth opportunity identification
- Risk assessment and mitigation
- Strategic planning support

## 🤖 AI Capabilities

### 📈 **Business Analytics**
- Revenue trend analysis
- Profit margin optimization
- Category performance comparison
- Sales velocity insights

### 💰 **Financial Intelligence**
- Cost structure analysis
- Pricing optimization recommendations
- Cash flow projections
- ROI calculations

### 📋 **Inventory Optimization**
- Stock level recommendations
- Reorder point calculations
- Slow-moving inventory identification
- Demand forecasting

### 🎯 **Strategic Planning**
- Market positioning advice
- Product mix optimization
- Growth strategy recommendations
- Competitive analysis

## 🔧 Troubleshooting

### Common Issues

**Problem**: Data tidak muncul di dashboard
- **Solution**: Pastikan sudah add/import data di tab "Data Entry"

**Problem**: AI tidak merespon
- **Solutions**: 
  - Check GOOGLE_API_KEY di .env file
  - Gunakan manual input di sidebar
  - Verify API key validity dan quota

**Problem**: "No API Key found in .env file"
- **Solutions**:
  - Buat file .env: `GOOGLE_API_KEY=your_key`
  - Gunakan manual input field di sidebar

**Problem**: Chart tidak tampil
- **Solution**: Pastikan data numeric valid (no text in number columns)

**Problem**: CSV import error
- **Solution**: Check column format sesuai template

### Performance Tips
- Use sample data untuk testing awal
- Regular data cleanup untuk optimal performance
- Monitor API usage quota
- Backup data secara berkala

## 🙏 Acknowledgments

- **Streamlit Team** - Amazing web app framework
- **Google AI** - Powerful language model integration
- **LangChain** - AI application development framework
- **Plotly** - Interactive visualization library
- **Open Source Community** - Inspiration and support
**🚀 Ready to optimize your business? Start by loading some data and explore the AI insights!**

Made with ❤️ for small business owners who want to grow with data-driven decisions.
