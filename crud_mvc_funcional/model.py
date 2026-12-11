"""
model.py - Camada de Dados e Persistência (Model)

Responsabilidades:
  - Guardar os dados em estruturas Python (dicionários e listas);
  - Carregar e salvar essas estruturas no arquivo dados.json;
  - Operações CRUD "puras" sobre os registros em memória.

Regra da avaliação: NÃO existe input() nem print() neste arquivo.
Nenhuma regra de negócio é decidida aqui: o controller valida e o model apenas executa.

Estrutura do dados.json:
{
    "proximo_id_item": 3,
    "proximo_id_pedido": 2,
    "cardapio": [ {"id", "nome", "categoria", "preco", "disponivel"} ],
    "pedidos":  [ {"id", "mesa", "status", "criado_em",
                   "itens": [ {"id_item", "nome", "preco_unitario", "quantidade"} ]} ]
}
"""

import json
import os
from datetime import datetime

ARQUIVO_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados.json")

CATEGORIAS_VALIDAS = ("prato", "bebida")
ORDEM_STATUS = ("aberto", "em preparo", "entregue", "finalizado")
CAMPOS_EDITAVEIS_ITEM = ("nome", "categoria", "preco", "disponivel")


# ----------------------------------------------------------------------
# Persistência em arquivo JSON
# ----------------------------------------------------------------------
def estrutura_vazia():
    """Retorna a estrutura inicial dos dados (sistema sem nenhum registro)."""
    return {
        "proximo_id_item": 1,
        "proximo_id_pedido": 1,
        "cardapio": [],
        "pedidos": [],
    }


def carregar_dados(caminho=ARQUIVO_JSON):
    """
    Lê o arquivo JSON e devolve o dicionário principal.
    - Arquivo inexistente  -> devolve a estrutura vazia.
    - JSON inválido        -> levanta ValueError (o controller decide o que fazer).
    """
    if not os.path.exists(caminho):
        return estrutura_vazia()

    with open(caminho, "r", encoding="utf-8") as arquivo:
        try:
            dados = json.load(arquivo)
        except json.JSONDecodeError as erro:
            raise ValueError(f"JSON inválido: {erro}")

    if not isinstance(dados, dict):
        raise ValueError("estrutura do arquivo inesperada")

    # Garante que todas as chaves existam (arquivo antigo ou editado à mão)
    for chave, valor_padrao in estrutura_vazia().items():
        dados.setdefault(chave, valor_padrao)
    return dados


def salvar_dados(dados, caminho=ARQUIVO_JSON):
    """
    Grava o dicionário principal no arquivo JSON.
    Escreve primeiro em um arquivo temporário e depois substitui o original,
    para nunca deixar o dados.json pela metade se algo falhar.
    """
    temporario = caminho + ".tmp"
    with open(temporario, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)
    os.replace(temporario, caminho)


def isolar_arquivo_corrompido(caminho=ARQUIVO_JSON):
    """Renomeia um dados.json inválido para dados.json.bak e devolve o novo nome."""
    copia = caminho + ".bak"
    os.replace(caminho, copia)
    return copia


# ----------------------------------------------------------------------
# CRUD do cardápio (pratos e bebidas)
# ----------------------------------------------------------------------
def criar_item(dados, nome, categoria, preco):
    """CREATE: monta o dicionário do item, atribui um id único e adiciona na lista."""
    item = {
        "id": dados["proximo_id_item"],
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "disponivel": True,
    }
    dados["cardapio"].append(item)
    dados["proximo_id_item"] += 1
    return item


def listar_itens(dados, apenas_disponiveis=False):
    """READ: devolve os itens do cardápio (opcionalmente só os disponíveis hoje)."""
    if apenas_disponiveis:
        return [item for item in dados["cardapio"] if item["disponivel"]]
    return list(dados["cardapio"])


def buscar_item(dados, id_item):
    """READ: devolve o item com o id informado ou None."""
    for item in dados["cardapio"]:
        if item["id"] == id_item:
            return item
    return None


