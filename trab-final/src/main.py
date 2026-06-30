import os
import shutil

import pandas as pd

import ajustes
from pipeline import processar_imagem
from utils import carregar_csvs, limpar_placa


def preparar_outputs():
    os.makedirs(ajustes.PASTA_SAIDA, exist_ok=True)

    # Limpa imagens de execucoes anteriores para nao misturar resultado velho com novo
    for nome in ["deteccoes", "exemplo_pipeline"]:
        shutil.rmtree(os.path.join(ajustes.PASTA_SAIDA, nome), ignore_errors=True)

    for nome in ["resultados.csv", "resumo.csv"]:
        caminho = os.path.join(ajustes.PASTA_SAIDA, nome)
        if os.path.exists(caminho):
            os.remove(caminho)


def grupo_da_imagem(nome):
    return "roubada" if "roubada" in nome else "original"


def tipo_real_da_placa(placa):
    placa = limpar_placa(placa)
    antiga = len(placa) == 7 and placa[:3].isalpha() and placa[3:].isdigit()
    mercosul = (
        len(placa) == 7
        and placa[:3].isalpha()
        and placa[3].isdigit()
        and placa[4].isalpha()
        and placa[5:].isdigit()
    )

    if mercosul:
        return "Mercosul"
    if antiga:
        return "Antiga"
    return "Indefinida"


def rotulo_tipo_curto(tipo):
    if tipo == "Mercosul":
        return "M"
    if tipo == "Antiga":
        return "A"
    return "I"


def printar_linha(resultado):
    placa_prevista = resultado["placa_prevista"] or "-"
    tipo = rotulo_tipo_curto(resultado["tipo"])
    acerto_roi = "sim" if resultado["acerto_roi"] else "nao"
    acerto_tipo = "sim" if resultado["acerto_tipo"] else "nao"
    acerto_placa = "sim" if resultado["acerto_placa"] else "nao"
    print(
        f"{resultado['image_path']:<24} "
        f"{resultado['placa_real']:<8} "
        f"{placa_prevista:<9} "
        f"{tipo:^4} "
        f"{resultado['iou']:>5.2f} "
        f"{acerto_roi:^5} "
        f"{acerto_tipo:^5} "
        f"{acerto_placa:^7}"
    )


def calcular_resumo(grupo, linhas):
    # Junta os acertos de um grupo e transforma em X/Y e porcentagem
    total_caracteres = sum(r["total_caracteres"] for r in linhas)
    acertos_caracteres = sum(r["acertos_caracteres"] for r in linhas)
    quantidade = len(linhas)
    acertos_roi = sum(r["acerto_roi"] for r in linhas)
    acertos_tipo = sum(r["acerto_tipo"] for r in linhas)
    acertos_placa = sum(r["acerto_placa"] for r in linhas)

    return {
        "grupo": grupo,
        "quantidade": quantidade,
        "acertos_caracteres": acertos_caracteres,
        "total_caracteres": total_caracteres,
        "acuracia_caractere_pct": (
            acertos_caracteres / total_caracteres * 100 if total_caracteres else 0
        ),
        "acertos_roi": acertos_roi,
        "total_roi": quantidade,
        "precisao_roi_pct": acertos_roi / quantidade * 100 if quantidade else 0,
        "acertos_tipo": acertos_tipo,
        "total_tipo": quantidade,
        "acuracia_tipo_pct": acertos_tipo / quantidade * 100 if quantidade else 0,
        "acertos_placa": acertos_placa,
        "total_placa": quantidade,
        "acuracia_placa_pct": acertos_placa / quantidade * 100 if quantidade else 0,
    }


def montar_resumo(resultados):
    return [
        calcular_resumo("total", resultados),
        calcular_resumo(
            "original", [r for r in resultados if r["grupo"] == "original"]
        ),
        calcular_resumo("roubada", [r for r in resultados if r["grupo"] == "roubada"]),
    ]


def gerar_exemplos_teste():
    # Gera passo a passo de imagens extras sem colocar essas imagens nas metricas.
    for item in ajustes.IMAGENS_TESTE:
        caminho = os.path.join(ajustes.PASTA_IMAGENS, item["image_path"])
        if not os.path.exists(caminho):
            continue
        processar_imagem(
            caminho=caminho,
            caixa_real=item["caixa"],
            placa_real=item["placa"],
            salvar_etapas=True,
        )


# fstring printa bonitinho
# <, > alinha, ^ centraliza
# O numero define a largura da coluna, .2f mostra numero com 2 casas
def printar_resumo(resumo):
    print()
    print(
        f"{'grupo':<9} {'qtd':>3} {'caractere':>18} {'ROI':>16} {'tipo':>16} {'placa':>16}"
    )
    print("-" * 82)
    for linha in resumo:
        caracteres = f"{linha['acertos_caracteres']}/{linha['total_caracteres']} {linha['acuracia_caractere_pct']:.2f}%"
        roi = f"{linha['acertos_roi']}/{linha['total_roi']} {linha['precisao_roi_pct']:.2f}%"
        tipo = f"{linha['acertos_tipo']}/{linha['total_tipo']} {linha['acuracia_tipo_pct']:.2f}%"
        placa = f"{linha['acertos_placa']}/{linha['total_placa']} {linha['acuracia_placa_pct']:.2f}%"
        print(
            f"{linha['grupo']:<9} {linha['quantidade']:>3} "
            f"{caracteres:>18} {roi:>16} {tipo:>16} {placa:>16}"
        )


def main():
    preparar_outputs()
    dados = carregar_csvs()
    resultados = []
    exemplos_salvos = set()

    cabecalho = f"{'imagem':<24} {'real':<8} {'prevista':<9} {'tipo':^4} {'IoU':>5} {'ROI':^5} {'T':^5} {'placa':^7}"
    print(cabecalho)
    print("-" * len(cabecalho))
    for _, linha in dados.iterrows():
        if (
            int(linha["w"]) == 0
            or int(linha["h"]) == 0
            or not str(linha["placa"]).strip()
        ):
            continue

        caminho = os.path.join(ajustes.PASTA_IMAGENS, linha["image_path"])
        salvar_etapas = linha["image_path"] in ajustes.IMAGENS_EXEMPLO
        if not ajustes.IMAGENS_EXEMPLO:
            salvar_etapas = not exemplos_salvos

        caixa_real = (
            int(linha["x"]),
            int(linha["y"]),
            int(linha["w"]),
            int(linha["h"]),
        )
        resultado = processar_imagem(
            caminho=caminho,
            caixa_real=caixa_real,
            placa_real=linha["placa"],
            salvar_etapas=salvar_etapas,
        )
        resultado["grupo"] = grupo_da_imagem(linha["image_path"])
        resultado["tipo_real"] = tipo_real_da_placa(linha["placa"])
        resultado["acerto_tipo"] = resultado["tipo"] == resultado["tipo_real"]

        if salvar_etapas:
            exemplos_salvos.add(linha["image_path"])
        resultados.append(resultado)
        printar_linha(resultado)

    if not resultados:
        print("Nenhuma imagem com caixa e placa preenchidas.")
        return

    resumo = montar_resumo(resultados)
    resultados_csv = pd.DataFrame(resultados).drop(columns=["total_caracteres"])
    resultados_csv.to_csv(f"{ajustes.PASTA_SAIDA}/resultados.csv", index=False)
    pd.DataFrame(resumo).to_csv(f"{ajustes.PASTA_SAIDA}/resumo.csv", index=False)
    printar_resumo(resumo)
    gerar_exemplos_teste()


if __name__ == "__main__":
    main()
