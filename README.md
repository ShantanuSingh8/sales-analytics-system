# Sales Analytics System

A comprehensive Python system for processing sales transaction data, integrating with external APIs, performing data analysis, and generating detailed reports.

## Features

- **File Handling & Preprocessing**: Reads and cleans messy sales data files with encoding issues
- **Data Validation**: Validates transactions and filters data based on region and amount
- **Sales Analysis**: Calculates revenue, analyzes regions, top products, customer behavior, and daily trends
- **API Integration**: Fetches product information from DummyJSON API and enriches sales data
- **Report Generation**: Generates comprehensive 8-section sales analytics reports

## Repository Structure

```
sales-analytics-system/
├── README.md
├── main.py
├── requirements.txt
├── utils/
│   ├── file_handler.py
│   ├── data_processor.py
│   ├── api_handler.py
│   └── report_generator.py
├── data/
│   ├── sales_data.txt
│   └── enriched_sales_data.txt (generated)
└── output/
    └── sales_report.txt (generated)
```

## Setup Instructions

1. **Install Python Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Ensure Data File Exists**

   The `data/sales_data.csv` file should be present in the `data/` folder with the following format:

   ```
   TransactionID|Date|ProductID|ProductName|Quantity|UnitPrice|CustomerID|Region
   T001|2024-12-01|P101|Laptop|2|45000|C001|North
   ...
   ```

3. **Run the Application**

   ```bash
   python main.py
   ```

## Usage

1. Run `python main.py` from the project root directory
2. The system will:
   - Read and parse sales data
   - Display filter options (regions, amount range)
   - Ask if you want to filter the data
   - Validate transactions
   - Fetch product data from API
   - Enrich sales data with API information
   - Generate comprehensive reports

3. Generated files will be saved in:
   - `data/enriched_sales_data.txt` - Enriched sales data with API information
   - `output/sales_report.txt` - Comprehensive sales analytics report

## Output Files

### Enriched Sales Data (`data/enriched_sales_data.txt`)
Contains all original transaction fields plus API enrichment:
- API_Category
- API_Brand
- API_Rating
- API_Match (True/False)

### Sales Report (`output/sales_report.txt`)
Includes 8 comprehensive sections:
1. Overall Summary - Total revenue, transactions, average order value, date range
2. Region-wise Performance - Sales by region with percentages and transaction counts
3. Top 5 Products - Products ranked by quantity sold with revenue
4. Top 5 Customers - Customers ranked by total spent with order counts
5. Daily Sales Trend - Daily revenue, transactions, and unique customers
6. Product Performance Analysis - Peak sales day, low performing products, regional averages
7. API Enrichment Summary - Enrichment statistics and unmatched products

**Note:** The output folder will be empty until you run `main.py`. After running the application, `sales_report.txt` will be generated here automatically.

## Requirements

- Python 3.6+
- requests library (install via `pip install -r requirements.txt`)

## Notes

- The system handles encoding issues (UTF-8, latin-1, cp1252)
- Filters out invalid transactions (negative quantities, missing fields, etc.)
- Handles API connection errors gracefully
- All calculations are performed accurately with proper formatting

