from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

from etl.conexoes import (
    testar_conexao_sql_server,
    testar_conexao_postgres,
    validar_estruturas,
)


with DAG(
    dag_id="teste_conexoes_adventureworks",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["adventureworks", "verificacao"],
) as dag:
    tarefa_sql_server = PythonOperator(
        task_id="testar_conexao_sql_server",
        python_callable=testar_conexao_sql_server,
    )
    tarefa_postgres = PythonOperator(
        task_id="testar_conexao_postgres",
        python_callable=testar_conexao_postgres,
    )
    tarefa_validar_estruturas = PythonOperator(
        task_id="verificar_estruturas",
        python_callable=validar_estruturas,
    )
    tarefa_sql_server >> tarefa_validar_estruturas
    tarefa_postgres >> tarefa_validar_estruturas
