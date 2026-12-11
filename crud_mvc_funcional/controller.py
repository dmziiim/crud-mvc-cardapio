"""
controller.py - Camada de Controle e Regras de Negócio (Controller)

Responsabilidades:
  - Fazer a ponte entre a view (entrada/saída) e o model (dados);
  - Validar entradas (vazio, tipo, ID inexistente) e aplicar as regras de negócio;
  - Em caso de erro: mostrar a mensagem em vermelho, preservar o que já foi
    digitado e permitir nova tentativa, sem encerrar o programa;
  - Com dados válidos: chamar o model e gravar no dados.json.

Regras de negócio do cenário (Opção 5):
  RN01 - Não abrir pedido para mesa que já tem conta aberta pendente de fechamento.
  RN02 - Quantidade de itens deve ser maior que zero.
  RN03 - Não fechar uma mesa sem nenhum item lançado.
  Complementares: preço > 0, item indisponível não pode ser pedido, só é possível
  excluir/cancelar antes do preparo e o status só avança.
"""

import math

import model
import view

MAX_NOME = 30
PALAVRA_CANCELAR = "cancelar"
OPCOES_STATUS = {"1": "em preparo", "2": "entregue", "3": "finalizado"}


# ======================================================================
# Validadores: recebem o texto digitado e devolvem (mensagem_de_erro, valor)
# Se mensagem_de_erro for None, o valor é válido.
# ======================================================================
def validar_nome(texto):
    if not texto:
        return "O nome não pode ficar vazio.", None
    if len(texto) > MAX_NOME:
        return f"O nome deve ter no máximo {MAX_NOME} caracteres.", None
    return None, texto


def validar_categoria(texto):
    categoria = texto.lower()
    if categoria not in model.CATEGORIAS_VALIDAS:
        return "Categoria inválida. Digite 'prato' ou 'bebida'.", None
    return None, categoria


def validar_preco(texto):
    if not texto:
        return "O preço não pode ficar vazio.", None
    try:
        preco = float(texto.replace(",", "."))
    except ValueError:
        return "Preço inválido: digite apenas números (ex.: 25,90).", None
    if not math.isfinite(preco):
        return "Preço inválido: digite apenas números (ex.: 25,90).", None
    if preco <= 0:
        return "O preço deve ser maior que zero.", None
    return None, round(preco, 2)


def validar_sim_nao(texto):
    resposta = texto.lower()
    if resposta in ("s", "sim"):
        return None, True
    if resposta in ("n", "nao", "não"):
        return None, False
    return "Responda com 's' (sim) ou 'n' (não).", None


def validar_inteiro_positivo(campo):
    """Devolve um validador para campos inteiros > 0 (mesa, quantidade, ID)."""
    def _validar(texto):
        if not texto:
            return f"O campo {campo} não pode ficar vazio.", None
        try:
            numero = int(texto)
        except ValueError:
            return f"O campo {campo} deve ser um número inteiro (ex.: 3).", None
        if numero <= 0:
            return f"O campo {campo} deve ser maior que zero.", None
        return None, numero
    return _validar


def validar_id(dados, buscar, rotulo):
    """Valida um ID numérico e devolve o REGISTRO correspondente (erro se não existir)."""
    def _validar(texto):
        erro, numero = validar_inteiro_positivo("ID")(texto)
        if erro:
            return erro, None
        registro = buscar(dados, numero)
        if registro is None:
            return f"{rotulo} com ID {numero} não existe.", None
        return None, registro
    return _validar


def validar_item_sem_pedido_pendente(dados):
    base = validar_id(dados, model.buscar_item, "Item")

    def _validar(texto):
        erro, item = base(texto)
        if erro:
            return erro, None
        if model.item_em_pedido_pendente(dados, item["id"]):
            return (f"O item '{item['nome']}' está em um pedido ainda não finalizado "
                    "e não pode ser excluído."), None
        return None, item
    return _validar


def validar_item_disponivel(dados):
    base = validar_id(dados, model.buscar_item, "Item")

    def _validar(texto):
        erro, item = base(texto)
        if erro:
            return erro, None
        if not item["disponivel"]:
            return f"O item '{item['nome']}' acabou hoje e não pode ser pedido.", None
        return None, item
    return _validar