def atualizar_item(dados, id_item, **campos):
    """UPDATE: altera apenas os campos permitidos do item. Devolve o item ou None."""
    item = buscar_item(dados, id_item)
    if item is None:
        return None
    for campo, valor in campos.items():
        if campo in CAMPOS_EDITAVEIS_ITEM:
            item[campo] = valor
    return item


def remover_item(dados, id_item):
    """DELETE: remove o item do cardápio. Devolve True se removeu."""
    item = buscar_item(dados, id_item)
    if item is None:
        return False
    dados["cardapio"].remove(item)
    return True


def item_em_pedido_pendente(dados, id_item):
    """Consulta: o item aparece em algum pedido ainda não finalizado?"""
    for pedido in dados["pedidos"]:
        if pedido["status"] != "finalizado":
            for linha in pedido["itens"]:
                if linha["id_item"] == id_item:
                    return True
    return False


# ----------------------------------------------------------------------
# CRUD dos pedidos por mesa
# ----------------------------------------------------------------------
def criar_pedido(dados, mesa):
    """CREATE: abre um pedido (conta) para a mesa, com status 'aberto' e sem itens."""
    pedido = {
        "id": dados["proximo_id_pedido"],
        "mesa": mesa,
        "status": "aberto",
        "criado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "itens": [],
    }
    dados["pedidos"].append(pedido)
    dados["proximo_id_pedido"] += 1
    return pedido


def listar_pedidos(dados, mesa=None, incluir_finalizados=False, status=None):
    """READ: lista pedidos, ordenados por mesa e id, com filtros opcionais."""
    resultado = []
    for pedido in dados["pedidos"]:
        if mesa is not None and pedido["mesa"] != mesa:
            continue
        if status is not None and pedido["status"] != status:
            continue
        if not incluir_finalizados and pedido["status"] == "finalizado":
            continue
        resultado.append(pedido)
    return sorted(resultado, key=lambda p: (p["mesa"], p["id"]))


def buscar_pedido(dados, id_pedido):
    """READ: devolve o pedido com o id informado ou None."""
    for pedido in dados["pedidos"]:
        if pedido["id"] == id_pedido:
            return pedido
    return None


def buscar_pedido_pendente_da_mesa(dados, mesa):
    """READ: devolve o pedido da mesa que ainda não foi finalizado (conta aberta) ou None."""
    for pedido in dados["pedidos"]:
        if pedido["mesa"] == mesa and pedido["status"] != "finalizado":
            return pedido
    return None


def adicionar_item_ao_pedido(dados, id_pedido, item, quantidade):
    """
    UPDATE: lança um item do cardápio no pedido.
    Guarda uma "foto" do nome e do preço no momento do pedido; se o item já
    estiver no pedido, apenas soma a quantidade.
    """
    pedido = buscar_pedido(dados, id_pedido)
    if pedido is None:
        return None
    for linha in pedido["itens"]:
        if linha["id_item"] == item["id"]:
            linha["quantidade"] += quantidade
            return pedido
    pedido["itens"].append({
        "id_item": item["id"],
        "nome": item["nome"],
        "preco_unitario": item["preco"],
        "quantidade": quantidade,
    })
    return pedido


def remover_item_do_pedido(dados, id_pedido, id_item):
    """DELETE (parcial): remove uma linha de item do pedido. Devolve True se removeu."""
    pedido = buscar_pedido(dados, id_pedido)
    if pedido is None:
        return False
    for linha in pedido["itens"]:
        if linha["id_item"] == id_item:
            pedido["itens"].remove(linha)
            return True
    return False


def atualizar_status_pedido(dados, id_pedido, novo_status):
    """UPDATE: altera o status do pedido. Devolve o pedido ou None."""
    pedido = buscar_pedido(dados, id_pedido)
    if pedido is None:
        return None
    pedido["status"] = novo_status
    return pedido


def remover_pedido(dados, id_pedido):
    """DELETE: remove o pedido inteiro. Devolve True se removeu."""
    pedido = buscar_pedido(dados, id_pedido)
    if pedido is None:
        return False
    dados["pedidos"].remove(pedido)
    return True


def calcular_total(pedido):
    """Soma preço x quantidade de todas as linhas do pedido."""
    total = sum(linha["preco_unitario"] * linha["quantidade"] for linha in pedido["itens"])
    return round(total, 2)
