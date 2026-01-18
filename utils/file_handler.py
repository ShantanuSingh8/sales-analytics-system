"""
File Handler Module
Handles reading and parsing sales data files with encoding issues
"""


def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues
    Returns: list of raw lines (strings)
    """
    encodings = ['utf-8', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as f:
                lines = f.readlines()
                if lines:
                    first_line = lines[0].strip().strip('"')
                    if first_line.lower().startswith('transactionid'):
                        lines = lines[1:]
                    processed_lines = []
                    for line in lines:
                        line = line.strip()
                        if line:
                            if line.startswith('"') and line.endswith('"'):
                                line = line[1:-1]
                            processed_lines.append(line)
                    lines = processed_lines
                return lines
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {filename}")
        except UnicodeDecodeError:
            continue
        except Exception as e:
            if encoding == encodings[-1]:
                raise Exception(f"Error reading file with all encodings: {e}")
    
    raise Exception("Could not decode file with any supported encoding")


def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    Returns: list of transaction dictionaries
    """
    transactions = []
    
    for line in raw_lines:
        if not line.strip():
            continue
            
        try:
            parts = line.split('|')
            if len(parts) < 8:
                continue
            
            transaction_id = parts[0].strip()
            date = parts[1].strip()
            product_id = parts[2].strip()
            product_name = parts[3].strip().replace(',', ' ')
            quantity_str = parts[4].strip().replace(',', '')
            unit_price_str = parts[5].strip().replace(',', '')
            customer_id = parts[6].strip()
            region = parts[7].strip()
            
            try:
                quantity = int(quantity_str)
                unit_price = float(unit_price_str)
            except ValueError:
                continue
            
            transaction = {
                'TransactionID': transaction_id,
                'Date': date,
                'ProductID': product_id,
                'ProductName': product_name,
                'Quantity': quantity,
                'UnitPrice': unit_price,
                'CustomerID': customer_id,
                'Region': region
            }
            
            transactions.append(transaction)
            
        except Exception:
            continue
    
    return transactions


def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    Parameters:
        - transactions: list of transaction dictionaries
        - region: filter by specific region (optional)
        - min_amount: minimum transaction amount (Quantity * UnitPrice) (optional)
        - max_amount: maximum transaction amount (optional)
    Returns: tuple (valid_transactions, invalid_count, filter_summary)
    """
    valid_transactions = []
    invalid_count = 0
    total_input = len(transactions)
    
    for trans in transactions:
        is_valid = True
        
        if not trans.get('TransactionID') or not trans.get('ProductID') or \
           not trans.get('CustomerID') or not trans.get('Region'):
            is_valid = False
        
        elif not trans['TransactionID'].startswith('T'):
            is_valid = False
        
        elif not trans['ProductID'].startswith('P'):
            is_valid = False
        
        elif not trans['CustomerID'].startswith('C'):
            is_valid = False
        
        elif trans['Quantity'] <= 0:
            is_valid = False
        
        elif trans['UnitPrice'] <= 0:
            is_valid = False
        
        if is_valid:
            valid_transactions.append(trans)
        else:
            invalid_count += 1
    
    filtered_by_region = 0
    filtered_by_amount = 0
    
    if region:
        before_region = len(valid_transactions)
        valid_transactions = [t for t in valid_transactions if t['Region'].lower() == region.lower()]
        filtered_by_region = before_region - len(valid_transactions)
    
    if min_amount is not None or max_amount is not None:
        before_amount = len(valid_transactions)
        filtered = []
        for t in valid_transactions:
            amount = t['Quantity'] * t['UnitPrice']
            if min_amount is not None and amount < min_amount:
                continue
            if max_amount is not None and amount > max_amount:
                continue
            filtered.append(t)
        filtered_by_amount = before_amount - len(filtered)
        valid_transactions = filtered
    
    filter_summary = {
        'total_input': total_input,
        'invalid': invalid_count,
        'filtered_by_region': filtered_by_region,
        'filtered_by_amount': filtered_by_amount,
        'final_count': len(valid_transactions)
    }
    
    return valid_transactions, invalid_count, filter_summary

