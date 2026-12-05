"""
exibicao.py - Formatação das CIs e Modo de Rastreio (Pessoa 3)

Recebe historico e resultado (gerados por maquina.executar) e imprime:
    Passo 0 : (q0, a) abb_
    ...
    Resultado: ACEITA (Parada em estado final q2)

Cada CI é mostrada como: <fita à esquerda da cabeça> (estado, símbolo sob a
cabeça) <fita à direita da cabeça>. No Modo de Rastreio, cada passo também
mostra a transição δ que levou àquela configuração.
"""


def formatar_ci(ci: dict) -> str:
    """Monta a linha 'Passo N : esq (q, s) dir' de uma configuração instantânea."""
    fita, c = ci["fita"], ci["cabeca"]
    esq = "".join(fita[:c])        # conteúdo à esquerda da cabeça
    simb = fita[c]                 # símbolo sob a cabeça
    dir_ = "".join(fita[c + 1:])   # conteúdo à direita da cabeça

    linha = f"Passo {ci['passo']} : "
    if esq:
        linha += esq + " "
    linha += f"({ci['estado']}, {simb})"
    if dir_:
        linha += " " + dir_
    return linha


def formatar_transicao(transicao) -> str:
    """Formata ((q, s), (q', s', d)) como 'δ(q, s) = (q', s', d)'."""
    (q, s), (q2, escrito, direcao) = transicao
    return f"δ({q}, {s}) = ({q2}, {escrito}, {direcao})"


def exibir(cadeia: str, historico: list, resultado: dict, rastreio: bool = False) -> None:
    """Imprime todas as CIs da computação e o resultado final."""
    titulo = repr(cadeia) if cadeia else "ε (vazia)"
    print(f"\n=== Cadeia: {titulo} ===")

    for ci in historico:
        linha = formatar_ci(ci)
        if rastreio and ci["transicao"]:
            linha += f"    [{formatar_transicao(ci['transicao'])}]"
        print(linha)

    print(f"Resultado: {resultado['status']} ({resultado['motivo']})")
    if resultado["motivo"].startswith("Limite de "):
        print("Observação: execução interrompida; não é possível concluir se a cadeia pertence à linguagem.")
