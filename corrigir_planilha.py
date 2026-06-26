import os

import openpyxl
from dotenv import load_dotenv

load_dotenv()

# Nome do arquivo Excel a ser corrigido
PLANILHA_NOME = os.getenv("PLANILHA_LEADS", "leads_botconversa.xlsx")

# ---------------------------------------------------------------------------
# MAPEAMENTO DE CORREÇÕES DE TELEFONE
#
# Use este dicionário para corrigir manualmente o telefone de leads específicos
# cujos números estavam errados ou ausentes na planilha original.
#
# Formato:
#   "Nome Exato da Pessoa na Planilha": 55DDD9XXXXXXXX  (int ou str)
#
# Exemplo:
#   correcoes = {
#       "Nome Exemplo Um":  5511999998888,
#       "Nome Exemplo Dois": 5521999997777,
#       "Nome Exemplo Três": 5531988886666,
#   }
#
# ATENÇÃO:
#   - O nome deve ser IDÊNTICO ao da coluna "Nome Pessoa" (Coluna 2) da planilha.
#   - O telefone deve incluir DDI (55) + DDD (2 dígitos) + número (8 ou 9 dígitos).
#   - Este arquivo NÃO deve conter dados reais ao ser commitado no Git.
#     Preencha localmente e mantenha fora do controle de versão se necessário.
# ---------------------------------------------------------------------------
correcoes = {
    # Descomente e preencha conforme necessário:
    # "Nome Exemplo Um":  5511999998888,
    # "Nome Exemplo Dois": 5521999997777,
    # "Nome Exemplo Três": 5531988886666,
}


def corrigir_planilha():
    """
    Aplica correções manuais de telefone na planilha de leads.

    Percorre todas as linhas da planilha e, quando o nome da pessoa (Coluna 2)
    corresponde a uma entrada no dicionário `correcoes`, substitui o valor
    da célula de telefone (Coluna 6) pelo número correto e salva o arquivo.
    """

    if not correcoes:
        print("⚠️ O dicionário 'correcoes' está vazio. Nada a fazer.")
        print("   Preencha o dicionário no início do script com os nomes e telefones corretos.")
        return

    print(f"📖 Carregando planilha '{PLANILHA_NOME}' para correção...")
    wb = openpyxl.load_workbook(PLANILHA_NOME)
    sheet = wb.active

    correcoes_realizadas = 0

    # Percorre as linhas a partir da segunda (pula o cabeçalho)
    for r in range(2, sheet.max_row + 1):
        nome = sheet.cell(row=r, column=2).value  # Coluna 2 → Nome da Pessoa

        if nome in correcoes:
            novo_telefone = correcoes[nome]
            telefone_antigo = sheet.cell(row=r, column=6).value  # Coluna 6 → Contato

            sheet.cell(row=r, column=6).value = novo_telefone
            print(f"✏️ Corrigido: {nome} | Tel antigo: {telefone_antigo} -> Novo tel: {novo_telefone}")
            correcoes_realizadas += 1

    if correcoes_realizadas > 0:
        wb.save(PLANILHA_NOME)
        print(f"💾 Planilha salva com sucesso! {correcoes_realizadas} correção(ões) aplicada(s).")
    else:
        print("⚠️ Nenhuma correspondência encontrada. Verifique se os nomes estão exatamente iguais aos da planilha.")


if __name__ == "__main__":
    corrigir_planilha()
