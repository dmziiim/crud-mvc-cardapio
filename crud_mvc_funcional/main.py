"""
main.py - Ponto de entrada da aplicação

Apenas inicializa o sistema e inicia o laço principal do menu.
Execução:  python main.py   (dentro da pasta crud_mvc_funcional)
"""

import controller


def main():
    dados = controller.carregar_estado()   # carrega o dados.json (ou começa vazio)
    controller.loop_principal(dados)       # menu principal até o usuário escolher "Sair"


if __name__ == "__main__":
    main()