def validar_pedido_ativo(dados):
    base = validar_id(dados, model.buscar_pedido, "Pedido")

    def _validar(texto):
        erro, pedido = base(texto)
        if erro:
            return erro, None
        if pedido["status"] == "finalizado":
            return f"O pedido #{pedido['id']} já foi finalizado e não pode ser alterado.", None
        return None, pedido
    return _validar


def validar_pedido_antes_do_preparo(dados):
    """RN: só é possível cancelar item/pedido enquanto o status for 'aberto'."""
    base = validar_id(dados, model.buscar_pedido, "Pedido")

    def _validar(texto):
        erro, pedido = base(texto)
        if erro:
            return erro, None
        if pedido["status"] != "aberto":
            return (f"O pedido #{pedido['id']} está '{pedido['status']}': só é possível "
                    "cancelar antes do preparo."), None
        return None, pedido
    return _validar


def validar_mesa_livre(dados):
    """RN01: a mesa não pode ter conta aberta pendente de fechamento."""
    def _validar(texto):
        erro, mesa = validar_inteiro_positivo("mesa")(texto)
        if erro:
            return erro, None
        pendente = model.buscar_pedido_pendente_da_mesa(dados, mesa)
        if pendente is not None:
            return (f"A mesa {mesa} já possui a conta aberta (pedido #{pendente['id']}) "
                    "pendente de fechamento."), None
        return None, mesa
    return _validar


def validar_mesa_para_fechar(dados):
    """RN03: a mesa precisa ter conta aberta e pelo menos um item lançado."""
    def _validar(texto):
        erro, mesa = validar_inteiro_positivo("mesa")(texto)
        if erro:
            return erro, None
        pedido = model.buscar_pedido_pendente_da_mesa(dados, mesa)
        if pedido is None:
            return f"A mesa {mesa} não possui conta aberta.", None
        if not pedido["itens"]:
            return (f"Não é possível fechar a mesa {mesa}: nenhum item foi lançado "
                    f"no pedido #{pedido['id']}."), None
        return None, pedido
    return _validar


def validar_novo_status(pedido):
    """Status só avança (aberto > em preparo > entregue > finalizado) e exige itens lançados."""
    def _validar(texto):
        escolha = texto.lower()
        novo = OPCOES_STATUS.get(escolha, escolha)
        if novo not in OPCOES_STATUS.values():
            return "Status inválido. Digite 1, 2 ou 3.", None
        indice_atual = model.ORDEM_STATUS.index(pedido["status"])
        if model.ORDEM_STATUS.index(novo) <= indice_atual:
            return f"O pedido já está '{pedido['status']}'. O status só pode avançar.", None
        if not pedido["itens"]:
            if novo == "finalizado":
                return (f"Não é possível fechar a mesa {pedido['mesa']}: nenhum item "
                        "foi lançado no pedido."), None
            return "Não é possível enviar ao preparo um pedido sem itens lançados.", None
        return None, novo
    return _validar


def validar_item_do_pedido(pedido):
    def _validar(texto):
        erro, id_item = validar_inteiro_positivo("ID do item")(texto)
        if erro:
            return erro, None
        for linha in pedido["itens"]:
            if linha["id_item"] == id_item:
                return None, linha
        return f"O item {id_item} não está no pedido #{pedido['id']}.", None
    return _validar


# ======================================================================
# Utilitários do controller
# ======================================================================
def _ler_campo(prompt, validar, opcional=False):
    """
    Pede um dado ao usuário e repete até ser válido (sem perder o que já foi digitado).
    Retorna (ok, valor):
      ok=False                -> o usuário digitou 'cancelar'
      ok=True e valor=None    -> campo opcional deixado em branco
    """
    while True:
        texto = view.ler_texto(prompt).strip()
        if texto.lower() == PALAVRA_CANCELAR:
            view.exibir_alerta("Operação cancelada.")
            return False, None
        if texto == "" and opcional:
            return True, None
        erro, valor = validar(texto)
        if erro:
            view.exibir_erro(erro)
            continue
        return True, valor


def _persistir(dados):
    """Grava no dados.json. Em caso de falha, avisa sem encerrar o programa."""
    try:
        model.salvar_dados(dados)
        return True
    except OSError as erro:
        view.exibir_erro(f"Não foi possível gravar o arquivo dados.json: {erro}")
        return False


def _com_totais(pedidos):
    return [(pedido, model.calcular_total(pedido)) for pedido in pedidos]


