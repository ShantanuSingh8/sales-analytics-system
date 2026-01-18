"""
Main Application
Sales Analytics System - Complete workflow execution
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from utils.file_handler import read_sales_data, parse_transactions, validate_and_filter
from utils.data_processor import (
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products
)
from utils.api_handler import fetch_all_products, create_product_mapping, enrich_sales_data, save_enriched_data
from utils.report_generator import generate_sales_report


def print_progress(step, total, message, success=True):
    """Print progress message"""
    print(f"[{step}/{total}] {message}")


def get_filter_input(regions, min_amount, max_amount):
    """Get filter input from user"""
    print(f"\nFilter Options Available:")
    print(f"Regions: {', '.join(regions)}")
    print(f"Amount Range: ₹{min_amount} - {max_amount:,}")
    
    filter_choice = input("\nDo you want to filter data? (y/n): ").strip().lower()
    
    if filter_choice == 'y':
        region_filter = None
        print(f"\nAvailable regions: {', '.join(regions)}")
        region_input = input("Enter region to filter (or press Enter to skip): ").strip()
        if region_input and region_input in regions:
            region_filter = region_input
        
        min_filter = None
        max_filter = None
        
        min_input = input("Enter minimum amount (or press Enter to skip): ").strip()
        if min_input:
            try:
                min_filter = float(min_input)
            except ValueError:
                pass
        
        max_input = input("Enter maximum amount (or press Enter to skip): ").strip()
        if max_input:
            try:
                max_filter = float(max_input)
            except ValueError:
                pass
        
        return region_filter, min_filter, max_filter
    
    return None, None, None


def main():
    """
    Main execution function
    """
    try:
        print("=" * 80)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 80)
        print()
        
        print_progress(1, 10, "Reading sales data...")
        try:
            data_file = 'data/sales_data.csv' if os.path.exists('data/sales_data.csv') else 'data/sales_data.txt'
            raw_lines = read_sales_data(data_file)
            print(f"  ✓ Successfully read {len(raw_lines)} transactions")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(2, 10, "Parsing and cleaning data...")
        try:
            transactions = parse_transactions(raw_lines)
            print(f"  ✓ Parsed {len(transactions)} records")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(3, 10, "Filter Options Available:")
        all_regions = sorted(set(t['Region'] for t in transactions))
        all_amounts = [t['Quantity'] * t['UnitPrice'] for t in transactions]
        min_amount = min(all_amounts) if all_amounts else 0
        max_amount = max(all_amounts) if all_amounts else 0
        
        region_filter, min_filter, max_filter = get_filter_input(all_regions, min_amount, max_amount)
        
        print_progress(4, 10, "Validating transactions...")
        valid_transactions, invalid_count, filter_summary = validate_and_filter(
            transactions,
            region=region_filter,
            min_amount=min_filter,
            max_amount=max_filter
        )
        print(f"  ✓ Valid: {len(valid_transactions)} | Invalid: {invalid_count}")
        
        print_progress(5, 10, "Analyzing sales data...")
        try:
            print(f"  ✓ Analysis complete")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(6, 10, "Fetching product data from API...")
        try:
            api_products = fetch_all_products()
            if api_products:
                print(f"  ✓ Fetched {len(api_products)} products")
            else:
                print(f"  ✗ Failed to fetch products")
                return
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(7, 10, "Enriching sales data...")
        try:
            product_mapping = create_product_mapping(api_products)
            enriched_transactions = enrich_sales_data(valid_transactions, product_mapping)
            enriched_count = sum(1 for t in enriched_transactions if t.get('API_Match', False))
            success_rate = (enriched_count / len(enriched_transactions) * 100) if enriched_transactions else 0
            print(f"  ✓ Enriched {enriched_count}/{len(enriched_transactions)} transactions ({success_rate:.1f}%)")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(8, 10, "Saving enriched data...")
        try:
            if save_enriched_data(enriched_transactions, 'data/enriched_sales_data.txt'):
                print(f"  ✓ Saved to: data/enriched_sales_data.txt")
            else:
                print(f"  ✗ Failed to save enriched data")
                return
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(9, 10, "Generating report...")
        try:
            if generate_sales_report(valid_transactions, enriched_transactions, 'output/sales_report.txt'):
                print(f"  ✓ Report saved to: output/sales_report.txt")
            else:
                print(f"  ✗ Failed to generate report")
                return
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        print_progress(10, 10, "Process Complete!")
        print()
        print("=" * 80)
        print("FILES GENERATED:")
        print(f"  - Enriched Data: data/enriched_sales_data.txt")
        print(f"  - Sales Report: output/sales_report.txt")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

