import logging

from airflow.providers.microsoft.mssql.hooks.mssql import MsSqlHook
from airflow.providers.postgres.hooks.postgres import PostgresHook

from etl.configuracoes import CONEXAO_DESTINO, CONEXAO_ORIGEM


LOG = logging.getLogger(__name__)


def obter_conexao_sql_server():
    return MsSqlHook(mssql_conn_id=CONEXAO_ORIGEM)


def obter_conexao_postgres():
    return PostgresHook(postgres_conn_id=CONEXAO_DESTINO)

def testar_conexao_sql_server():
    hook_origem = obter_conexao_sql_server()
    dados_conexao = hook_origem.get_connection(hook_origem.get_conn_id())

    if not dados_conexao.login or not dados_conexao.password:
        raise ValueError(
            "A Connection adventureworks_mssql está incompleta. "
            "Informe Login e Password no painel Admin -> Connections."
        )

    conexao_origem = hook_origem.get_conn()
    try:
        with conexao_origem.cursor() as cursor:
            cursor.execute("SELECT 1")
            resultado = cursor.fetchone()

        if resultado is None or resultado[0] != 1:
            raise ValueError("O SQL Server não respondeu ao teste de conexão.")
        LOG.info("Conexão com SQL Server aprovada.")
    finally:
        conexao_origem.close()

def testar_conexao_postgres():
    conexao_destino = obter_conexao_postgres().get_conn()
    try:
        with conexao_destino.cursor() as cursor:
            cursor.execute("SELECT 1")
            resultado = cursor.fetchone()

        if resultado is None or resultado[0] != 1:
            raise ValueError("O PostgreSQL não respondeu ao teste de conexão.")
        LOG.info("Conexão com PostgreSQL aprovada.")
    finally:
        conexao_destino.close()


def validar_estruturas():
    conexao_destino = obter_conexao_postgres().get_conn()

    try:
        with conexao_destino.cursor() as cursor:
            cursor.execute(
                """
                SELECT table_schema, table_name
                FROM information_schema.tables
                WHERE table_schema IN ('dw', 'ctl')
                """
            )
            tabelas = {
                f"{nome_schema}.{nome_tabela}"
                for nome_schema, nome_tabela in cursor.fetchall()
            }

        tabelas_obrigatorias = {
            "dw.dim_date",
            "dw.dim_product",
            "dw.dim_customer",
            "dw.dim_territory",
            "dw.dim_salesperson",
            "dw.fact_sales",
            "ctl.watermark",
        }
        tabelas_ausentes = sorted(tabelas_obrigatorias - tabelas)

        if tabelas_ausentes:
            raise ValueError(
                "Estruturas obrigatórias ausentes: "
                + ", ".join(tabelas_ausentes)
            )

        LOG.info("Estruturas do Data Warehouse encontradas.")
    finally:
        conexao_destino.close()
