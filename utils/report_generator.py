"""
Report Generator Module
Generates comprehensive sales analytics reports
"""

from datetime import datetime
from utils.data_processor import (
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products
)


def format_currency(amount):
    """Formats amount as currency with commas"""
    return f"₹{amount:,.2f}".replace(',', ' ') if amount >= 0 else f"-₹{abs(amount):,.2f}".replace(',', ' ')


def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    """
    Generates a comprehensive formatted text report
    """
    report_lines = []
    
    report_lines.append("=" * 80)
    report_lines.append("SALES ANALYTICS REPORT")
    report_lines.append("=" * 80)
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"Records Processed: {len(transactions)}")
    report_lines.append("")
    
    total_revenue = calculate_total_revenue(transactions)
    total_transactions = len(transactions)
    avg_order_value = total_revenue / total_transactions if total_transactions > 0 else 0
    
    dates = sorted(set(t['Date'] for t in transactions))
    date_range = f"{dates[0]} to {dates[-1]}" if dates else "N/A"
    
    report_lines.append("OVERALL SUMMARY")
    report_lines.append("-" * 80)
    report_lines.append(f"Total Revenue: {format_currency(total_revenue)}")
    report_lines.append(f"Total Transactions: {total_transactions}")
    report_lines.append(f"Average Order Value: {format_currency(avg_order_value)}")
    report_lines.append(f"Date Range: {date_range}")
    report_lines.append("")
    
    region_stats = region_wise_sales(transactions)
    report_lines.append("REGION-WISE PERFORMANCE")
    report_lines.append("-" * 80)
    report_lines.append(f"{'Region':<15} {'Sales':<20} {'% of Total':<15} {'Transactions':<15}")
    report_lines.append("-" * 80)
    
    for region, stats in region_stats.items():
        sales_str = format_currency(stats['total_sales'])
        percentage = stats['percentage']
        transaction_count = stats['transaction_count']
        report_lines.append(f"{region:<15} {sales_str:<20} {percentage:<15.2f}% {transaction_count:<15}")
    report_lines.append("")
    
    top_products = top_selling_products(transactions, n=5)
    report_lines.append("TOP 5 PRODUCTS")
    report_lines.append("-" * 80)
    report_lines.append(f"{'Rank':<6} {'Product Name':<25} {'Quantity Sold':<15} {'Revenue':<20}")
    report_lines.append("-" * 80)
    
    for rank, (product_name, quantity, revenue) in enumerate(top_products, 1):
        revenue_str = format_currency(revenue)
        report_lines.append(f"{rank:<6} {product_name:<25} {quantity:<15} {revenue_str:<20}")
    report_lines.append("")
    
    customer_stats = customer_analysis(transactions)
    top_customers = list(customer_stats.items())[:5]
    report_lines.append("TOP 5 CUSTOMERS")
    report_lines.append("-" * 80)
    report_lines.append(f"{'Rank':<6} {'Customer ID':<15} {'Total Spent':<20} {'Order Count':<15}")
    report_lines.append("-" * 80)
    
    for rank, (customer_id, stats) in enumerate(top_customers, 1):
        total_spent_str = format_currency(stats['total_spent'])
        order_count = stats['purchase_count']
        report_lines.append(f"{rank:<6} {customer_id:<15} {total_spent_str:<20} {order_count:<15}")
    report_lines.append("")
    
    daily_trend = daily_sales_trend(transactions)
    report_lines.append("DAILY SALES TREND")
    report_lines.append("-" * 80)
    report_lines.append(f"{'Date':<15} {'Revenue':<20} {'Transactions':<15} {'Unique Customers':<20}")
    report_lines.append("-" * 80)
    
    for date, stats in sorted(daily_trend.items()):
        revenue_str = format_currency(stats['revenue'])
        transaction_count = stats['transaction_count']
        unique_customers = stats['unique_customers']
        report_lines.append(f"{date:<15} {revenue_str:<20} {transaction_count:<15} {unique_customers:<20}")
    report_lines.append("")
    
    peak_day = find_peak_sales_day(transactions)
    low_products = low_performing_products(transactions, threshold=10)
    
    report_lines.append("PRODUCT PERFORMANCE ANALYSIS")
    report_lines.append("-" * 80)
    
    if peak_day:
        report_lines.append(f"Best Selling Day: {peak_day[0]}")
        report_lines.append(f"  Revenue: {format_currency(peak_day[1])}")
        report_lines.append(f"  Transactions: {peak_day[2]}")
        report_lines.append(f"  Unique Customers: {peak_day[3]}")
    else:
        report_lines.append("Best Selling Day: N/A")
    
    report_lines.append("")
    
    report_lines.append("Average Transaction Value per Region:")
    for region, stats in region_stats.items():
        avg_trans_value = stats['total_sales'] / stats['transaction_count'] if stats['transaction_count'] > 0 else 0
        report_lines.append(f"  {region}: {format_currency(avg_trans_value)}")
    report_lines.append("")
    
    if low_products:
        report_lines.append("Low Performing Products (Quantity < 10):")
        for product_name, quantity, revenue in low_products:
            report_lines.append(f"  {product_name}: Quantity={quantity}, Revenue={format_currency(revenue)}")
    else:
        report_lines.append("Low Performing Products: None")
    report_lines.append("")
    
    enriched_count = sum(1 for t in enriched_transactions if t.get('API_Match', False))
    total_enriched = len(enriched_transactions)
    success_rate = (enriched_count / total_enriched * 100) if total_enriched > 0 else 0
    
    non_enriched_products = set()
    for trans in enriched_transactions:
        if not trans.get('API_Match', False):
            non_enriched_products.add(trans.get('ProductID', ''))
    
    report_lines.append("API ENRICHMENT SUMMARY")
    report_lines.append("-" * 80)
    report_lines.append(f"Total Products Enriched: {enriched_count}")
    report_lines.append(f"Success Rate: {success_rate:.1f}%")
    
    if non_enriched_products:
        report_lines.append(f"Products That Couldn't Be Enriched: {', '.join(sorted(non_enriched_products))}")
    else:
        report_lines.append("Products That Couldn't Be Enriched: None")
    
    report_lines.append("")
    report_lines.append("=" * 80)
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        return True
    except Exception as e:
        print(f"Error generating report: {e}")
        return False

