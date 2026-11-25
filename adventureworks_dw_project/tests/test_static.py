from pathlib import Path
import ast

raiz = Path(__file__).resolve().parents[1]

arquivos_python = [
    raiz / "dags/dag_adventureworks.py",
    raiz / "dags/dag_teste_conexao.py",
    raiz / "dags/etl/conexoes.py",
    raiz / "dags/etl/extracao.py",
    raiz / "dags/etl/transformacao.py",
    raiz / "dags/etl/carga_dimensoes.py",
    raiz / "dags/etl/carga_fato.py",
    raiz / "dags/etl/incremental.py",
    raiz / "dags/etl/validacao.py",
]

for arquivo in arquivos_python:
    ast.parse(arquivo.read_text())

dag_principal = (raiz / "dags/dag_adventureworks.py").read_text()
dag_teste = (raiz / "dags/dag_teste_conexao.py").read_text()
conexoes = (raiz / "dags/etl/conexoes.py").read_text()
incremental = (raiz / "dags/etl/incremental.py").read_text()

assert "MsSqlHook" in conexoes
assert "PostgresHook" in conexoes
assert "mssql_conn_id=CONEXAO_ORIGEM" in conexoes
assert "postgres_conn_id=CONEXAO_DESTINO" in conexoes
assert "ON CONFLICT" in incremental
assert "last_modified" in incremental
assert "password=" not in incremental.lower()

assert 'dag_id="teste_conexoes_adventureworks"' in dag_teste
assert "schedule=None" in dag_teste
assert 'task_id="testar_conexao_sql_server"' in dag_teste
assert 'task_id="testar_conexao_postgres"' in dag_teste

assert 'task_id="testar_conexao_sql_server"' in dag_principal
assert 'task_id="testar_conexao_postgres"' in dag_principal
assert 'task_id="verificar_estruturas"' in dag_principal
assert 'task_id="carregar_dimensao_produtos"' in dag_principal
assert 'task_id="carregar_dimensao_clientes"' in dag_principal
assert 'task_id="carregar_dimensao_territorios"' in dag_principal
assert 'task_id="carregar_dimensao_vendedores"' in dag_principal
assert 'task_id="garantir_datas"' in dag_principal
assert 'task_id="carregar_fato_vendas"' in dag_principal
assert 'task_id="validar_dados"' in dag_principal

kpis = (raiz / "sql/indicadores.sql").read_text()
assert kpis.count(";") == 10

compose = (raiz.parent / "docker-compose.yaml").read_text()
assert "LocalExecutor" in compose
assert "CeleryExecutor" not in compose
assert "redis:" not in compose
assert "airflow-worker:" not in compose
assert "airflow-triggerer:" not in compose
assert "flower:" not in compose
assert '"5433:5432"' in compose
assert '"8080:8080"' in compose

print("Testes estáticos aprovados.")
