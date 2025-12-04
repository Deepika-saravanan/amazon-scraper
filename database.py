"""
Database module for managing SQLite database operations.
Handles table creation and database connections.
"""

import sqlite3
import os
from contextlib import contextmanager

DB_NAME = 'amazon_analytics.db'

@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_database():
    """Initialize database and create tables if they don't exist."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Create amazon_products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS amazon_products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sponsored TEXT,
                title TEXT,
                rating REAL,
                reviews INTEGER,
                mrp TEXT,
                selling_price TEXT,
                discount TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create sales_data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                revenue REAL,
                traffic INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        print("Database initialized successfully!")

def insert_product(product_data):
    """Insert a single product into amazon_products table."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO amazon_products (sponsored, title, rating, reviews, mrp, selling_price, discount)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            product_data.get('sponsored', 'No'),
            product_data.get('title', ''),
            product_data.get('rating', 0.0),
            product_data.get('reviews', 0),
            product_data.get('mrp', ''),
            product_data.get('selling_price', ''),
            product_data.get('discount', '')
        ))
        return cursor.lastrowid

def get_all_products(limit=100, offset=0):
    """Retrieve all products from database with pagination."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM amazon_products 
            ORDER BY created_at DESC 
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        return [dict(row) for row in cursor.fetchall()]

def get_products_count():
    """Get total count of products in database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM amazon_products')
        return cursor.fetchone()['count']

def insert_sales_data(sales_records):
    """Insert multiple sales records into sales_data table."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany('''
            INSERT INTO sales_data (date, revenue, traffic)
            VALUES (?, ?, ?)
        ''', sales_records)
        return cursor.rowcount

def get_sales_data():
    """Retrieve all sales data from database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sales_data ORDER BY date ASC')
        return [dict(row) for row in cursor.fetchall()]

def clear_sales_data():
    """Clear all sales data (useful for reloading CSV)."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sales_data')
        return cursor.rowcount

def sales_data_exists():
    """Check if sales data already exists in database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM sales_data')
        return cursor.fetchone()['count'] > 0