def _dica_cancelar():
    view.exibir_info("(digite 'cancelar' a qualquer momento para abortar a operação)")


# ======================================================================
# Operações do cardápio
# ======================================================================
def cadastrar_item(dados):
    view.exibir_titulo("CADASTRAR ITEM DO CARDÁPIO")
    _dica_cancelar()
    ok, nome = _ler_campo("Nome do item: ", validar_nome)
    if not ok:
        return
    ok, categoria = _ler_campo("Categoria (prato/bebida): ", validar_categoria)
    if not ok:
        return
    ok, preco = _ler_campo("Preço (R$): ", validar_preco)
    if not ok:
        return
    item = model.criar_item(dados, nome, categoria, preco)
    if _persistir(dados):
        view.exibir_sucesso(f"Item #{item['id']} - {item['nome']} cadastrado com sucesso!")


def consultar_cardapio(dados):
    view.exibir_titulo("CARDÁPIO DO DIA")
    view.exibir_cardapio(model.listar_itens(dados))


def atualizar_item(dados):
    view.exibir_titulo("ATUALIZAR ITEM DO CARDÁPIO")
    itens = model.listar_itens(dados)
    if not itens:
        view.exibir_alerta("Nenhum item cadastrado para atualizar.")
        return
    view.exibir_cardapio(itens)
    _dica_cancelar()
    ok, item = _ler_campo("ID do item a atualizar: ", validar_id(dados, model.buscar_item, "Item"))
    if not ok:
        return
    view.exibir_info("Pressione Enter para manter o valor atual.")
    ok, nome = _ler_campo(f"Nome [{item['nome']}]: ", validar_nome, opcional=True)
    if not ok:
        return
    ok, categoria = _ler_campo(f"Categoria [{item['categoria']}]: ", validar_categoria, opcional=True)
    if not ok:
        return
    ok, preco = _ler_campo(f"Preço [{view.formatar_preco(item['preco'])}]: ", validar_preco, opcional=True)
    if not ok:
        return
    atual = "s" if item["disponivel"] else "n"
    ok, disponivel = _ler_campo(f"Disponível hoje? (s/n) [{atual}]: ", validar_sim_nao, opcional=True)
    if not ok:
        return

    campos = {}
    for chave, valor in (("nome", nome), ("categoria", categoria),
                         ("preco", preco), ("disponivel", disponivel)):
        if valor is not None:
            campos[chave] = valor
    if not campos:
        view.exibir_alerta("Nenhuma alteração informada.")
        return
    model.atualizar_item(dados, item["id"], **campos)
    if _persistir(dados):
        view.exibir_sucesso(f"Item #{item['id']} atualizado com sucesso!")


def excluir_item(dados):
    view.exibir_titulo("EXCLUIR ITEM DO CARDÁPIO")
    itens = model.listar_itens(dados)
    if not itens:
        view.exibir_alerta("Nenhum item cadastrado para excluir.")
        return
    view.exibir_cardapio(itens)
    _dica_cancelar()
    ok, item = _ler_campo("ID do item a excluir: ", validar_item_sem_pedido_pendente(dados))
    if not ok:
        return
    ok, confirmou = _ler_campo(f"Confirma excluir '{item['nome']}'? (s/n): ", validar_sim_nao)
    if not ok:
        return
    if not confirmou:
        view.exibir_alerta("Exclusão cancelada.")
        return
    model.remover_item(dados, item["id"])
    if _persistir(dados):
        view.exibir_sucesso(f"Item '{item['nome']}' excluído do cardápio.")


# ======================================================================
# Operações dos pedidos
# ======================================================================
def _lancar_itens(dados, pedido):
    """Laço de lançamento de itens em um pedido (RN02: quantidade > 0)."""
    disponiveis = model.listar_itens(dados, apenas_disponiveis=True)
    if not disponiveis:
        view.exibir_alerta("Não há itens disponíveis no cardápio. Cadastre itens antes de lançar.")
        return
    view.exibir_info("Itens disponíveis hoje:")
    view.exibir_cardapio(disponiveis)
    while True:
        ok, item = _ler_campo("ID do item (Enter para concluir): ",
                              validar_item_disponivel(dados), opcional=True)
        if not ok or item is None:
            break
        ok, quantidade = _ler_campo(f"Quantidade de '{item['nome']}': ",
                                    validar_inteiro_positivo("quantidade"))
        if not ok:
            continue
        model.adicionar_item_ao_pedido(dados, pedido["id"], item, quantidade)
        if _persistir(dados):
            view.exibir_sucesso(f"{quantidade}x {item['nome']} lançado(s) no pedido #{pedido['id']}.")
    if not pedido["itens"]:
        view.exibir_alerta(f"O pedido #{pedido['id']} está sem itens. Lance itens antes de "
                           "enviá-lo ao preparo ou fechar a mesa.")


