import pandas as pd
from src.transformation.transform_orders import (transform_orders,calculate_delivery_metrics,print_delivery_report)
import pytest
import src.transformation.transform_orders as orders_pipeline


def test_transform_orders_converts_dates():

    orders = pd.DataFrame({
        "order_purchase_timestamp": ["2017-10-02 10:00:00"],
        "order_approved_at": ["2017-10-02 11:00:00"],
        "order_delivered_carrier_date": ["2017-10-03 12:00:00"],
        "order_delivered_customer_date": ["2017-10-05 13:00:00"],
        "order_estimated_delivery_date": ["2017-10-06 00:00:00"]
    })

    result = transform_orders(orders)

    date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

    for column in date_columns:
        assert pd.api.types.is_datetime64_any_dtype(
        result[column])

def test_transform_orders_does_not_modify_original():
    orders = pd.DataFrame({
            "order_purchase_timestamp": ["2017-10-02 10:00:00"],
            "order_approved_at": ["2017-10-02 11:00:00"],
            "order_delivered_carrier_date": ["2017-10-03 12:00:00"],
            "order_delivered_customer_date": ["2017-10-05 13:00:00"],
            "order_estimated_delivery_date": ["2017-10-06 00:00:00"]
        })
         
    orders_original=orders.copy(deep=True)
        
    transform_orders(orders)

    pd.testing.assert_frame_equal(orders,orders_original)


def test_calculate_delivery_metrics():
    orders = pd.DataFrame({
        "order_status": [
            "delivered",
            "delivered",
            "delivered",
            "canceled"
        ],
        "order_purchase_timestamp": pd.to_datetime([
            "2020-01-01 10:00:00",
            "2020-01-01 10:00:00",
            "2020-01-01 10:00:00",
            "2020-01-01 10:00:00"
        ]),
        "order_delivered_customer_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-02 10:00:00",
            "2020-01-04 08:00:00",
            None
        ]),
        "order_estimated_delivery_date": pd.to_datetime([
            "2020-01-03 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-04 20:00:00",
            "2020-01-06 00:00:00"
        ])
    })
    metrics=calculate_delivery_metrics(orders)

    assert metrics["delivered_orders"] == 3
    assert metrics["late_orders"] == 1
    assert metrics["early_orders"] == 1
    assert metrics["on_time_orders"] == 1
    assert metrics["average_delivery_days"] == 2.64
    assert metrics["late_delivery_pct"]==33.33
    assert metrics["early_delivery_pct"]==33.33
    assert metrics["on_time_delivery_pct"]==33.33


def test_canceled_delivery():
    orders = pd.DataFrame({
            "order_status": [
                "canceled",
                "canceled"
            ],
            "order_purchase_timestamp": pd.to_datetime([
                "2020-01-01 10:00:00",
                "2020-01-01 10:00:00"
            ]),
            "order_delivered_customer_date": pd.to_datetime([
                None,
                None
            ]),
            "order_estimated_delivery_date": pd.to_datetime([
                "2020-01-03 10:00:00",
                "2020-01-05 10:00:00"
            ])
        })
    metrics=calculate_delivery_metrics(orders)

    assert metrics["delivered_orders"] == 0
    assert metrics["late_orders"] == 0
    assert metrics["early_orders"] == 0
    assert metrics["on_time_orders"] == 0
    assert metrics["average_delivery_days"] is None
    assert metrics["late_delivery_pct"]==0
    assert metrics["early_delivery_pct"]==0
    assert metrics["on_time_delivery_pct"]==0
    assert metrics["sum_percenteges"]==0

def test_missing_values():
    orders=pd.DataFrame({
        "order_status":[
            "delivered",
            "delivered",
            "delivered"
        ],
        "order_purchase_timestamp":pd.to_datetime([
            "2020-01-01 10:00:00",
            None,
            "2020-01-01 10:00:00"
        ]),
        "order_delivered_customer_date":pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-06 10:00:00",
            None
        ]),
        "order_estimated_delivery_date":pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00"
        ])
    })
    metrics=calculate_delivery_metrics(orders)

    assert metrics["delivered_orders"]==1


def test_calculate_delivery_metrics_missing_column():
    orders=pd.DataFrame({
        "order_status":[
            "delivered",
            "delivered",
            "delivered"

        ],
        "order_delivered_customer_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-06 10:00:00",
            None
        ]),
        "order_estimated_delivery_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00"
        ])
    })

    with pytest.raises(KeyError) as exc_info:
        calculate_delivery_metrics(orders)

    assert "order_purchase_timestamp" in str(exc_info.value)


def test_calculate_delivery_metrics_multiple_missing_columns():
    orders=pd.DataFrame({
        "order_status": [
            "delivered",
            "delivered",
            "delivered"
        ],
        "order_estimated_delivery_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00"
        ])

    })
    with pytest.raises(KeyError) as exc_info:
        calculate_delivery_metrics(orders)

    assert "order_purchase_timestamp" in str(exc_info.value)
    assert "order_delivered_customer_date" in str(exc_info.value)


