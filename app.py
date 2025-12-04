"""
Main Flask application for Amazon Analytics Dashboard.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import init_database, insert_product, get_all_products, get_products_count, get_sales_data, sales_data_exists
from scraper import scrape_amazon_products
from sales_loader import load_sales_csv
import os

app = Flask(__name__)

# Initialize database on startup
init_database()

@app.route('/')
def index():
    """Home page with dashboard options."""
    return render_template('index.html')

@app.route('/scrape', methods=['GET', 'POST'])
def scrape():
    """Product scraper page."""
    if request.method == 'POST':
        try:
            action = request.form.get('action')

            if action == 'search':
                product_name = request.form.get('product_name', '').strip()
                if not product_name:
                    return jsonify({
                        "status": "error",
                        "success": False,
                        "message": "Please enter a product name"
                    }), 400

                # Scrape products
                print(f"Starting scrape for: {product_name}")
                products = scrape_amazon_products(product_name, limit=40)
                print(f"Scraper returned {len(products) if products else 0} products")

                # If scraper failed or returned nothing, surface as error
                if not products or len(products) == 0:
                    return jsonify({
                        "status": "error",
                        "success": False,
                        "message": f"No products were scraped. Found {len(products) if products else 0} products. Please check: 1) chromedriver.exe is in project folder, 2) Internet connection, 3) Amazon.in is accessible.",
                        "count": 0,
                        "products": []
                    }), 400

                # Insert into database
                inserted_count = 0
                for product in products:
                    try:
                        insert_product(product)
                        inserted_count += 1
                    except Exception as e:
                        print(f"Error inserting product: {str(e)}")

                return jsonify({
                    "status": "success",
                    "success": True,
                    "message": f"Scraped {inserted_count} products",
                    "count": inserted_count,
                    "products": products
                })

            elif action == 'show_database':
                # Return products data
                page = int(request.form.get('page', 1))
                limit = 20
                offset = (page - 1) * limit

                products = get_all_products(limit=limit, offset=offset)
                total_count = get_products_count()
                total_pages = (total_count + limit - 1) // limit

                return jsonify({
                    "status": "success",
                    "success": True,
                    "products": products,
                    "total_count": total_count,
                    "current_page": page,
                    "total_pages": total_pages
                })

            else:
                return jsonify({
                    "status": "error",
                    "success": False,
                    "message": "Invalid action"
                }), 400

        except Exception as e:
            # Always return JSON, even on errors
            return jsonify({
                "status": "error",
                "success": False,
                "message": str(e)
            }), 400
    
    # For GET requests, render the scraper UI template
    return render_template('scraper.html')

@app.route('/dashboard')
def dashboard():
    """Sales dashboard page."""
    # Always reload CSV data to ensure fresh data
    csv_file = 'sales_traffic.csv'
    if os.path.exists(csv_file):
        print(f"Loading CSV file: {csv_file}")
        count = load_sales_csv(csv_file)
        print(f"Loaded {count} records from CSV")
    else:
        print(f"Warning: {csv_file} not found. Dashboard will show empty data.")
    
    # Get sales data from database
    sales_data = get_sales_data()
    print(f"Retrieved {len(sales_data)} records from database for dashboard")
    
    return render_template('dashboard.html', sales_data=sales_data)

@app.route('/api/sales-data')
def api_sales_data():
    """API endpoint for sales data (JSON format for charts)."""
    try:
        sales_data = get_sales_data()
        print(f"API returning {len(sales_data)} sales records")
        return jsonify(sales_data)
    except Exception as e:
        print(f"Error in API endpoint: {str(e)}")
        return jsonify([]), 500

if __name__ == '__main__':
    import webbrowser
    import threading
    
    print("Starting Amazon Analytics Dashboard...")
    print("Server will open automatically in your browser...")
    
    def open_browser():
        """Open browser after a short delay to allow server to start."""
        import time
        time.sleep(1.5)
        webbrowser.open('http://127.0.0.1:5000')
    
    # Start browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    app.run(debug=True, host='127.0.0.1', port=5000)

