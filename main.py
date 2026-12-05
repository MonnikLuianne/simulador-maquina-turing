"""
main.py - Ponto de entrada
Uso: python main.py exemplos/enunciado.json [--rastreio] [--limite N]
"""
import argparse
import sys

from leitor import ler, ErroLeitura
from maquina import executar, LIMITE_PADRAO
from exibicao import exibir


def main():
    p = argparse.ArgumentParser(description="Simulador de Máquina de Turing Determinística")
    p.add_argument("arquivo", help="arquivo JSON com a definição da MT")
    p.add_argument("--rastreio", action="store_true", help="mostra a transição usada em cada passo")
    p.add_argument("--limite", type=int, default=LIMITE_PADRAO, help="limite de passos por cadeia (possível loop)")
    args = p.parse_args()

    if args.limite < 1:
        p.error("--limite deve ser um inteiro positivo")

    try:
        mt = ler(args.arquivo)
    except (ErroLeitura, OSError, UnicodeError) as e:
        print(f"Erro ao ler {args.arquivo}: {e}", file=sys.stderr)
        sys.exit(1)

    if not mt["cadeias"]:
        print("Nenhuma cadeia em 'cadeias_teste' para testar.")
    for cadeia in mt["cadeias"]:
        invalidos = sorted(set(cadeia) - mt["alfabeto_entrada"])
        if invalidos:
            historico = []
            resultado = {
                "status": "REJEITADA",
                "motivo": "Símbolos fora do alfabeto de entrada: " + ", ".join(invalidos),
            }
        else:
            historico, resultado = executar(mt, cadeia, args.limite)
        exibir(cadeia, historico, resultado, args.rastreio)


if __name__ == "__main__":
    main()