def abrir_pedido(dados):
    view.exibir_titulo("ABRIR PEDIDO PARA UMA MESA")
    _dica_cancelar()
    ok, mesa = _ler_campo("Número da mesa: ", validar_mesa_livre(dados))
    if not ok:
        return
    pedido = model.criar_pedido(dados, mesa)
    if not _persistir(dados):
        return
    view.exibir_sucesso(f"Pedido #{pedido['id']} aberto para a mesa {mesa}.")
    _lancar_itens(dados, pedido)


def consultar_pedidos_abertos(dados):
    view.exibir_titulo("PEDIDOS ABERTOS POR MESA")
    ok, mesa = _ler_campo("Filtrar pela mesa (Enter para ver todas): ",
                          validar_inteiro_positivo("mesa"), opcional=True)
    if not ok:
        return
    pedidos = model.listar_pedidos(dados, mesa=mesa)
    view.exibir_pedidos(_com_totais(pedidos))


def historico_pedidos(dados):
    view.exibir_titulo("HISTÓRICO DE PEDIDOS (INCLUI FINALIZADOS)")
    pedidos = model.listar_pedidos(dados, incluir_finalizados=True)
    view.exibir_pedidos(_com_totais(pedidos))


def lancar_itens_em_pedido(dados):
    view.exibir_titulo("LANÇAR ITENS EM UM PEDIDO")
    abertos = model.listar_pedidos(dados)
    if not abertos:
        view.exibir_alerta("Não há pedidos abertos. Abra um pedido primeiro.")
        return
    view.exibir_pedidos(_com_totais(abertos))
    _dica_cancelar()
    ok, pedido = _ler_campo("\nID do pedido: ", validar_pedido_ativo(dados))
    if not ok:
        return
    _lancar_itens(dados, pedido)


def atualizar_status_pedido(dados):
    view.exibir_titulo("ATUALIZAR STATUS DO PEDIDO")
    abertos = model.listar_pedidos(dados)
    if not abertos:
        view.exibir_alerta("Não há pedidos abertos para atualizar.")
        return
    view.exibir_pedidos(_com_totais(abertos))
    _dica_cancelar()
    ok, pedido = _ler_campo("\nID do pedido: ", validar_pedido_ativo(dados))
    if not ok:
        return
    view.exibir_info(f"Status atual: {pedido['status']}. Escolha o novo status:")
    view.exibir_opcoes_status(OPCOES_STATUS)
    ok, novo_status = _ler_campo("Novo status: ", validar_novo_status(pedido))
    if not ok:
        return
    model.atualizar_status_pedido(dados, pedido["id"], novo_status)
    if _persistir(dados):
        view.exibir_sucesso(f"Pedido #{pedido['id']} agora está '{novo_status}'.")


def remover_item_de_pedido(dados):
    view.exibir_titulo("REMOVER ITEM DE UM PEDIDO")
    candidatos = model.listar_pedidos(dados, status="aberto")
    if not candidatos:
        view.exibir_alerta("Não há pedidos 'abertos' (antes do preparo) para alterar.")
        return
    view.exibir_pedidos(_com_totais(candidatos))
    _dica_cancelar()
    ok, pedido = _ler_campo("\nID do pedido: ", validar_pedido_antes_do_preparo(dados))
    if not ok:
        return
    if not pedido["itens"]:
        view.exibir_alerta(f"O pedido #{pedido['id']} não tem itens para remover.")
        return
    ok, linha = _ler_campo("ID do item a remover do pedido: ", validar_item_do_pedido(pedido))
    if not ok:
        return
    model.remover_item_do_pedido(dados, pedido["id"], linha["id_item"])
    if _persistir(dados):
        view.exibir_sucesso(f"'{linha['nome']}' removido do pedido #{pedido['id']}.")


