# Roteiro do vídeo — Opção 5 (Cardápio e Pedidos de Mesas)

Grave a tela com a sua voz, em um único vídeo contínuo (ou editado em sequência). Tempo sugerido: 12 a 18 minutos.
Antes de gravar: apague o `dados.json`, abra o VS Code com a pasta `crud_mvc_funcional/` e um terminal.

---

## PARTE 1 — Desenvolvimento ao vivo de Create, Read e JSON

### 1.1 Apresentação (≈ 1 min)
Fale, olhando para a tela com o README aberto:

> "Olá, meu nome é **[nome completo]**. Escolhi a **situação-problema número 5, Gestão de Cardápio e Pedidos de Mesas**. O usuário é o **atendente do caixa de um restaurante**. O problema é que as comandas de papel se perdem e chegam à cozinha com itens que já acabaram. O sistema resolve isso cadastrando o cardápio do dia e controlando os pedidos por mesa. Para abstrair os requisitos, separei o que o sistema deve fazer (cadastrar, consultar, atualizar e excluir) e as regras que evitam erros: **não abrir pedido para mesa com conta aberta, não aceitar quantidade menor ou igual a zero e não fechar mesa sem itens**."

### 1.2 Codando o Create (≈ 5 min) — escreva e explique nesta ordem

1. **`model.py` — estrutura de dados.**
   Mostre `estrutura_vazia()`:
   - "O programa guarda tudo em **um dicionário principal** com duas **listas**: `cardapio` e `pedidos`, e dois contadores de id."
   - "Cada item é um **dicionário**: id, nome, categoria, preço e disponível."
2. **`model.criar_item`**:
   - "Monta o dicionário, usa `proximo_id_item` como **id único**, faz `append` na lista e incrementa o contador. Repare: **não há `input` nem `print`** aqui."
3. **`view.py`**: escreva `colorir` (pode colar a função fornecida), `ler_texto`, `exibir_sucesso` e `exibir_erro`.
   - "A view só mostra e lê. Não acessa o JSON e não decide regra."
4. **`controller.py` — `cadastrar_item`** e os validadores `validar_nome`, `validar_categoria`, `validar_preco`.
   - Explique o **laço `while True`** de `_ler_campo`: "enquanto o dado for inválido, mostra o erro em vermelho e pergunta de novo, **sem perder o que já foi digitado**."
   - Cite: **condicionais** (`if`), **tratamento de erro** (`try/except ValueError` na conversão do preço), **funções** e **módulos** (`import model, view`).

### 1.3 Codando o Read (≈ 3 min)

1. `model.listar_itens` e `model.buscar_item`: "percorrem a lista com `for` e devolvem registros".
2. `view.exibir_cardapio`: "formata a tabela alinhada e pinta disponível de verde e 'acabou' de vermelho."
3. `controller.consultar_cardapio`: "pede ao model e entrega à view".

### 1.4 Persistência em JSON (≈ 3 min)

1. `model.salvar_dados`: "`json.dump` com `indent=4` e `ensure_ascii=False` para manter os acentos. Escreve em arquivo temporário e troca com `os.replace`, para nunca corromper o arquivo."
2. `model.carregar_dados`: "se o arquivo não existe, começa vazio; se o JSON está inválido, levanta `ValueError` e o controller avisa sem travar."
3. `controller._persistir`: "depois de cada modificação o controller chama `salvar_dados` dentro de um `try/except OSError`."
4. **Teste ao vivo:** `python main.py` → `1` → `1` → cadastre *Feijoada / prato / 32,00*. Abra o `dados.json` e mostre o registro. Rode de novo e use `2` para mostrar que o dado foi **lido do arquivo**.

---

## PARTE 2 — Demonstração completa, erros e cores

### 2.1 Diagrama de atividades e validação de erros (≈ 4 min)

1. Mostre `docs/diagrama_atividades.png`. Percorra com o mouse:
   - Nó inicial → atendente informa a mesa → decisão **"Mesa é inteiro > 0 e sem conta aberta pendente?"**.
   - Caminho **[Não]**: erro em vermelho, dados preservados, volta para corrigir.
   - Caminho **[Sim]**: cria pedido → informa item e quantidade → decisão **"Item disponível e quantidade > 0?"** → **[Sim]** grava no `dados.json`, mensagem verde, nó final.
2. Execute `python main.py` e demonstre (sempre mostrando as cores):

| Passo | Digite | Resultado esperado |
|-------|--------|--------------------|
| Cadastre dois itens | `Suco de laranja / bebida / 8,50` e `Pudim / prato / 9` | verde |
| Erro de **tipo** | Preço: `abc` | vermelho: "Preço inválido..." |
| Erro de **regra** | Preço: `-5` | vermelho: "deve ser maior que zero" |
| Abrir pedido | Mesa `3`, item `1`, quantidade `0` | vermelho (RN02), pede de novo |
| Corrigir | quantidade `2` | verde |
| **RN01** | Abrir outro pedido na mesa `3` | vermelho: "já possui a conta aberta...", depois digite mesa `4` |
| **RN03** | Mesa `4` sem itens → opção `7` (Fechar mesa) | vermelho: "nenhum item foi lançado", digite `cancelar` |

### 2.2 Ciclo CRUD completo e persistência (≈ 3 min)

Acompanhe **o mesmo registro** (use o item "Pudim" ou o pedido da mesa 3):

1. **Cadastrar** um novo item (ex.: *Pizza / prato / 40*).
2. **Consultar** na listagem.
3. **Atualizar** o preço para `45` (opção 3 do cardápio).
4. **Sair** com `0` e `0`. Feche o terminal.
5. Rode `python main.py` de novo, consulte o cardápio e mostre que o **preço 45 persistiu**.
6. **Excluir** o item (opção 4) e consulte para mostrar que sumiu.

Se quiser reforçar com pedidos: atualize o status do pedido da mesa 3 (`4` → `1` em preparo), tente excluir (erro RN06 em vermelho) e feche a mesa (`7`) mostrando o total.

### 2.3 Inspeção do JSON e revisão da arquitetura (≈ 2 min)

1. Abra o `dados.json` e explique `proximo_id_item`, `cardapio`, `pedidos` e as `itens` dentro do pedido.
2. Percorra os quatro arquivos apontando:
   - `model.py`: `atualizar_item`, `remover_item`, `atualizar_status_pedido`, `remover_pedido` (Update e Delete).
   - `controller.py`: `validar_mesa_livre` (RN01), `_ler_campo` (nova tentativa), `validar_mesa_para_fechar` (RN03), `atualizar_item`, `excluir_item`, `excluir_pedido`.
   - `view.py`: `colorir`, `exibir_erro` (vermelho), `exibir_sucesso` (verde), `exibir_alerta` (amarelo).
   - `main.py`: apenas `carregar_estado` e `loop_principal`.
3. Encerramento: "Esse foi o meu sistema CRUD MVC. Obrigado!"

---

## Checklist rápido antes de enviar
- [ ] Vídeo com **as duas partes** e áudio da sua voz.
- [ ] Link do vídeo e do repositório abertos em **aba anônima**.
- [ ] Repositório com `crud_mvc_funcional/`, `docs/`, `README.md` e vários commits.
