# Simulador de Máquina de Turing

Trabalho 02 de Teoria da Computação (UFPI, Prof. Carlos André Batista de Carvalho).
Simulador de Máquina de Turing Determinística que lê a definição formal da máquina de um
arquivo JSON, processa uma lista de cadeias e exibe passo a passo as Configurações
Instantâneas (CIs) até a aceitação ou rejeição.

**Equipe:**

| Integrante | Responsabilidade | Arquivos |
|---|---|---|
| Luidge de Sousa Carvalho | Leitura e validação do arquivo da MT, exemplos | `leitor.py`, `exemplos/`, `testes/teste_leitor.py` |
| Monnik Luianne Oliveira Nascimento Veloso Barbosa | Fita dinâmica e motor de execução | `fita.py`, `maquina.py`, `testes/teste_fita.py`, `testes/teste_maquina.py` |
| Samuel Lucas Alves Matos | Exibição das CIs, Modo de Rastreio, CLI e README | `exibicao.py`, `main.py`, `README.md` |

---

## 1. Tecnologias e Dependências

- **Linguagem:** Python 3 (Python 3.8 ou superior recomendado).
- **Bibliotecas:** apenas a biblioteca padrão do Python:
  - `json`: decodificar o arquivo de entrada;
  - `argparse`: ler os argumentos da linha de comando;
  - `sys`: mensagens de erro e código de saída.
  - `unittest`, `io`, `contextlib`, `subprocess`, `tempfile`, `pathlib`, `os` e `copy`: testes automatizados.
- **Nenhuma** biblioteca de autômatos ou de Teoria da Computação é usada. A fita, a função
  de transição e todo o processo de computação foram implementados manualmente.
- Não há nada para instalar (sem `pip install`) e nada para compilar.

## 2. Como Executar o Programa

No terminal, a partir da pasta raiz do projeto:

```bash
python main.py <arquivo.json> [--rastreio] [--limite N]
```

> Em alguns sistemas (Linux/macOS) o comando é `python3` em vez de `python`.

Exemplos:

```bash
python main.py exemplos/enunciado.json               # modo normal (somente as CIs)
python main.py exemplos/enunciado.json --rastreio    # Modo de Rastreio (CIs + transições)
python main.py exemplos/anbn.json --rastreio
python main.py exemplos/loop.json --limite 20        # MT que não para: limite de passos
python main.py --help                                # ajuda
```

Opções:

| Opção | Descrição |
|---|---|
| `arquivo` | Caminho do arquivo JSON com a definição da MT (obrigatório). |
| `--rastreio` | Ativa o Modo de Rastreio: além das CIs, mostra a transição usada em cada passo. |
| `--limite N` | Número máximo de passos por cadeia (padrão: 1000). Ao atingir o limite, a execução é interrompida por possível loop. Isso não prova que a cadeia não pertence à linguagem. |

Testes automatizados:

```bash
python testes/teste_fita.py
python testes/teste_maquina.py
python testes/teste_leitor.py
python testes/teste_exibicao.py
python testes/teste_main.py
```

## 3. Forma de Interação

O usuário passa o arquivo JSON como **argumento de linha de comando**. O programa lê e
valida a MT, executa **cada cadeia** de `cadeias_teste` e imprime a computação no terminal.

### 3.1. Formato do arquivo de entrada

```json
{
  "estados": ["q0", "q1", "q2"],
  "alfabeto_entrada": ["a", "b"],
  "alfabeto_fita": ["a", "b", "_"],
  "estado_inicial": "q0",
  "estados_finais": ["q2"],
  "transicoes": [
    ["q0", "a", "q0", "a", "D"],
    ["q0", "b", "q1", "b", "D"],
    ["q1", "b", "q1", "b", "D"],
    ["q1", "_", "q2", "_", "D"]
  ],
  "cadeias_teste": ["aabb", "abbb", "aba"]
}
```

