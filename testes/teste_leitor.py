"""Testes do leitor e dos exemplos. Rodar a partir da raiz: python testes/teste_leitor.py"""
import copy
import os
import sys

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)
from leitor import ler, validar, ErroLeitura
from maquina import executar

EX = os.path.join(RAIZ, "exemplos")

BASE = {
    "estados": ["q0", "q1", "q2"],
    "alfabeto_entrada": ["a", "b"],
    "alfabeto_fita": ["a", "b", "_"],
    "estado_inicial": "q0",
    "estados_finais": ["q2"],
    "transicoes": [
        ["q0", "a", "q0", "a", "D"],
        ["q0", "b", "q1", "b", "D"],
        ["q1", "b", "q1", "b", "D"],
        ["q1", "_", "q2", "_", "D"],
    ],
    "cadeias_teste": ["aabb", "abbb", "aba"],
}


def com(**mudancas):
    d = copy.deepcopy(BASE)
    d.update(mudancas)
    return d


def deve_falhar(dados, trecho):
    try:
        validar(dados)
    except ErroLeitura as e:
        assert trecho in str(e), f"mensagem inesperada: {e}"
        return
    assert False, f"deveria ter recusado ({trecho})"


def teste_contrato_enunciado():
    mt = ler(os.path.join(EX, "enunciado.json"))
    assert mt["estados"] == {"q0", "q1", "q2"}
    assert mt["alfabeto_entrada"] == {"a", "b"}
    assert mt["alfabeto_fita"] == {"a", "b", "_"}
    assert mt["inicial"] == "q0" and mt["finais"] == {"q2"}
    assert mt["delta"][("q1", "_")] == ("q2", "_", "D")
    assert len(mt["delta"]) == 4
    assert mt["cadeias"] == ["aabb", "abbb", "aba"]


def teste_direcao_minuscula():
    d = com(transicoes=[["q0", "a", "q0", "a", "d"]])
    assert validar(d)["delta"][("q0", "a")][2] == "D"


def teste_cadeias_opcionais():
    d = com()
    del d["cadeias_teste"]
    assert validar(d)["cadeias"] == []


def teste_arquivo_inexistente():
    try:
        ler(os.path.join(EX, "nao_existe.json"))
        assert False
    except ErroLeitura as e:
        assert "não encontrado" in str(e)


def teste_erros_de_validacao():
    d = com(); del d["transicoes"]
    deve_falhar(d, "ausentes")
    deve_falhar(com(estados="q0"), "lista")
    deve_falhar(com(estados=["q0", "q0", "q1", "q2"]), "repetidos")
    deve_falhar(com(estado_inicial="q9"), "inicial")
    deve_falhar(com(estados_finais=["q9"]), "finais")
    deve_falhar(com(alfabeto_fita=["a", "b"]), "branco")
    deve_falhar(com(alfabeto_entrada=["a", "b", "_"], alfabeto_fita=["a", "b", "_"]), "branco")
    deve_falhar(com(alfabeto_fita=["a", "_"]), "contido")
    deve_falhar(com(alfabeto_entrada=["ab"], alfabeto_fita=["ab", "_"]), "1 caractere")
    deve_falhar(com(transicoes=[["q0", "a", "q0", "a"]]), "formato")
    deve_falhar(com(transicoes=[["q9", "a", "q0", "a", "D"]]), "origem")
    deve_falhar(com(transicoes=[["q0", "a", "q9", "a", "D"]]), "destino")
    deve_falhar(com(transicoes=[["q0", "Z", "q0", "a", "D"]]), "lido")
    deve_falhar(com(transicoes=[["q0", "a", "q0", "Z", "D"]]), "escrito")
    deve_falhar(com(transicoes=[["q0", "a", "q0", "a", "R"]]), "direção")
    deve_falhar(ler_bruto("invalido_nao_deterministico.json"), "não determinística")


def ler_bruto(nome):
    import json
    with open(os.path.join(EX, nome), encoding="utf-8") as f:
        return json.load(f)


def resultados(nome, limite=1000):
    mt = ler(os.path.join(EX, nome))
    return {c: executar(mt, c, limite)[1]["status"] for c in mt["cadeias"]}


def teste_exemplo_anbn():
    r = resultados("anbn.json")
    aceitas = {c for c, s in r.items() if s == "ACEITA"}
    assert aceitas == {"", "ab", "aabb", "aaabbb"}, aceitas


def teste_exemplo_palindromo():
    r = resultados("palindromo.json")
    aceitas = {c for c, s in r.items() if s == "ACEITA"}
    assert aceitas == {"", "a", "aba", "abba", "babab"}, aceitas


def teste_exemplo_expansao_esquerda():
    mt = ler(os.path.join(EX, "expansao_esquerda.json"))
    hist, res = executar(mt, "111")
    assert res["status"] == "ACEITA"
    assert "".join(hist[-1]["fita"]).strip("_") == "1111"


def teste_exemplo_loop():
    r = resultados("loop.json", limite=30)
    assert r == {"a": "REJEITADA"}


if __name__ == "__main__":
    for nome, func in list(globals().items()):
        if nome.startswith("teste_"):
            func()
            print(f"OK  {nome}")
    print("Todos os testes do leitor passaram.")
