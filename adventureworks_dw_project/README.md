# AdventureWorks — Data Warehouse

Projeto acadêmico que integra o SQL Server AdventureWorks2016 ao PostgreSQL por meio do Apache Airflow. Os dados são organizados em um modelo estrela com uma tabela fato de vendas e cinco dimensões.

## Arquitetura

- SQL Server: banco de origem do AdventureWorks2016.
- PostgreSQL: banco de metadados do Airflow e destino do Data Warehouse.
- Apache Airflow 3.1.8: agendamento e execução das tarefas.
- LocalExecutor: executa tarefas localmente, sem Redis, Worker dedicado ou Triggerer.
- PostgreSQL: porta externa `5433` para DBeaver e porta interna `5432` para o Airflow.
- Interface do Airflow: `http://localhost:8080`.

## Estrutura

```text
dags/
  dag_adventureworks.py
  dag_teste_conexao.py
  etl/
    conexoes.py
    extracao.py
    transformacao.py
    carga_dimensoes.py
    carga_fato.py
    incremental.py
    validacao.py
sql/
docs/
tests/
```

## Pré-requisitos

- Docker Desktop com WSL 2.
- SQL Server com o banco `AdventureWorks2016` acessível pelo contêiner.
- Providers Microsoft MSSQL e PostgreSQL presentes na imagem Docker.
- PostgreSQL destino criado no mesmo volume do Compose.

O projeto não inclui backup do AdventureWorks, senhas ou dados modificados.

## Subir os serviços

Na raiz do repositório:

```powershell
Copy-Item .env.example .env
docker compose build
docker compose up -d
docker compose ps
```

Edite `.env` antes de subir em ambiente real e gere uma chave Fernet válida. Os dados do volume `postgres-db-volume` são preservados.

## Configurar Connections

No painel `Admin -> Connections`, cadastre:

| ID | Tipo | Campos principais |
|---|---|---|
| `adventureworks_mssql` | Microsoft SQL Server | Host acessível pelo contêiner, Schema `AdventureWorks2016`, Login e Password |
| `adventureworks_postgres` | Postgres | Host `postgres`, Banco `adventureworks_dw`, Porta `5432`, Login e Password |

No Windows, um SQL Server instalado no computador normalmente pode ser acessado pelo host `host.docker.internal`.

Não coloque credenciais do ETL no código ou no Git.

## Preparar o banco destino

O DBeaver pode conectar em `localhost:5433`. Execute uma única vez:

```sql
CREATE DATABASE adventureworks_dw;
```

Selecione o banco `adventureworks_dw`, então execute `sql/criar_data_warehouse.sql`.

## Executar o projeto

1. Ative `teste_conexoes_adventureworks` e execute a DAG.
2. Confirme que os testes de SQL Server, PostgreSQL e estruturas passaram.
3. Ative `adventureworks_star_incremental`.
4. Execute manualmente a DAG.
5. Observe a ordem das tarefas no Grid ou Graph.

O LocalExecutor usa pouca infraestrutura adicional. O nível de paralelismo está limitado no Compose.

## Fluxo da DAG

1. Testar SQL Server.
2. Testar PostgreSQL.
3. Verificar estruturas.
4. Carregar produtos.
5. Carregar clientes.
6. Carregar territórios.
7. Carregar vendedores.
8. Garantir datas.
9. Carregar fato.
10. Validar dados.

As dimensões independentes podem executar em paralelo. O fato só inicia após todas as dimensões e as datas.

## Carga incremental

A estratégia consulta `ModifiedDate`, usa uma janela de segurança de dois dias e mantém o último processamento em `ctl.watermark`. O PostgreSQL usa `INSERT ON CONFLICT DO UPDATE`.

Na primeira execução, o watermark retorna à data inicial e realiza a carga histórica. Nas próximas execuções, processa apenas o intervalo incremental. O watermark é atualizado na mesma transação dos dados. Qualquer erro executa rollback.

Limitações:

- Exclusões físicas na origem não são detectadas.
- O modelo não usa CDC ou Change Tracking.
- Mudanças que não atualizam `ModifiedDate` não são detectadas.
- A dimensão é Tipo 1.
- `standard_cost` gera custo estimado, não margem contábil.

Não existe carga completa automática em todas as execuções e nenhuma tabela definitiva recebe `TRUNCATE`.

## Consultar dados no DBeaver

```sql
SELECT * FROM ctl.watermark ORDER BY pipeline;

SELECT COUNT(*) AS linhas,
       COUNT(DISTINCT sales_order_id) AS pedidos
FROM dw.fact_sales;

SELECT sales_order_id, sales_order_detail_id, COUNT(*)
FROM dw.fact_sales
GROUP BY sales_order_id, sales_order_detail_id
HAVING COUNT(*) > 1;
```

Execute `sql/indicadores.sql` para os dez indicadores.

O ranking de produtos usa a soma das unidades vendidas. O prazo médio de envio
é calculado uma vez por pedido, evitando contar repetidamente o mesmo prazo
para cada item do pedido. A margem continua sendo estimada com `standard_cost`.

## Validar no Airflow

```powershell
docker compose exec airflow-apiserver airflow dags list
docker compose exec airflow-apiserver airflow dags test adventureworks_star_incremental 2026-11-25
docker compose logs --tail=200 airflow-scheduler
```

O `dags test` não deve ser usado como substituto da carga real; ele confirma o comportamento dos módulos em ambiente controlado.

## Testes locais

```powershell
python -m compileall -q adventureworks_dw_project/dags
python adventureworks_dw_project/tests/test_static.py
docker compose config --quiet
```

## Erros comuns

- DAG ausente: confirme que `AIRFLOW_PROJ_DIR` aponta para `./adventureworks_dw_project`.
- Conexão SQL Server recusada: use `host.docker.internal` ou confirme a rede do contêiner.
- Estrutura ausente: execute `sql/criar_data_warehouse.sql` no banco `adventureworks_dw`.
- Porta ocupada: confirme que a porta local `5433` está livre.
- Execução não inicia: confirme que a DAG está ativada e os logs da task.
