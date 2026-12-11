# Gestão de Cardápio e Pedidos de Mesas — CRUD MVC em Python

**Instituto Federal Baiano — Campus Senhor do Bonfim**
Curso Técnico em Informática | Disciplina: Programação I | Avaliação Paralela

- **Aluno(a):** David Marralley Souza Santos
- **Situação-problema escolhida:** **Opção 5 — Gestão de Cardápio e Pedidos de Mesas**
- **Vídeo explicativo:** _[link do vídeo]_

---

## 1. Situação-problema escolhida

Em horários de pico, os garçons de um restaurante anotam os pedidos em comandas de papel, que se perdem ou chegam à cozinha com itens que já acabaram no dia, causando atrasos e reclamações.

**Quem usa o sistema:** o **atendente do caixa**, que precisa:

- cadastrar os pratos e bebidas disponíveis no dia;
- consultar os pedidos abertos por mesa;
- atualizar o status do pedido (*em preparo*, *entregue* ou *finalizado*);
- excluir itens/pedidos cancelados antes do preparo.

**Dados armazenados:** itens do cardápio (nome, categoria, preço, disponibilidade) e pedidos (mesa, status, data/hora e itens com quantidade).

### Regras de negócio (o que impede erros operacionais)

| Código | Regra |
|--------|-------|
| **RN01** | Não é permitido abrir pedido para uma mesa que já possui conta aberta pendente de fechamento. |
| **RN02** | A quantidade de itens lançados deve ser maior que zero. |
| **RN03** | Não é permitido fechar (finalizar) uma mesa sem nenhum item lançado. |
| RN04 | O preço de um item deve ser maior que zero. |
| RN05 | Item marcado como indisponível (acabou no dia) não pode ser lançado em pedidos. |
| RN06 | Itens e pedidos só podem ser removidos **antes do preparo** (status `aberto`). |
| RN07 | O status só avança (`aberto → em preparo → entregue → finalizado`) e um pedido sem itens não segue para o preparo. |
| RN08 | Um item do cardápio que está em pedido ainda não finalizado não pode ser excluído. |

---

## 2. Levantamento de Requisitos

### Requisitos Funcionais (RF)

| Código | Descrição |
|--------|-----------|
| RF01 | Cadastrar item do cardápio (prato ou bebida) com nome, categoria e preço. |
| RF02 | Consultar o cardápio completo, com a disponibilidade de cada item. |
| RF03 | Atualizar item do cardápio (nome, categoria, preço, disponível/acabou). |
| RF04 | Excluir item do cardápio (com confirmação). |
| RF05 | Abrir pedido para uma mesa. |
| RF06 | Lançar itens (com quantidade) em um pedido aberto. |
| RF07 | Consultar os pedidos abertos, com filtro opcional por mesa, mostrando itens e total. |
| RF08 | Atualizar o status do pedido (em preparo, entregue, finalizado). |
| RF09 | Remover um item de um pedido antes do preparo. |
| RF10 | Excluir um pedido cancelado antes do preparo (com confirmação). |
| RF11 | Fechar mesa (finalizar a conta) exibindo o total a pagar. |
| RF12 | Consultar o histórico de todos os pedidos, inclusive finalizados. |
| RF13 | Validar RN01: bloquear pedido para mesa com conta aberta pendente. |
| RF14 | Validar RN02: bloquear quantidade menor ou igual a zero (e não numérica). |
| RF15 | Validar RN03: bloquear o fechamento de mesa sem itens lançados. |
| RF16 | Validar campos vazios, tipos numéricos incorretos, preço ≤ 0 e ID inexistente (RN04 a RN08). |

### Requisitos Não Funcionais (RNF)

| Código | Descrição |
|--------|-----------|
| RNF01 | Modularização em arquitetura MVC funcional (`model.py`, `view.py`, `controller.py`, `main.py`), sem classes. |
| RNF02 | Persistência automática em arquivo `dados.json` após cada modificação (escrita segura via arquivo temporário). |
| RNF03 | Interface em terminal com saída colorida usando `colorir()`: sucesso em verde, alerta em amarelo e erro em vermelho. |
| RNF04 | Tratamento de exceções e de entradas inválidas sem encerrar o programa (nova tentativa com os dados preservados). |
| RNF05 | Cada item e cada pedido recebe um `id` único e sequencial, que nunca é reaproveitado. |
| RNF06 | Usar apenas a biblioteca padrão do Python 3 (`json`, `os`, `math`, `datetime`), sem instalar nada. |
| RNF07 | Arquivos gravados em UTF-8, com acentuação preservada no JSON. |

---

## 3. Artefatos visuais

