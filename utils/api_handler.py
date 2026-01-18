"""
API Handler Module
Handles API integration with DummyJSON API for product information
"""

import requests


def fetch_all_products():
    """
    Fetches all products from DummyJSON API
    Returns: list of product dictionaries
    """
    try:
        url = 'https://dummyjson.com/products?limit=100'
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        products = data.get('products', [])
        return products
    except requests.RequestException as e:
        print(f"Error fetching products: {e}")
        return []


def create_product_mapping(api_products):
    """
    Creates a mapping of product IDs to product info
    Returns: dictionary with product ID as key
    """
    mapping = {}
    
    for product in api_products:
        product_id = product.get('id')
        if product_id:
            mapping[product_id] = {
                'title': product.get('title', ''),
                'category': product.get('category', ''),
                'brand': product.get('brand', ''),
                'rating': product.get('rating', 0.0)
            }
    
    return mapping


def extract_numeric_id(product_id):
    """
    Extracts numeric ID from ProductID (e.g., P101 -> 101)
    """
    try:
        if product_id and product_id.startswith('P'):
            numeric_str = product_id[1:]
            return int(numeric_str)
    except (ValueError, AttributeError):
        pass
    return None


def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information
    Parameters:
        - transactions: list of transaction dictionaries
        - product_mapping: dictionary from create_product_mapping()
    Returns: list of enriched transaction dictionaries
    """
    enriched_transactions = []
    
    for trans in transactions:
        enriched_trans = trans.copy()
        product_id = trans['ProductID']
        numeric_id = extract_numeric_id(product_id)
        
        if numeric_id and numeric_id in product_mapping:
            product_info = product_mapping[numeric_id]
            enriched_trans['API_Category'] = product_info['category']
            enriched_trans['API_Brand'] = product_info['brand']
            enriched_trans['API_Rating'] = product_info['rating']
            enriched_trans['API_Match'] = True
        else:
            enriched_trans['API_Category'] = None
            enriched_trans['API_Brand'] = None
            enriched_trans['API_Rating'] = None
            enriched_trans['API_Match'] = False
        
        enriched_transactions.append(enriched_trans)
    
    return enriched_transactions


def save_enriched_data(enriched_transactions, filename='data/enriched_sales_data.txt'):
    """
    Saves enriched transactions back to file
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            header = 'TransactionID|Date|ProductID|ProductName|Quantity|UnitPrice|CustomerID|Region|API_Category|API_Brand|API_Rating|API_Match'
            f.write(header + '\n')
            
            for trans in enriched_transactions:
                values = [
                    trans.get('TransactionID', ''),
                    trans.get('Date', ''),
                    trans.get('ProductID', ''),
                    trans.get('ProductName', ''),
                    str(trans.get('Quantity', '')),
                    str(trans.get('UnitPrice', '')),
                    trans.get('CustomerID', ''),
                    trans.get('Region', ''),
                    str(trans.get('API_Category', '') if trans.get('API_Category') else 'None'),
                    str(trans.get('API_Brand', '') if trans.get('API_Brand') else 'None'),
                    str(trans.get('API_Rating', '') if trans.get('API_Rating') else 'None'),
                    str(trans.get('API_Match', False))
                ]
                line = '|'.join(values)
                f.write(line + '\n')
        
        return True
    except Exception as e:
        print(f"Error saving enriched data: {e}")
        return False

