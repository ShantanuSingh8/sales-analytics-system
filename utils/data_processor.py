"""
Data Processor Module
Handles sales data analysis and calculations
"""

from collections import defaultdict
from datetime import datetime


def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions
    Returns: float (total revenue)
    """
    total = sum(trans['Quantity'] * trans['UnitPrice'] for trans in transactions)
    return total


def region_wise_sales(transactions):
    """
    Analyzes sales by region
    Returns: dictionary with region statistics
    """
    region_stats = defaultdict(lambda: {'total_sales': 0.0, 'transaction_count': 0})
    total_revenue = calculate_total_revenue(transactions)
    
    for trans in transactions:
        region = trans['Region']
        amount = trans['Quantity'] * trans['UnitPrice']
        region_stats[region]['total_sales'] += amount
        region_stats[region]['transaction_count'] += 1
    
    result = {}
    for region, stats in region_stats.items():
        percentage = (stats['total_sales'] / total_revenue * 100) if total_revenue > 0 else 0
        result[region] = {
            'total_sales': stats['total_sales'],
            'transaction_count': stats['transaction_count'],
            'percentage': round(percentage, 2)
        }
    
    result = dict(sorted(result.items(), key=lambda x: x[1]['total_sales'], reverse=True))
    
    return result


def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold
    Returns: list of tuples
    """
    product_stats = defaultdict(lambda: {'quantity': 0, 'revenue': 0.0})
    
    for trans in transactions:
        product_name = trans['ProductName']
        quantity = trans['Quantity']
        revenue = trans['Quantity'] * trans['UnitPrice']
        
        product_stats[product_name]['quantity'] += quantity
        product_stats[product_name]['revenue'] += revenue
    
    sorted_products = sorted(
        product_stats.items(),
        key=lambda x: x[1]['quantity'],
        reverse=True
    )[:n]
    
    result = [(name, stats['quantity'], stats['revenue']) for name, stats in sorted_products]
    return result


def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns
    Returns: dictionary of customer statistics
    """
    customer_stats = defaultdict(lambda: {
        'total_spent': 0.0,
        'purchase_count': 0,
        'products_bought': set()
    })
    
    for trans in transactions:
        customer_id = trans['CustomerID']
        amount = trans['Quantity'] * trans['UnitPrice']
        product_name = trans['ProductName']
        
        customer_stats[customer_id]['total_spent'] += amount
        customer_stats[customer_id]['purchase_count'] += 1
        customer_stats[customer_id]['products_bought'].add(product_name)
    
    result = {}
    for customer_id, stats in customer_stats.items():
        avg_order_value = stats['total_spent'] / stats['purchase_count'] if stats['purchase_count'] > 0 else 0
        result[customer_id] = {
            'total_spent': stats['total_spent'],
            'purchase_count': stats['purchase_count'],
            'avg_order_value': round(avg_order_value, 2),
            'products_bought': sorted(list(stats['products_bought']))
        }
    
    result = dict(sorted(result.items(), key=lambda x: x[1]['total_spent'], reverse=True))
    
    return result


def daily_sales_trend(transactions):
    """
    Analyzes sales trends by date
    Returns: dictionary sorted by date
    """
    daily_stats = defaultdict(lambda: {
        'revenue': 0.0,
        'transaction_count': 0,
        'unique_customers': set()
    })
    
    for trans in transactions:
        date = trans['Date']
        amount = trans['Quantity'] * trans['UnitPrice']
        customer_id = trans['CustomerID']
        
        daily_stats[date]['revenue'] += amount
        daily_stats[date]['transaction_count'] += 1
        daily_stats[date]['unique_customers'].add(customer_id)
    
    result = {}
    for date, stats in sorted(daily_stats.items()):
        result[date] = {
            'revenue': stats['revenue'],
            'transaction_count': stats['transaction_count'],
            'unique_customers': len(stats['unique_customers'])
        }
    
    return result


def find_peak_sales_day(transactions):
    """
    Identifies the date with highest revenue
    Returns: tuple (date, revenue, transaction_count, unique_customers)
    """
    daily_trend = daily_sales_trend(transactions)
    
    if not daily_trend:
        return None
    
    peak_date = max(daily_trend.items(), key=lambda x: x[1]['revenue'])
    
    return (
        peak_date[0],
        peak_date[1]['revenue'],
        peak_date[1]['transaction_count'],
        peak_date[1]['unique_customers']
    )


def low_performing_products(transactions, threshold=10):
    """
    Identifies products with low sales
    Returns: list of tuples
    """
    product_stats = defaultdict(lambda: {'quantity': 0, 'revenue': 0.0})
    
    for trans in transactions:
        product_name = trans['ProductName']
        quantity = trans['Quantity']
        revenue = trans['Quantity'] * trans['UnitPrice']
        
        product_stats[product_name]['quantity'] += quantity
        product_stats[product_name]['revenue'] += revenue
    
    low_products = [
        (name, stats['quantity'], stats['revenue'])
        for name, stats in product_stats.items()
        if stats['quantity'] < threshold
    ]
    
    result = sorted(low_products, key=lambda x: x[1])
    return result

