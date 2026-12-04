"""
leitor.py - Leitura e validação do arquivo da MT (Pessoa 1)

Lê o arquivo JSON com a definição formal da Máquina de Turing, valida a
definição e devolve o dicionário mt no formato do contrato:

    {"estados": set, "alfabeto_entrada": set, "alfabeto_fita": set,
     "inicial": str, "finais": set,
     "delta": {(estado, simbolo): (prox_estado, escrito, direcao)},
     "cadeias": list}

Formato esperado do arquivo (sugestão do enunciado):

    {
      "estados": ["q0", "q1", "q2"],
      "alfabeto_entrada": ["a", "b"],
      "alfabeto_fita": ["a", "b", "_"],
      "estado_inicial": "q0",
      "estados_finais": ["q2"],
      "transicoes": [["q0", "a", "q0", "a", "D"], ...],
      "cadeias_teste": ["aabb", "abbb", "aba"]
    }

Qualquer problema na definição gera um ErroLeitura com uma mensagem que
explica o que está errado (em vez de deixar o motor falhar depois).
"""

import json
import sys

BRANCO = "_"
DIRECOES = {"E", "D"}

CAMPOS_OBRIGATORIOS = [
    "estados",
    "alfabeto_entrada",
    "alfabeto_fita",
    "estado_inicial",
    "estados_finais",
    "transicoes",
]


class ErroLeitura(ValueError):
    """Arquivo da MT ausente, mal formatado ou com definição inválida."""


# ----------------------------------------------------------------------------
# Funções auxiliares de validação
# ----------------------------------------------------------------------------

def _lista_de_strings(dados: dict, campo: str, vazia_ok: bool = False) -> list:
    """Garante que dados[campo] é uma lista de strings não vazias."""
    valor = dados[campo]
    if not isinstance(valor, list):
        raise ErroLeitura(f"'{campo}' deve ser uma lista, recebido {type(valor).__name__}")
    if not valor and not vazia_ok:
        raise ErroLeitura(f"'{campo}' não pode ser vazio")
    for item in valor:
        if not isinstance(item, str) or item == "":
            raise ErroLeitura(f"'{campo}' contém um item inválido: {item!r} (esperado texto não vazio)")
    return valor


def _sem_repeticao(lista: list, campo: str) -> set:
    """Converte para conjunto, recusando elementos repetidos."""
    conjunto = set(lista)
    if len(conjunto) != len(lista):
        repetidos = sorted({x for x in lista if lista.count(x) > 1})
        raise ErroLeitura(f"'{campo}' tem elementos repetidos: {', '.join(repetidos)}")
    return conjunto


def _simbolos_de_um_caractere(alfabeto: set, campo: str) -> None:
    """A fita guarda um caractere por célula, então cada símbolo tem tamanho 1."""
    for s in alfabeto:
        if len(s) != 1:
            raise ErroLeitura(f"'{campo}': o símbolo {s!r} deve ter exatamente 1 caractere")


def _ler_transicoes(lista, estados: set, gama: set) -> dict:
    """
    Converte a lista de transições [q, s, q', s', d] no dicionário delta
    {(q, s): (q', s', d)}, validando cada uma e garantindo o determinismo.
    """
    if not isinstance(lista, list):
        raise ErroLeitura("'transicoes' deve ser uma lista")

    delta = {}
    for i, t in enumerate(lista, start=1):
        onde = f"transição {i} {t!r}"
        if not isinstance(t, list) or len(t) != 5:
            raise ErroLeitura(f"{onde}: formato esperado [estado, lido, prox_estado, escrito, direcao]")
        if not all(isinstance(x, str) for x in t):
            raise ErroLeitura(f"{onde}: todos os campos devem ser texto")

        q, lido, q_prox, escrito, direcao = t
        direcao = direcao.upper()

        if q not in estados:
            raise ErroLeitura(f"{onde}: estado de origem '{q}' não está em 'estados'")
        if q_prox not in estados:
            raise ErroLeitura(f"{onde}: estado de destino '{q_prox}' não está em 'estados'")
        if lido not in gama:
            raise ErroLeitura(f"{onde}: símbolo lido '{lido}' não está em 'alfabeto_fita'")
        if escrito not in gama:
            raise ErroLeitura(f"{onde}: símbolo escrito '{escrito}' não está em 'alfabeto_fita'")
        if direcao not in DIRECOES:
            raise ErroLeitura(f"{onde}: direção '{t[4]}' inválida (use 'E' ou 'D')")

        chave = (q, lido)
        valor = (q_prox, escrito, direcao)
        if chave in delta and delta[chave] != valor:
            # Dois destinos diferentes para o mesmo (estado, símbolo): não é determinística.
            raise ErroLeitura(
                f"{onde}: MT não determinística, já existe δ({q}, {lido}) = {delta[chave]}"
            )
        delta[chave] = valor
    return delta