- Cada transição é `[estado_atual, simbolo_lido, proximo_estado, simbolo_escrito, direcao]`.
- Direção: `E` (esquerda) ou `D` (direita). Minúsculas também são aceitas.
- O símbolo branco é `_`. Ele deve estar em `alfabeto_fita` e não pode estar em `alfabeto_entrada`.
- Cada símbolo dos alfabetos tem exatamente 1 caractere.
- `cadeias_teste` é opcional. A cadeia vazia (ε) é escrita como `""`.
- Campos extras (por exemplo, `"descricao"`) são ignorados.

O arquivo é **validado** antes da execução. Em caso de problema, o programa exibe uma
mensagem explicando o erro e termina com código 1. Exemplos de problemas detectados:
campo ausente, estado ou símbolo não declarado, direção inválida, Σ ⊄ Γ e **MT não
determinística** (duas transições diferentes para o mesmo par estado/símbolo):

```
$ python main.py exemplos/invalido_nao_deterministico.json
Erro ao ler exemplos/invalido_nao_deterministico.json: transição 2 ['q0', 'a', 'q1', 'a', 'D']: MT não determinística, já existe δ(q0, a) = ('q0', 'a', 'D')
```

Uma cadeia com símbolos fora de Σ gera um aviso do leitor e é rejeitada pelo `main.py`, sem simular a MT. As demais cadeias continuam sendo processadas.

### 3.2. Formato da saída

Cada CI é exibida como `conteúdo à esquerda da cabeça (estado, símbolo sob a cabeça)
conteúdo à direita da cabeça`:

```
$ python main.py exemplos/enunciado.json

=== Cadeia: 'aabb' ===
Passo 0 : (q0, a) abb_
Passo 1 : a (q0, a) bb_
Passo 2 : aa (q0, b) b_
Passo 3 : aab (q1, b) _
Passo 4 : aabb (q1, _)
Passo 5 : aabb_ (q2, _)
Resultado: ACEITA (Parada em estado final q2)
...
=== Cadeia: 'aba' ===
Passo 0 : (q0, a) ba_
Passo 1 : a (q0, b) a_
Passo 2 : ab (q1, a) _
Resultado: REJEITADA (Travamento: não há transição para (q1, a))
```

No **Modo de Rastreio** (`--rastreio`), cada passo mostra também a transição que gerou a CI:

```
Passo 0 : (q0, a) abb_
Passo 1 : a (q0, a) bb_    [δ(q0, a) = (q0, a, D)]
Passo 2 : aa (q0, b) b_    [δ(q0, a) = (q0, a, D)]
Passo 3 : aab (q1, b) _    [δ(q0, b) = (q1, b, D)]
...
```

### 3.3. Critérios de parada

| Situação | Resultado |
|---|---|
| A máquina entra em um estado final | **ACEITA** |
| Não existe transição para o par (estado, símbolo lido) | **REJEITADA** (travamento) |
| O número de passos atinge `--limite` | **REJEITADA** (interrupção por limite; pertinência inconclusiva) |

O status de rejeição por limite mantém o contrato do motor, mas não representa uma rejeição matemática: a máquina pode aceitar após mais passos. A interface exibe essa ressalva.

### 3.4. Exemplos incluídos (`exemplos/`)

| Arquivo | Linguagem / objetivo |
|---|---|
| `enunciado.json` | Exemplo do enunciado: `a*bb*`, terminando em branco. |
| `anbn.json` | `{ aⁿbⁿ \| n ≥ 0 }`, marcando os símbolos com `X` e `Y`. |
| `palindromo.json` | Palíndromos sobre `{a, b}`. |
| `expansao_esquerda.json` | Sucessor unário: escreve à esquerda da entrada (testa a expansão da fita para a esquerda). |
| `loop.json` | MT que nunca para (testa o limite de passos). |
| `invalido_nao_deterministico.json` | Arquivo inválido de propósito (testa a validação). |

## 4. Organização do Código

```
├── main.py         # ponto de entrada (CLI)
├── leitor.py       # leitura e validação do JSON
├── fita.py         # fita dinâmica (infinita nos dois sentidos)
├── maquina.py      # motor de execução (aplica as transições)
├── exibicao.py     # formatação das CIs e Modo de Rastreio
├── exemplos/       # arquivos JSON de máquinas de exemplo
└── testes/         # testes automatizados de cada módulo
```

