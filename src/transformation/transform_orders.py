import pandas as pd
from pathlib import Path

PROJECT_ROOT=Path(__file__).resolve().parents[2]
RAW_DATA_DIR=PROJECT_ROOT/"data"/"raw"
PROCESSED_DATA_DIR=PROJECT_ROOT/"data"/"processed"

orders_path=RAW_DATA_DIR/"olist_orders_dataset.csv"


date_columns=[
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]


def transform_orders(orders_df):
    
    missing_columns=[]

    for column in date_columns:
        if column not in orders_df.columns:
                missing_columns.append(column)
    if missing_columns:
        raise KeyError(f"Missing required columns: {missing_columns}")

    orders_df=orders_df.copy()

    for column in date_columns:
        orders_df[column]=pd.to_datetime(orders_df[column])
    
    return orders_df

    
def calculate_delivery_metrics(orders_df):

    #REQUIRED COLUMNS

    required_columns=["order_status",
                      "order_purchase_timestamp",
                      "order_delivered_customer_date",
                      "order_estimated_delivery_date"]
    missing_columns=[]

    for column in required_columns:
        if column not in orders_df.columns:
            missing_columns.append(column)
    if missing_columns:
        raise KeyError(f"Missing required columns: {missing_columns}")

    #DELIVERY PERFORMANCE

    delivered_orders=orders_df[(orders_df["order_status"]=="delivered")& 
    orders_df["order_purchase_timestamp"].notna() & 
    orders_df["order_delivered_customer_date"].notna()].copy()

    delivered_orders["delivery_days"]=(delivered_orders["order_delivered_customer_date"]
                                   -delivered_orders["order_purchase_timestamp"]).dt.total_seconds()/86400
    average_delivery_days=delivered_orders["delivery_days"].mean()

    delivered_orders["delivery_delay_days"]=(delivered_orders["order_delivered_customer_date"].dt.normalize()-
                                             delivered_orders["order_estimated_delivery_date"].dt.normalize()).dt.days


    #DELIVERY DELAY DAYS

    late_orders=(delivered_orders["delivery_delay_days"]>0).sum()

    #DELIVERY EARLY DAYS

    early_orders=(delivered_orders["delivery_delay_days"]<0).sum()

    #DELIVERY ON TIME

    on_time_orders=((delivered_orders["delivery_delay_days"]==0)).sum()

    #DELIVERY PERCENTAGE

    total_orders=len(delivered_orders)
    if total_orders==0:
        average_delivery_days=None

        late_delivery_pct=0.0
        early_delivery_pct=0.0
        on_time_delivery_pct=0.0
        total_delivered_pct=0.0
    else:
        late_delivery_pct=(late_orders/(total_orders))*100
        early_delivery_pct=(early_orders/(total_orders))*100
        on_time_delivery_pct=(on_time_orders/(total_orders))*100
        total_delivered_pct=late_delivery_pct+early_delivery_pct+on_time_delivery_pct

    metrics={"delivered_orders": len(delivered_orders),
                 "average_delivery_days":round(average_delivery_days,2) if average_delivery_days is not None else None,
                 "late_orders": late_orders,
                 "early_orders": early_orders,
                 "on_time_orders": on_time_orders,
                 "late_delivery_pct": round(float(late_delivery_pct),2),
                 "early_delivery_pct": round(float(early_delivery_pct),2),
                 "on_time_delivery_pct": round(float(on_time_delivery_pct),2),
                 "sum_percenteges": total_delivered_pct
    
        }
    
    return metrics

def print_delivery_report(metrics):

    print("\nDELIVERY PERFORMANCE REPORT")

    print(f"Delivered orders: {metrics['delivered_orders']}")
    
    if metrics['average_delivery_days'] is None:
        print("Average delivery time is N/A")
    else:
        print(f"Average delivery time: {metrics['average_delivery_days']:.2f} days")

    print(f"Late orders: {metrics['late_orders']}")
    print(f"Early orders: {metrics['early_orders']}")
    print(f"On-time orders: {metrics['on_time_orders']}")

    print(f"Late delivery percentage: {metrics['late_delivery_pct']:.2f}%")
    print(f"Early delivery percentage: {metrics['early_delivery_pct']:.2f}%")
    print(f"On-time delivery percentage: {metrics['on_time_delivery_pct']:.2f}%")
    print(f"Sum of percentages: {metrics['sum_percenteges']:.2f}%")


def main ():

    #EXTRACT

    orders_df=pd.read_csv(orders_path)

    #TRANSFORM

    orders_df=transform_orders(orders_df)

    print("\nDATE COLUMNS DATE TYPE")
    print(orders_df[date_columns].dtypes)

    print("\nMISSING DATE VALUES")
    print(orders_df[date_columns].isna().sum())

    #CALCULATE METRICS

    delivery_metrics=calculate_delivery_metrics(orders_df)

    #PRINT REPORT

    print_delivery_report(delivery_metrics)

    #LOAD DATA

    PROCESSED_DATA_DIR.mkdir(parents=True,exist_ok=True)

    orders_processed_path=PROCESSED_DATA_DIR/"orders_transformed.csv"

    orders_df.to_csv(orders_processed_path,index=False)

    print(f"Processed file saved to: {orders_processed_path}")


    #VALIDATE PROCESSED DATA

    orders_check=pd.read_csv(orders_processed_path,parse_dates=date_columns)

    print("\nPROCESSED DATA VALIDATION")

    print(f"Original rows: {len(orders_df)}")
    print(f"Processed rows: {len(orders_check)}")
    print(f"Same number of rows: {len(orders_df)==len(orders_check)} ")

    print("\nPROCESSED DATA TYPE")

    print(f"Processed rows data types: {orders_check[date_columns].dtypes}")

    print("\nPROCESSED MISSING VALUES")

    print(f"Processed missing values: {orders_check[date_columns].isna().sum()}")

if __name__ == "__main__":
    main()