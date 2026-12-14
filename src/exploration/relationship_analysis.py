import pandas as pd
from pathlib import Path
import json

def load_one_csv(file_path):

    df = pd.read_csv(file_path)

    return df


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR=PROJECT_ROOT/"reports"

FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}


def load_tables(data_dir):

    tables = {}

    for table_name, filename in FILES.items():

        file_path = data_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        df=load_one_csv(file_path)
        tables[table_name] = df

    return tables


def check_primary_key(source_df,columns):
    
    null_values=int(source_df[columns].isna().any(axis=1).sum())
    
    duplicate_values=source_df.duplicated(subset=columns).sum()

    report={"null_values": null_values,
            "duplicate_values": int(duplicate_values)}
    return report


def check_foreign_key(source_df,source_column,target_df,target_column):

    null_values=source_df[source_column].isna().sum()

    orphan_records=source_df[source_df[source_column].notna()&~source_df[source_column].isin(target_df[target_column])]

    report={"null_values": int(null_values),
                "orphan_records": len(orphan_records)}
    return report


def main():

    tables = load_tables(RAW_DATA_DIR)

    # Get DataFrames from tables dictionary

    customers_df = tables["customers"]
    orders_df = tables["orders"]
    orders_items_df = tables["order_items"]
    payments_df = tables["payments"]
    products_df = tables["products"]
    sellers_df = tables["sellers"]
    category_translation_df = tables["category_translation"]

    for table_name, df in tables.items():
        print(f"{table_name}: {df.shape[0]} rows, {df.shape[1]} columns")


    pk_results={
        "customers": check_primary_key(tables["customers"],["customer_id"]),
        "orders": check_primary_key(tables["orders"],["order_id"]),
        "products": check_primary_key(tables["products"],["product_id"]),
        "sellers": check_primary_key(tables["sellers"],["seller_id"]),
        "order_items": check_primary_key(tables["order_items"],["order_id","order_item_id"]),
        "payments": check_primary_key(tables["payments"],["order_id","payment_sequential"]),
        "category_translation": check_primary_key(tables["category_translation"],["product_category_name"])
        }
    
    print("\nPRIMARY KEY QUALITY REPORT")
    print("*"*50)
    
    for table_name,report in pk_results.items():
    
        print(f"\ndf:{table_name}")
        print(f"Null values: {report['null_values']}")
        print(f"Duplicate values: {report['duplicate_values']}")


    fk_results={
        "orders -> customers": check_foreign_key(orders_df,"customer_id",customers_df,"customer_id"),
        "orders_items -> orders": check_foreign_key(orders_items_df,"order_id",orders_df,"order_id"),
        "orders_items -> products": check_foreign_key(orders_items_df,"product_id",products_df,"product_id"),
        "orders_items -> sellers": check_foreign_key(orders_items_df,"seller_id",sellers_df,"seller_id"),
        "payments -> orders": check_foreign_key(payments_df,"order_id",orders_df,"order_id"),
        "products -> category_translation": check_foreign_key(products_df,"product_category_name",category_translation_df,"product_category_name"),     
    }

    print("\nFOREIGN KEY QUALITY REPORT")
    print("*"*50)

    for relationships,report in fk_results.items():
        
        print(f"\nRelationship : {relationships}")
        print(f"Null values: {report['null_values']}")
        print(f"Unmatched records: {report['orphan_records']}")

    quality_report={}

    quality_report["primary_keys"]=pk_results
    quality_report["foreign_keys"]=fk_results

    quality_report["tables"]={}

    for table_name,df in tables.items():

        quality_report["tables"][table_name]={
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1])
        }
    print(quality_report)


    REPORTS_DIR.mkdir(parents=True,exist_ok=True)
    report_path=REPORTS_DIR/"data_quality_report.json"
    with report_path.open("w",encoding="utf-8") as file:
        json.dump(quality_report,file,indent=4,ensure_ascii=False)   
    print(f"Report gnerated: {report_path}")


    with report_path.open("r",encoding="utf-8") as file:
        loaded_report=json.load(file)
    print(loaded_report.keys())                 


if __name__ == "__main__":
    main()
