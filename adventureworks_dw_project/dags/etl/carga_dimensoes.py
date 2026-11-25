from etl.extracao import DIMENSOES
from etl.incremental import executar_carga_incremental


def carregar_dimensao(nome_dimensao):
    consulta, colunas, chave_negocio = DIMENSOES[nome_dimensao]
    executar_carga_incremental(
        nome_pipeline=nome_dimensao,
        consulta_origem=consulta,
        colunas=colunas,
        chave_negocio=chave_negocio,
    )

def carregar_dimensao_produtos():
    carregar_dimensao("product")

def carregar_dimensao_clientes():
    carregar_dimensao("customer")

def carregar_dimensao_territorios():
    carregar_dimensao("territory")

def carregar_dimensao_vendedores():
    carregar_dimensao("salesperson")
