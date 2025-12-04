# Amazon Analytics Dashboard

A complete full-stack web application for Amazon product scraping and sales analytics built with Python, Flask, Selenium, and SQLite.

## 🚀 Features

### 1. Home Dashboard
- Clean, modern UI with two main options:
  - **Product Web Scraper**: Scrape Amazon products
  - **Sales Dashboard**: View sales analytics

### 2. Amazon Product Scraper
- Search for products on Amazon.in using Selenium
- Automatically scrapes up to 40 products
- Extracts:
  - Sponsored status
  - Product title
  - Rating (float)
  - Review count
  - Selling price
  - MRP (Original price)
  - Discount percentage
- Stores data directly in SQLite database
- View scraped products in a paginated table

### 3. Sales Dashboard
- Loads sales data from CSV file into database
- Visualizes data with Chart.js:
  - Total Revenue chart (Bar chart)
  - Monthly Sales Traffic chart (Line chart)
- Additional insights:
  - Total revenue and traffic
  - Top selling month
  - Average daily metrics
  - Highest revenue/traffic days

## 📋 Prerequisites

- Python 3.7 or higher
- Chrome browser installed
- ChromeDriver (automatically managed by Selenium)

## 🛠️ Installation

1. **Clone or download the project**

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Running the Application

1. **Start the Flask server**
   ```bash
   python app.py
   ```

2. **Open your browser**
   - Navigate to: `http://127.0.0.1:5000`
   - The application will automatically open the home page

## 📁 Project Structure

```
project/
│── app.py                 # Main Flask application
│── scraper.py             # Amazon product scraper using Selenium
│── database.py            # Database operations (SQLite)
│── sales_loader.py        # CSV to database loader
│── requirements.txt       # Python dependencies
│── sales_traffic.csv      # Sample sales data
│── amazon_analytics.db    # SQLite database (created automatically)
│── templates/
│     ├── index.html       # Home page
│     ├── scraper.html     # Product scraper page
│     └── dashboard.html   # Sales dashboard
│── static/
│     └── style.css        # Custom styles
```

## 🗄️ Database Schema

### Table: `amazon_products`
- `id` (INTEGER PRIMARY KEY)
- `sponsored` (TEXT)
- `title` (TEXT)
- `rating` (REAL)
- `reviews` (INTEGER)
- `mrp` (TEXT)
- `selling_price` (TEXT)
- `discount` (TEXT)
- `created_at` (TIMESTAMP)

### Table: `sales_data`
- `id` (INTEGER PRIMARY KEY)
- `date` (TEXT)
- `revenue` (REAL)
- `traffic` (INTEGER)
- `created_at` (TIMESTAMP)

## 📝 Usage

### Scraping Products

1. Click on **"Product Web Scraper"** from the home page
2. Enter a product name (e.g., "laptop", "smartphone", "headphones")
3. Click **"Search"**
4. Wait for the scraping to complete (may take a few minutes)
5. Click **"Show Database"** to view all scraped products

### Viewing Sales Dashboard

1. Click on **"Sales Dashboard"** from the home page
2. The dashboard automatically loads data from `sales_traffic.csv`
3. View charts and insights:
   - Total Revenue (Bar chart)
   - Monthly Sales Traffic (Line chart)
   - Additional statistics

## ⚙️ Configuration

### CSV File Format

The `sales_traffic.csv` file should have the following columns:
- `Date`: Date in YYYY-MM-DD format
- `Revenue`: Revenue amount (numeric)
- `Traffic`: Traffic count (integer)

Example:
```csv
Date,Revenue,Traffic
2024-01-01,125000,4500
2024-01-02,132000,4800
```

## 🔧 Troubleshooting

### Selenium Issues

If you encounter ChromeDriver issues:
1. Make sure Chrome browser is installed
2. Selenium will automatically download the correct ChromeDriver version
3. If issues persist, manually download ChromeDriver from: https://chromedriver.chromium.org/

### Database Issues

- The database file (`amazon_analytics.db`) is created automatically
- If you need to reset the database, delete the `.db` file and restart the application

### CSV Loading Issues

- Ensure `sales_traffic.csv` is in the project root directory
- Check that the CSV has the correct column names: `Date`, `Revenue`, `Traffic`
- The CSV should use UTF-8 encoding

## 📦 Dependencies

- **Flask**: Web framework
- **Selenium**: Web automation for scraping
- **SQLite**: Database (built into Python)

## 🎨 UI Framework

- **Tailwind CSS**: Modern, utility-first CSS framework (via CDN)

## 📊 Charts

- **Chart.js**: JavaScript charting library for visualizations

## 🔒 Notes

- The scraper runs in headless mode (no browser window)
- Scraped data is stored directly in the database (not shown during scraping)
- The scraper handles missing elements gracefully
- Maximum 40 products are scraped per search

## 📄 License

This project is provided as-is for educational purposes.

## 🤝 Contributing

Feel free to submit issues or pull requests for improvements.

---

**Built with ❤️ using Python, Flask, Selenium, and SQLite**

