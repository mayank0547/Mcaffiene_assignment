# Mcaffiene_assignment
# Shopify Product Sync Automation (GraphQL API)

A robust Python-based CLI tool that automates the synchronization of product data from Excel to Shopify. It utilizes the **Shopify Admin GraphQL API (2024-10)** to efficiently create or update products, implementing an **Atomic Update Strategy** to handle strict API schemas and rate limits.

## 🚀 Features

* **Excel to Shopify Sync:** Reads product data (Title, Desc, Price, SKU, Image URL) from `.xlsx` files using Pandas.
* **GraphQL Admin API:** Uses strictly typed mutations for efficient data transfer.
* **Atomic Creation Strategy:**
    * Solves the "Variant Input Deprecation" issue in the latest Shopify API.
    * **Step 1:** Creates Product Shell (Title, Vendor, Tags).
    * **Step 2:** Bulk Updates Variant Prices via `productVariantsBulkUpdate`.
    * **Step 3:** Asynchronously uploads media via `productCreateMedia`.
* **Smart Rate Limiting:** Automatically detects `429 Too Many Requests` and retries with exponential backoff.
* **Secure Configuration:** Uses `.env` variables to keep API tokens safe.

## 🛠️ Tech Stack

* **Language:** Python 3.10+
* **API:** Shopify Admin GraphQL API (Version 2024-10)
* **Libraries:**
    * `pandas` / `openpyxl` (Data Processing)
    * `requests` (HTTP/GraphQL Networking)
    * `python-dotenv` (Security)

## ⚙️ Installation & Setup
1.  **Install Dependencies**
    ```bash
    pip install pandas openpyxl requests python-dotenv
    ```

2.  **Configure Environment Variables**
    Create a `.env` file in the root directory and add your store credentials:
    ```env
    SHOPIFY_SHOP=your-store-name
    SHOPIFY_ADMIN_TOKEN=shpat_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
    SHOPIFY_API_VERSION=2024-10
    ```

3.  **Prepare Data**
    Ensure your `products.xlsx` file is in the root folder with the following columns:
    * `Title`
    * `Description`
    * `Price`
    * `SKU`
    * `Image URL` (Optional)

## ▶️ Usage

Run the script from your terminal:

```bash
python sync_products.py