def excluir_pedido(dados):
    view.exibir_titulo("EXCLUIR PEDIDO CANCELADO")
    candidatos = model.listar_pedidos(dados, status="aberto")
    if not candidatos:
        view.exibir_alerta("Não há pedidos 'abertos' (antes do preparo) para excluir.")
        return
    view.exibir_pedidos(_com_totais(candidatos))
    _dica_cancelar()
    ok, pedido = _ler_campo("\nID do pedido a excluir: ", validar_pedido_antes_do_preparo(dados))
    if not ok:
        return
    ok, confirmou = _ler_campo(f"Confirma excluir o pedido #{pedido['id']} da mesa {pedido['mesa']}? (s/n): ",
                               validar_sim_nao)
    if not ok:
        return
    if not confirmou:
        view.exibir_alerta("Exclusão cancelada.")
        return
    model.remover_pedido(dados, pedido["id"])
    if _persistir(dados):
        view.exibir_sucesso(f"Pedido #{pedido['id']} excluído.")


def fechar_mesa(dados):
    view.exibir_titulo("FECHAR MESA (FINALIZAR CONTA)")
    _dica_cancelar()
    ok, pedido = _ler_campo("Número da mesa: ", validar_mesa_para_fechar(dados))
    if not ok:
        return
    view.exibir_pedidos(_com_totais([pedido]))
    ok, confirmou = _ler_campo(f"\nConfirma o fechamento da mesa {pedido['mesa']}? (s/n): ", validar_sim_nao)
    if not ok:
        return
    if not confirmou:
        view.exibir_alerta("Fechamento cancelado.")
        return
    model.atualizar_status_pedido(dados, pedido["id"], "finalizado")
    if _persistir(dados):
        total = view.formatar_preco(model.calcular_total(pedido))
        view.exibir_sucesso(f"Mesa {pedido['mesa']} fechada. Total a pagar: {total}.")


# ======================================================================
# Menus e laço principal
# ======================================================================
def _executar(acao, dados):
    """Executa uma operação; qualquer erro inesperado é mostrado sem derrubar o programa."""
    try:
        acao(dados)
    except EOFError:
        raise
    except Exception as erro:  # rede de segurança (RNF04)
        view.exibir_erro(f"Ocorreu um erro inesperado: {erro}. O sistema continua em execução.")


def _menu(dados, exibir_menu, acoes, pausar_apos_acao=True):
    """Repete o menu até o usuário escolher '0'."""
    while True:
        exibir_menu()
        opcao = view.ler_texto("Escolha uma opção: ").strip()
        if opcao == "0":
            return
        acao = acoes.get(opcao)
        if acao is None:
            view.exibir_erro("Opção inválida. Escolha uma das opções do menu.")
            continue
        _executar(acao, dados)
        if pausar_apos_acao:
            view.pausar()


def menu_cardapio(dados):
    _menu(dados, view.exibir_menu_cardapio, {
        "1": cadastrar_item,
        "2": consultar_cardapio,
        "3": atualizar_item,
        "4": excluir_item,
    })


def menu_pedidos(dados):
    _menu(dados, view.exibir_menu_pedidos, {
        "1": abrir_pedido,
        "2": consultar_pedidos_abertos,
        "3": lancar_itens_em_pedido,
        "4": atualizar_status_pedido,
        "5": remover_item_de_pedido,
        "6": excluir_pedido,
        "7": fechar_mesa,
        "8": historico_pedidos,
    })


def carregar_estado():
    """Carrega o dados.json ao iniciar. Se estiver ausente ou inválido, o sistema continua."""
    try:
        return model.carregar_dados()
    except ValueError as erro:
        copia = model.isolar_arquivo_corrompido()
        view.exibir_alerta(f"O arquivo de dados estava inválido ({erro}). "
                           f"Uma cópia foi guardada em '{copia}' e o sistema iniciou vazio.")
    except OSError as erro:
        view.exibir_erro(f"Não foi possível ler o arquivo de dados: {erro}. O sistema iniciará vazio.")
    return model.estrutura_vazia()


def loop_principal(dados):
    try:
        _menu(dados, view.exibir_menu_principal,
              {"1": menu_cardapio, "2": menu_pedidos}, pausar_apos_acao=False)
        view.exibir_sucesso("Sistema encerrado. Todos os dados já estão salvos em dados.json. Até logo!")
    except (KeyboardInterrupt, EOFError):
        view.linha_em_branco()
        view.exibir_alerta("Execução interrompida. Os dados já gravados foram mantidos em dados.json.")