Os módulos são independentes: o leitor não executa nada, o motor não imprime nada e a
exibição só formata dados. Eles se comunicam pelas estruturas descritas abaixo.

### `leitor.py`: leitura do JSON

- **`ler(caminho)`** abre o arquivo, decodifica o JSON e chama `validar`.
- **`validar(dados)`** confere a definição formal e monta o dicionário `mt`:

```python
mt = {
    "estados": {"q0", "q1", "q2"},          # Q  (set)
    "alfabeto_entrada": {"a", "b"},         # Σ  (set)
    "alfabeto_fita": {"a", "b", "_"},       # Γ  (set)
    "inicial": "q0",                        # q0
    "finais": {"q2"},                       # F  (set)
    "delta": {("q0", "a"): ("q0", "a", "D"), ...},
    "cadeias": ["aabb", "abbb", "aba"],
}
```

- A função de transição δ é um **dicionário** cuja chave é `(estado, símbolo_lido)` e cujo
  valor é `(próximo_estado, símbolo_escrito, direção)`. Cada passo busca a transição em
  tempo médio O(1), e o fato de cada chave ter um só valor garante o **determinismo**: duas
  transições diferentes para a mesma chave são recusadas na leitura.
- Erros geram a exceção `ErroLeitura`, que o `main.py` transforma em mensagem.

### `fita.py`: fita dinâmica/infinita

- Classe **`Fita`**: `celulas` é uma **lista de símbolos** e `cabeca` é o índice da cabeça.
- Na criação, a cadeia é escrita a partir da posição 0, seguida de um branco `_`.
- **`mover(direcao)`** simula a fita infinita:
  - `D`: se a cabeça passa do fim da lista, um `_` é acrescentado no final;
  - `E`: se a cabeça está na posição 0, um `_` é inserido no início da lista e a cabeça
    continua no índice 0, que agora é a nova célula.
- `ler()`, `escrever(simbolo)` e `copia()` (cópia da lista para o histórico).

### `maquina.py`: execução das transições

- **`executar(mt, cadeia, limite)`** repete o ciclo da MT:
  1. se o estado atual é final → **ACEITA**;
  2. se atingiu o limite de passos → **REJEITADA** (possível loop);
  3. lê o símbolo sob a cabeça e procura `delta[(estado, símbolo)]`; se não existir → **REJEITADA** (travamento);
  4. escreve o novo símbolo, move a cabeça e troca de estado.
- A cada passo registra uma CI no **histórico** (lista de dicionários):

```python
historico = [
    {"passo": 0, "estado": "q0", "fita": ["a", "a", "b", "b", "_"],
     "cabeca": 0, "transicao": None},
    {"passo": 1, "estado": "q0", "fita": [...], "cabeca": 1,
     "transicao": (("q0", "a"), ("q0", "a", "D"))},
    ...
]
resultado = {"status": "ACEITA" | "REJEITADA", "motivo": "..."}
```

### `exibicao.py`: exibição das CIs

- **`formatar_ci(ci)`** divide a fita em três partes (à esquerda da cabeça, símbolo sob a
  cabeça e à direita da cabeça) e monta `Passo N : esq (q, s) dir`.
- **`formatar_transicao(t)`** monta `δ(q, s) = (q', s', d)`.
- **`exibir(cadeia, historico, resultado, rastreio)`** imprime todas as CIs e o resultado,
  acrescentando a transição de cada passo quando o Modo de Rastreio está ativo.

### `main.py`: interface de linha de comando

Lê os argumentos (`argparse`), carrega a MT com `ler`, valida cada cadeia contra Σ e, se válida, chama `executar`. Em seguida chama `exibir` para apresentar o resultado.

### `testes/`

Testes usando apenas a biblioteca padrão do Python: `teste_fita.py` (expansão da fita),
`teste_maquina.py` (motor com MTs escritas à mão) e `teste_leitor.py` (validação e
resultados esperados de todos os exemplos), `teste_exibicao.py` (formatação e rastreio) e `teste_main.py` (interface integrada).
