import pandas as pd

# 1. Read your Shopify Export CSV
input_file = "products_export_1.csv"  # Make sure this matches your file name
df = pd.read_csv(input_file)

# 2. Select and Rename Columns to match the Assignment Requirements
#    Shopify CSV Column       ->   Assignment Excel Header
column_mapping = {
    'Title':                  'Title',
    'Body (HTML)':            'Description',
    'Vendor':                 'Vendor',
    'Type':                   'Type',
    'Tags':                   'Tags',
    'Option1 Value':          'Option1 Value',
    'Variant Price':          'Price',
    'Variant SKU':            'SKU',
    'Image Src':              'Image URL'
}

# 3. Create the new dataframe
new_df = df[column_mapping.keys()].rename(columns=column_mapping)

# 4. Save as Excel (.xlsx)
output_file = "products.xlsx"
new_df.to_excel(output_file, index=False)

print(f"✅ Success! Created '{output_file}' with {len(new_df)} products.")