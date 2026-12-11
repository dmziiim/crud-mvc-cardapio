"""
view.py - Camada de Apresentação (View)

Responsabilidades:
  - Exibir menus, tabelas/listagens e mensagens de feedback (com cores);
  - Coletar o que o usuário digita no terminal.

Regra da avaliação: este arquivo NÃO acessa o dados.json e NÃO contém regras de negócio.
Cores: sucesso = verde, alerta = amarelo, erro = vermelho (função colorir).
"""

import os

# Habilita as sequências ANSI de cor no terminal do Windows (nos demais sistemas não faz nada)
os.system("")

LARGURA = 66

CORES_STATUS = {
    "aberto": "amarelo",
    "em preparo": "ciano",
    "entregue": "magenta",
    "finalizado": "verde",
}


def colorir(texto, cor="branco", fundo=None, estilo=None):
    cores = {
        "preto": 30,
        "vermelho": 31,
        "verde": 32,
        "amarelo": 33,
        "azul": 34,
        "magenta": 35,
        "ciano": 36,
        "branco": 37
    }
    fundos = {
        "preto": 40,
        "vermelho": 41,
        "verde": 42,
        "amarelo": 43,
        "azul": 44,
        "magenta": 45,
        "ciano": 46,
        "branco": 47
    }
    estilos = {
        "normal": 0,
        "negrito": 1,
        "sublinhado": 4
    }
    codigos = []
    if estilo in estilos:
        codigos.append(str(estilos[estilo]))
    if cor in cores:
        codigos.append(str(cores[cor]))
    if fundo in fundos:
        codigos.append(str(fundos[fundo]))
    sequencia = ";".join(codigos)
    return f"\033[{sequencia}m{texto}\033[0m"


# ----------------------------------------------------------------------
# Formatação e mensagens de feedback
# ----------------------------------------------------------------------
def formatar_preco(valor):
    """Ex.: 25.9 -> 'R$ 25,90'."""
    return "R$ " + f"{valor:.2f}".replace(".", ",")


def exibir_titulo(texto):
    print()
    print(colorir("=" * LARGURA, "ciano"))
    print(colorir(texto.center(LARGURA), "ciano", estilo="negrito"))
    print(colorir("=" * LARGURA, "ciano"))


def exibir_sucesso(mensagem):
    print(colorir(f"[OK] {mensagem}", "verde", estilo="negrito"))


def exibir_erro(mensagem):
    print(colorir(f"[ERRO] {mensagem}", "vermelho", estilo="negrito"))


def exibir_alerta(mensagem):
    print(colorir(f"[ATENÇÃO] {mensagem}", "amarelo"))


def linha_em_branco():
    print()


def exibir_info(mensagem):
    print(colorir(mensagem, "ciano"))


def ler_texto(prompt):
    """Única porta de entrada de dados do sistema (input)."""
    return input(colorir(prompt, "branco", estilo="negrito"))


def pausar():
    input(colorir("\nPressione Enter para continuar...", "ciano"))


# ----------------------------------------------------------------------
# Menus
# ----------------------------------------------------------------------
def _exibir_opcoes(opcoes):
    for numero, texto in opcoes:
        print(f" {colorir('[' + numero + ']', 'amarelo', estilo='negrito')} {texto}")
    print()


def exibir_menu_principal():
    exibir_titulo("RESTAURANTE - CARDÁPIO E PEDIDOS DE MESAS")
    _exibir_opcoes([
        ("1", "Gerenciar cardápio (pratos e bebidas)"),
        ("2", "Gerenciar pedidos das mesas"),
        ("0", "Sair"),
    ])


def exibir_menu_cardapio():
    exibir_titulo("MENU DO CARDÁPIO")
    _exibir_opcoes([
        ("1", "Cadastrar item"),
        ("2", "Consultar cardápio"),
        ("3", "Atualizar item (preço, nome, disponibilidade)"),
        ("4", "Excluir item"),
        ("0", "Voltar"),
    ])


def exibir_menu_pedidos():
    exibir_titulo("MENU DE PEDIDOS")
    _exibir_opcoes([
        ("1", "Abrir pedido para uma mesa"),
        ("2", "Consultar pedidos abertos (por mesa)"),
        ("3", "Lançar itens em um pedido"),
        ("4", "Atualizar status do pedido"),
        ("5", "Remover item de um pedido (antes do preparo)"),
        ("6", "Excluir pedido cancelado (antes do preparo)"),
        ("7", "Fechar mesa (finalizar conta)"),
        ("8", "Histórico de todos os pedidos"),
        ("0", "Voltar"),
    ])


def exibir_opcoes_status(opcoes):
    """Mostra as opções de status. 'opcoes' é um dicionário {número: nome}."""
    _exibir_opcoes(list(opcoes.items()))


# ----------------------------------------------------------------------
# Listagens
# ----------------------------------------------------------------------
def exibir_cardapio(itens):
    if not itens:
        exibir_alerta("Nenhum item cadastrado no cardápio.")
        return
    cabecalho = f"{'ID':<4}{'Nome':<32}{'Categoria':<11}{'Preço':>12}  {'Disponível':<10}"
    print(colorir(cabecalho, "branco", fundo="azul", estilo="negrito"))
    for item in itens:
        disponivel = "Sim" if item["disponivel"] else "Não (acabou)"
        cor = "verde" if item["disponivel"] else "vermelho"
        linha = (f"{item['id']:<4}{item['nome']:<32}{item['categoria']:<11}"
                 f"{formatar_preco(item['preco']):>12}  ")
        print(linha + colorir(disponivel, cor))


def exibir_pedidos(pedidos_com_total):
    """Recebe uma lista de tuplas (pedido, total) e mostra cada pedido com seus itens."""
    if not pedidos_com_total:
        exibir_alerta("Nenhum pedido encontrado.")
        return
    for pedido, total in pedidos_com_total:
        status = colorir(f" {pedido['status'].upper()} ",
                         CORES_STATUS.get(pedido["status"], "branco"), estilo="negrito")
        print()
        print(colorir(f"Pedido #{pedido['id']}", "branco", estilo="negrito")
              + f" | Mesa {pedido['mesa']} |{status}| aberto em {pedido['criado_em']}")
        if not pedido["itens"]:
            print(colorir("   (nenhum item lançado)", "amarelo"))
        for linha in pedido["itens"]:
            subtotal = linha["preco_unitario"] * linha["quantidade"]
            print(f"   {linha['quantidade']}x {linha['nome']:<30} "
                  f"{formatar_preco(linha['preco_unitario']):>10} un. = {formatar_preco(subtotal):>10}")
        print(colorir(f"   TOTAL: {formatar_preco(total)}", "verde", estilo="negrito"))