def _ler_cadeias(lista, sigma: set) -> list:
    """
    Lê as cadeias de teste. A cadeia vazia ("") é permitida (palavra ε).
    Cadeias com símbolos fora de Σ não pertencem a Σ*: são mantidas (a MT
    vai processá-las normalmente), mas geram um aviso.
    """
    if not isinstance(lista, list):
        raise ErroLeitura("'cadeias_teste' deve ser uma lista")
    cadeias = []
    for c in lista:
        if not isinstance(c, str):
            raise ErroLeitura(f"'cadeias_teste': {c!r} não é texto")
        invalidos = sorted(set(c) - sigma)
        if invalidos:
            print(
                f"Aviso: a cadeia {c!r} contém símbolos fora do alfabeto de entrada: "
                f"{', '.join(invalidos)}",
                file=sys.stderr,
            )
        cadeias.append(c)
    return cadeias


# ----------------------------------------------------------------------------
# Função principal
# ----------------------------------------------------------------------------

def validar(dados) -> dict:
    """Valida o conteúdo já decodificado do JSON e monta o dicionário mt."""
    if not isinstance(dados, dict):
        raise ErroLeitura("o arquivo deve conter um objeto JSON { ... }")

    faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in dados]
    if faltando:
        raise ErroLeitura(f"campos obrigatórios ausentes: {', '.join(faltando)}")

    # Q
    estados = _sem_repeticao(_lista_de_strings(dados, "estados"), "estados")

    # Σ e Γ
    sigma = _sem_repeticao(_lista_de_strings(dados, "alfabeto_entrada"), "alfabeto_entrada")
    gama = _sem_repeticao(_lista_de_strings(dados, "alfabeto_fita"), "alfabeto_fita")
    _simbolos_de_um_caractere(sigma, "alfabeto_entrada")
    _simbolos_de_um_caractere(gama, "alfabeto_fita")

    if BRANCO in sigma:
        raise ErroLeitura(f"o branco '{BRANCO}' não pode pertencer ao alfabeto de entrada")
    if BRANCO not in gama:
        raise ErroLeitura(f"o branco '{BRANCO}' deve pertencer ao alfabeto da fita")
    if not sigma <= gama:
        faltam = sorted(sigma - gama)
        raise ErroLeitura(f"Σ deve estar contido em Γ; faltam na fita: {', '.join(faltam)}")

    # q0
    inicial = dados["estado_inicial"]
    if not isinstance(inicial, str) or inicial not in estados:
        raise ErroLeitura(f"estado inicial {inicial!r} não está em 'estados'")

    # F
    finais = _sem_repeticao(_lista_de_strings(dados, "estados_finais", vazia_ok=True), "estados_finais")
    if not finais <= estados:
        raise ErroLeitura(f"estados finais fora de 'estados': {', '.join(sorted(finais - estados))}")

    # δ
    delta = _ler_transicoes(dados["transicoes"], estados, gama)

    # cadeias (opcional: sem cadeias o programa só não testa nada)
    cadeias = _ler_cadeias(dados.get("cadeias_teste", []), sigma)

    return {
        "estados": estados,
        "alfabeto_entrada": sigma,
        "alfabeto_fita": gama,
        "inicial": inicial,
        "finais": finais,
        "delta": delta,
        "cadeias": cadeias,
    }


def ler(caminho: str) -> dict:
    """Lê o arquivo JSON em `caminho` e devolve o dicionário mt validado."""
    try:
        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)
    except FileNotFoundError:
        raise ErroLeitura(f"arquivo não encontrado: {caminho}") from None
    except json.JSONDecodeError as e:
        raise ErroLeitura(f"JSON inválido em {caminho} (linha {e.lineno}, coluna {e.colno}): {e.msg}") from None
    return validar(dados)
