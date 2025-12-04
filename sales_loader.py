"""
Sales data loader module.
Loads CSV data into the database with proper aggregation by date.
"""

import csv
import os
from collections import defaultdict
from database import insert_sales_data, clear_sales_data, sales_data_exists

def load_sales_csv(csv_file='sales_traffic.csv'):
    """
    Load sales data from CSV file into database.
    Aggregates data by date (sums revenue and traffic for each date).
    
    Args:
        csv_file: Path to CSV file
    
    Returns:
        Number of records inserted
    """
    if not os.path.exists(csv_file):
        print(f"CSV file {csv_file} not found!")
        return 0
    
    # Clear existing data if any
    if sales_data_exists():
        print("Clearing existing sales data...")
        clear_sales_data()
    
    # Dictionary to aggregate data by date: {date: {revenue: sum, traffic: sum}}
    date_aggregates = defaultdict(lambda: {'revenue': 0.0, 'traffic': 0})
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            # Check what columns are available
            if csv_reader.fieldnames:
                print(f"CSV columns found: {', '.join(csv_reader.fieldnames[:10])}...")
            
            row_count = 0
            for row in csv_reader:
                row_count += 1
                # Extract date, revenue, and traffic from actual CSV columns
                # CSV has: date, ordered_product_sales (revenue), sessions (traffic)
                date = row.get('date', '').strip()
                
                if not date:
                    continue
                
                # Revenue column: ordered_product_sales
                revenue_str = row.get('ordered_product_sales', row.get('Revenue', row.get('revenue', '0')))
                
                # Traffic column: sessions
                traffic_str = row.get('sessions', row.get('Traffic', row.get('traffic', '0')))
                
                # Convert to appropriate types
                try:
                    revenue = float(str(revenue_str).replace(',', '').replace('₹', '').replace('$', '').strip() or '0')
                except (ValueError, AttributeError):
                    revenue = 0.0
                
                try:
                    traffic = int(float(str(traffic_str).replace(',', '').strip() or '0'))
                except (ValueError, AttributeError):
                    traffic = 0
                
                # Aggregate by date
                date_aggregates[date]['revenue'] += revenue
                date_aggregates[date]['traffic'] += traffic
            
            print(f"Processed {row_count} rows from CSV")
        
        # Convert aggregated data to list of tuples for database insertion
        sales_records = []
        for date, data in sorted(date_aggregates.items()):
            if data['revenue'] > 0 or data['traffic'] > 0:
                sales_records.append((date, data['revenue'], data['traffic']))
        
        if sales_records:
            count = insert_sales_data(sales_records)
            print(f"Successfully loaded {count} aggregated sales records (from {len(date_aggregates)} unique dates) into database")
            return count
        else:
            print("No valid records found in CSV after aggregation")
            return 0
            
    except Exception as e:
        print(f"Error loading CSV: {str(e)}")
        import traceback
        traceback.print_exc()
        return 0
