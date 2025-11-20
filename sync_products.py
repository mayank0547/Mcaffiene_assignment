import pandas as pd
import requests
import time
import json
import os
from dotenv import load_dotenv

# --- LOAD ENVIRONMENT VARIABLES ---
# Load variables from the .env file in the same directory
load_dotenv()

# Retrieve variables
SHOP_NAME = os.getenv("SHOPIFY_SHOP")
ACCESS_TOKEN = os.getenv("SHOPIFY_ADMIN_TOKEN")
API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2024-04")

# Basic Validation to prevent crashing later
if not SHOP_NAME or not ACCESS_TOKEN:
    print("❌ ERROR: Missing environment variables.")
    print("   Please ensure SHOPIFY_SHOP and SHOPIFY_ADMIN_TOKEN are in your .env file.")
    exit()

# Handle URL construction (whether you put 'myshopify.com' in the env or not)
if "myshopify.com" not in SHOP_NAME:
    SHOP_URL = f"{SHOP_NAME}.myshopify.com"
else:
    SHOP_URL = SHOP_NAME

GRAPHQL_URL = f"https://{SHOP_URL}/admin/api/{API_VERSION}/graphql.json"

HEADERS = {
    "X-Shopify-Access-Token": ACCESS_TOKEN,
    "Content-Type": "application/json"
}

# --- HELPER: RUN QUERY ---
def run_query(query, variables=None):
    try:
        response = requests.post(GRAPHQL_URL, json={'query': query, 'variables': variables}, headers=HEADERS)
        
        if response.status_code == 429:
            print("  !! Rate limit hit. Pausing...")
            time.sleep(2)
            return run_query(query, variables)
        
        if response.status_code != 200:
            print(f"  XX HTTP Error {response.status_code}: {response.text}")
            return None

        result = response.json()
        if 'errors' in result:
            print(f"  XX GraphQL Error: {result['errors'][0]['message']}")
            return None
            
        return result
    except Exception as e:
        print(f"  XX Connection Error: {e}")
        return None

# --- 1. FIND PRODUCT (Returns Product ID AND Variant ID) ---
def find_product_data(handle):
    query = """
    query($query: String!) {
      products(first: 1, query: $query) {
        nodes {
          id
          variants(first: 1) { nodes { id } }
        }
      }
    }
    """
    variables = {"query": f"handle:{handle}"}
    data = run_query(query, variables)
    
    if data and data['data']['products']['nodes']:
        node = data['data']['products']['nodes'][0]
        pid = node['id']
        vid = node['variants']['nodes'][0]['id']
        return pid, vid
    return None, None

# --- 2. CREATE PRODUCT SHELL (Title/Desc ONLY) ---
def create_product_shell(row, handle):
    mutation = """
    mutation productCreate($input: ProductInput!) {
      productCreate(input: $input) {
        product {
          id
          variants(first: 1) { nodes { id } }
        }
        userErrors { field message }
      }
    }
    """
    # NOTE: No 'variants' field here! Bypasses the error.
    product_input = {
        "title": row['Title'],
        "handle": handle,
        "descriptionHtml": str(row.get('Description', '')),
        "vendor": str(row.get('Vendor', '')),
        "productType": str(row.get('Type', '')),
        "tags": str(row.get('Tags', '')).split(',')
    }
    
    result = run_query(mutation, {"input": product_input})
    
    if result and result['data']['productCreate']['product']:
        print("  -> ✅ Product Shell Created")
        pid = result['data']['productCreate']['product']['id']
        vid = result['data']['productCreate']['product']['variants']['nodes'][0]['id']
        return pid, vid
    elif result:
         print(f"  XX Create Failed: {result['data']['productCreate']['userErrors']}")
    return None, None

# --- 3. UPDATE PRICE (Bulk Mutation) ---
def update_price(product_id, variant_id, price):
    mutation = """
    mutation productVariantsBulkUpdate($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
      productVariantsBulkUpdate(productId: $productId, variants: $variants) {
        userErrors { field message }
      }
    }
    """
    bulk_input = [{"id": variant_id, "price": str(price)}]
    
    result = run_query(mutation, {"productId": product_id, "variants": bulk_input})
    if result and not result['data']['productVariantsBulkUpdate']['userErrors']:
        print(f"  -> Price Synced: {price}")

# --- 4. ADD IMAGE ---
def create_media(product_id, image_url):
    if not image_url: return
    mutation = """
    mutation productCreateMedia($productId: ID!, $media: [CreateMediaInput!]!) {
      productCreateMedia(productId: $productId, media: $media) {
        userErrors { field message }
      }
    }
    """
    media_input = [{"originalSource": image_url, "mediaContentType": "IMAGE"}]
    result = run_query(mutation, {"productId": product_id, "media": media_input})
    if result and not result['data']['productCreateMedia']['userErrors']:
        print("  -> Image Added")

# --- MAIN ---
def main():
    print(f"--- Syncing products.xlsx (Env Mode) ---")
    print(f"--- Shop: {SHOP_URL} ---")
    
    try:
        df = pd.read_excel("products.xlsx")
        df = df.fillna('')
        df.columns = [c.strip() for c in df.columns]
    except Exception as e:
        print(f"Error reading Excel: {e}")
        return

    # Find Image Column
    img_col = None
    for potential in ['Image URL', 'Image Src', 'Image']:
        if potential in df.columns:
            img_col = potential
            break

    for index, row in df.iterrows():
        handle = str(row['Title']).lower().strip().replace(' ', '-').replace("'", "")
        image_url = str(row[img_col]).strip() if img_col else None
        if image_url and image_url.lower() == 'nan': image_url = None

        print(f"\nProcessing: {row['Title']}...")

        # 1. Find or Create
        pid, vid = find_product_data(handle)
        
        if not pid:
            # If not found, Create Shell
            pid, vid = create_product_shell(row, handle)

        # 2. If we have valid IDs, update the rest
        if pid and vid:
            update_price(pid, vid, row['Price'])
            create_media(pid, image_url)
        
        time.sleep(0.6)

    print("\n--- Sync Complete! ---")

if __name__ == "__main__":
    main()