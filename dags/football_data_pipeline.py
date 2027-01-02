from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.extract.football_data_extractor import extract_football_data
from src.transform.football_data_transformer import transform_football_data


def load_data():
    """Load transformed data into PostgreSQL."""
    from src.load.football_data_loader import main

    main()


with DAG(
    dag_id="premier_league_data_pipeline",
    description="Premier League ETL pipeline",
    start_date=datetime(2024, 8, 1),
    schedule=None,
    catchup=False,
    tags=["premier-league", "etl"],
) as dag:

    extract_task = PythonOperator(
        task_id="extract_data",
        python_callable=extract_football_data,
    )

    transform_task = PythonOperator(
        task_id="transform_data",
        python_callable=transform_football_data,
    )

    load_task = PythonOperator(
        task_id="load_data",
        python_callable=load_data,
    )

    extract_task >> transform_task >> load_task