def test_transform_orders_missing_column():
    orders=pd.DataFrame({
            "order_purchase_timestamp": pd.to_datetime([
                "2020-01-05 10:00:00",
                "2020-01-04 10:00:00",
                "2020-01-03 10:00:00"
            ]),
            "order_delivered_carrier_date": pd.to_datetime([
                "2020-01-05 10:00:00",
                "2020-01-05 10:00:00",
                "2020-01-05 10:00:00"
            ]),
            "order_delivered_customer_date": pd.to_datetime([
                "2020-01-06 10:00:00",
                "2020-01-07 10:00:00",
                "2020-01-07 10:00:00"
            ]),
             "order_estimated_delivery_date": pd.to_datetime([
                "2020-01-07 10:00:00",
                "2020-01-07 10:00:00",
                "2020-01-07 10:00:00"
            ]),
    
        })
    
    with pytest.raises(KeyError) as exc_info:
        transform_orders(orders)

    assert "order_approved_at" in str(exc_info.value)  


def test_transform_orders_multiple_missing_columns():
    orders=pd.DataFrame({
            "order_delivered_carrier_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00"
            ]),
            "order_estimated_delivery_date": pd.to_datetime([
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00",
            "2020-01-05 10:00:00"
            ]),
            "order_delivered_customer_date": pd.to_datetime([
            "2020-01-06 10:00:00",
            "2020-01-07 10:00:00",
            "2020-01-07 10:00:00"
]),
    })

    with pytest.raises(KeyError) as exc_info:
        transform_orders(orders)

    assert "order_approved_at" in str(exc_info.value)
    assert "order_purchase_timestamp" in str(exc_info.value)


def test_print_delivery_report_without_deliveries(capsys):
    metrics={
        "delivered_orders":0,
        "average_delivery_days":None,
        "late_orders":0,
        "early_orders":0,
        "on_time_orders":0,
        "late_delivery_pct":0,
        "early_delivery_pct":0,
        "on_time_delivery_pct":0,
        "sum_percenteges":0
    }
    print_delivery_report(metrics)

    captured = capsys.readouterr()

    assert "N/A" in captured.out


def test_print_delivery_report_with_deliveries(capsys):
    metrics={
            "delivered_orders":3,
            "average_delivery_days":12.56,
            "late_orders":1,
            "early_orders":1,
            "on_time_orders":1,
            "late_delivery_pct":33.33,
            "early_delivery_pct":33.33,
            "on_time_delivery_pct":33.33,
            "sum_percenteges":100
        }
    print_delivery_report(metrics)

    captured=capsys.readouterr()

    assert "12.56" in captured.out


def test_main_creates_processed_file(tmp_path, monkeypatch):

    orders_inputs=pd.DataFrame({
        "order_status":[
            "delivered",
            "canceled"],

        "order_purchase_timestamp":pd.to_datetime([
            "2020-01-01 10:00:00",
            "2020-01-02 10:00:00"
            ]),
        "order_approved_at":pd.to_datetime([
            "2020-01-01 10:00:00",
            "2020-01-02 10:00:00"
   
            ]),
        "order_delivered_carrier_date":pd.to_datetime([
            "2020-01-01 10:00:00",
            None      
            ]),
        "order_delivered_customer_date":pd.to_datetime([
            "2020-01-03 10:00:00",
            None        
            ]),
        "order_estimated_delivery_date":pd.to_datetime([
            "2020-01-04 10:00:00",
            "2020-01-06 10:00:00"        
            ])
    
    })

    input_path=tmp_path/"order_inputs.csv"

    orders_inputs.to_csv(input_path,index=False)

    monkeypatch.setattr(orders_pipeline,"orders_path",input_path)

    output_dir=tmp_path/"processed"

    monkeypatch.setattr(orders_pipeline,"PROCESSED_DATA_DIR",output_dir)

    orders_pipeline.main()

    processed_file = output_dir / "orders_transformed.csv"

    assert processed_file.exists()

    processed_df = pd.read_csv(processed_file,parse_dates=orders_pipeline.date_columns)

    assert len(processed_df) == 2
    assert processed_df["order_status"].tolist()==["delivered","canceled"]

    for column in orders_pipeline.date_columns:
        print(processed_df[column].dtype)
        #assert pd.api.types.is_datetime64_any_dtype(processed_df[column])

    '''
    1-Se crea la ruta temporal
    2-Leer el csv con 2 pedidos
    3-Con monkeypatch le decimos que en orders pipelines (correspondiente a transform_orders) la ruta q usa de orders_path: 
    PROJECT_ROOT/"data"/"raw"/"olist_orders_dataset.csv" en vez de esa use la ruta temporal creada previamente
    4-Ejecuto main (). Se hacen las tranformaciones
    5-Creo la ruta temporal para el output
    6-Con monkeypatch para order pipelines (correspondiente a transform orders) use la ruta temporal en processed
    7-Ahi deposite el fichero orders_transform
    8-Hacer la prueba assert
    '''

    

