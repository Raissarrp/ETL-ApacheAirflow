from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator

from etl.conexoes import (
    testar_conexao_sql_server,
    testar_conexao_postgres,
    validar_estruturas,
)
from etl.carga_dimensoes import (
    carregar_dimensao_produtos,
    carregar_dimensao_clientes,
    carregar_dimensao_territorios,
    carregar_dimensao_vendedores,
)
from etl.carga_fato import carregar_vendas, garantir_datas
from etl.validacao import validar_carga


with DAG(
    dag_id="adventureworks_star_incremental",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "student",
        "retries": 2,
        "retry_delay": timedelta(minutes=3),
    },
    tags=["adventureworks", "etl", "star-schema"],
) as dag:
    tarefa_testar_sql_server = PythonOperator(
        task_id="testar_conexao_sql_server",
        python_callable=testar_conexao_sql_server,
    )
    tarefa_testar_postgres = PythonOperator(
        task_id="testar_conexao_postgres",
        python_callable=testar_conexao_postgres,
    )
    tarefa_validar_estruturas = PythonOperator(
        task_id="verificar_estruturas",
        python_callable=validar_estruturas,
    )
    tarefa_produtos = PythonOperator(
        task_id="carregar_dimensao_produtos",
        python_callable=carregar_dimensao_produtos,
    )
    tarefa_clientes = PythonOperator(
        task_id="carregar_dimensao_clientes",
        python_callable=carregar_dimensao_clientes,
    )
    tarefa_territorios = PythonOperator(
        task_id="carregar_dimensao_territorios",
        python_callable=carregar_dimensao_territorios,
    )
    tarefa_vendedores = PythonOperator(
        task_id="carregar_dimensao_vendedores",
        python_callable=carregar_dimensao_vendedores,
    )
    tarefa_datas = PythonOperator(
        task_id="garantir_datas",
        python_callable=garantir_datas,
    )
    tarefa_carregar_vendas = PythonOperator(
        task_id="carregar_fato_vendas",
        python_callable=carregar_vendas,
    )
    tarefa_validar_dados = PythonOperator(
        task_id="validar_dados",
        python_callable=validar_carga,
    )

    tarefa_testar_sql_server >> tarefa_validar_estruturas
    tarefa_testar_postgres >> tarefa_validar_estruturas

    tarefa_validar_estruturas >> [
        tarefa_produtos,
        tarefa_clientes,
        tarefa_territorios,
        tarefa_vendedores,
        tarefa_datas,
    ]

    [
        tarefa_produtos,
        tarefa_clientes,
        tarefa_territorios,
        tarefa_vendedores,
    ] >> tarefa_carregar_vendas

    tarefa_datas >> tarefa_carregar_vendas
    tarefa_carregar_vendas >> tarefa_validar_dados