| Artefato | Imagem | Arquivo editável |
|----------|--------|------------------|
| Wireframe da interface (Miro) | [`docs/wireframe.png`](docs/wireframe.png) | [Board no Miro](https://miro.com/app/board/uXjVEEeB13c=/) |
| Diagrama de Casos de Uso (draw.io) | [`docs/caso_de_uso.png`](docs/caso_de_uso.png) | [`docs/caso_de_uso.drawio`](docs/caso_de_uso.drawio) |
| Diagrama de Atividades (draw.io) | [`docs/diagrama_atividades.png`](docs/diagrama_atividades.png) | [`docs/diagrama_atividades.drawio`](docs/diagrama_atividades.drawio) |

### Wireframe (feito no Miro)
Board: https://miro.com/app/board/uXjVEEeB13c=/

![Wireframe](docs/wireframe.png)

### Diagrama de Casos de Uso
Ator: **Atendente do Caixa**. Os casos de uso UC01 a UC12 correspondem aos requisitos RF01 a RF12; os casos de validação V1 a V6 (`«include»`) representam RF13 a RF16 (regras RN01 a RN08).

![Casos de uso](docs/caso_de_uso.png)

### Diagrama de Atividades — operação crítica: *Abrir pedido para uma mesa*
Mostra o fluxo válido (grava no `dados.json`) e o fluxo alternativo (erro em vermelho e retorno para correção), com as decisões rotuladas `[Sim]` e `[Não]`.

![Diagrama de atividades](docs/diagrama_atividades.png)

---

## 4. Arquitetura MVC funcional

```
crud_mvc_funcional/
├── model.py        # dados + persistência (Model)
├── view.py         # telas, cores e entrada de dados (View)
├── controller.py   # validações e regras de negócio (Controller)
└── main.py         # ponto de entrada
```

| Arquivo | Responsabilidade | O que **não** pode ter |
|---------|------------------|------------------------|
| `model.py` | `carregar_dados`, `salvar_dados` e funções CRUD sobre listas e dicionários (`criar_item`, `listar_itens`, `atualizar_item`, `remover_item`, `criar_pedido`, `listar_pedidos`, `atualizar_status_pedido`, `remover_pedido`...). Atribui `id` único. | `input()` e `print()` |
| `view.py` | `colorir`, menus, tabelas, mensagens (`exibir_sucesso`, `exibir_erro`, `exibir_alerta`) e leitura de dados (`ler_texto`). | Acesso ao JSON e regras de negócio |
| `controller.py` | Liga view e model: valida entradas, aplica RN01 a RN08, pede nova tentativa em caso de erro e chama o model para executar o CRUD e salvar. | — |
| `main.py` | Carrega o estado inicial e inicia o laço principal do menu. | Lógica do sistema |

**Fluxo de uma operação (ex.: abrir pedido):** `main` → `controller.abrir_pedido` → `view.ler_texto` (mesa) → validador `validar_mesa_livre` (RN01) → `model.criar_pedido` → `model.salvar_dados` → `view.exibir_sucesso`.

### Estrutura do `dados.json`

```json
{
    "proximo_id_item": 3,
    "proximo_id_pedido": 2,
    "cardapio": [
        {"id": 1, "nome": "Feijoada", "categoria": "prato", "preco": 32.0, "disponivel": true}
    ],
    "pedidos": [
        {
            "id": 1, "mesa": 3, "status": "aberto", "criado_em": "10/12/2026 19:40",
            "itens": [
                {"id_item": 1, "nome": "Feijoada", "preco_unitario": 32.0, "quantidade": 2}
            ]
        }
    ]
}
```

O arquivo é criado automaticamente na primeira gravação, dentro da pasta `crud_mvc_funcional/`.

---

## 5. Como executar

Requisito: **Python 3.8 ou superior** (nenhuma biblioteca externa).

```bash
git clone https://github.com/dmziiim/crud-mvc-cardapio.git
cd crud-mvc-cardapio/crud_mvc_funcional
python main.py        # no Linux/macOS pode ser: python3 main.py
```

Passo a passo de uso:

1. No **menu principal**, escolha `1` (cardápio) e cadastre alguns pratos e bebidas.
2. Volte e escolha `2` (pedidos) → `1` para abrir o pedido de uma mesa e lançar os itens.
3. Use `2` para consultar, `4` para avançar o status e `7` para fechar a mesa.
4. Em qualquer pergunta, digite `cancelar` para abortar a operação. Opção `0` volta/sai.

> Dica: se as cores não aparecerem no terminal do Windows, use o Windows Terminal ou o terminal do VS Code.

---

## 6. Vídeo explicativo

Link: _[colar aqui o link do vídeo]_ — Parte 1 (desenvolvimento ao vivo de Create/Read/JSON) e Parte 2 (demonstração completa, erros e cores).

## 7. Histórico de commits

O desenvolvimento foi registrado em commits por etapa (estrutura, requisitos, wireframe, UML, `model`, `view`, `controller`, `main` e documentação). Veja a aba *Commits* do repositório.
