import os
import time
import datetime
import random

import openpyxl
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Carrega variáveis de ambiente do arquivo .env
# Copie `.env.example` para `.env` e preencha os valores antes de executar.
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# CONFIGURAÇÕES — definidas no arquivo .env
# ---------------------------------------------------------------------------

# URL do webhook do BotConversa
WEBHOOK_URL = os.getenv("BOTCONVERSA_WEBHOOK_URL", "")

# Nome do arquivo Excel com os leads
PLANILHA_NOME = os.getenv("PLANILHA_LEADS", "leads_botconversa.xlsx")

# ---------------------------------------------------------------------------
# LEADS ALVO — Nomes exatos dos leads que devem ser re-enviados/corrigidos.
#
# Como preencher:
#   Adicione os nomes exatamente como aparecem na coluna "Nome Pessoa"
#   da planilha (incluindo maiúsculas, acentos e espaços).
#
# Exemplo:
#   LEADS_ALVO = {
#       "Nome Exemplo Um",
#       "Nome Exemplo Dois",
#       "Nome Exemplo Três",
#   }
# ---------------------------------------------------------------------------
LEADS_ALVO = {
    # Preencha com os nomes dos leads que precisam ser reenviados:
    # "Nome Exemplo Um",
    # "Nome Exemplo Dois",
}


def validar_e_formatar_telefone(val):
    """
    Valida e formata um número de telefone para o padrão internacional brasileiro (E.164).

    Regras:
    - Remove caracteres não numéricos e sufixos ".0" (de células numéricas no Excel).
    - Se iniciar com "55" e tiver 12 ou 13 dígitos → retorna como está.
    - Se tiver 10 ou 11 dígitos → adiciona o DDI "55" e retorna.
    - Qualquer outro formato → retorna None (inválido).
    """
    if val is None:
        return None

    str_val = str(val).strip()
    if str_val.endswith(".0"):
        str_val = str_val[:-2]

    digits = "".join(c for c in str_val if c.isdigit())

    if digits.startswith("55"):
        if len(digits) in (12, 13):
            return digits
    else:
        if len(digits) in (10, 11):
            return "55" + digits

    return None


def enviar_leads_corrigidos():
    """
    Lê a planilha de leads e envia APENAS os leads listados em LEADS_ALVO.

    Use este script quando precisar reenviar um subconjunto específico de leads
    (ex.: leads que falharam anteriormente ou que precisam de correção de telefone).

    Estrutura esperada da planilha (linha 1 = cabeçalho):
        Coluna 1 → Nome da Empresa
        Coluna 2 → Nome da Pessoa
        Coluna 6 → Telefone de Contato
    """

    if not WEBHOOK_URL:
        print("❌ Erro: A variável de ambiente BOTCONVERSA_WEBHOOK_URL não está definida.")
        print("   Configure o arquivo .env antes de executar. Veja .env.example.")
        return

    if not LEADS_ALVO:
        print("❌ Erro: LEADS_ALVO está vazio. Preencha a lista no início do script.")
        return

    print("📖 Carregando planilha...")
    wb = openpyxl.load_workbook(PLANILHA_NOME, data_only=True)
    sheet = wb.active
    rows = list(sheet.iter_rows(values_only=True))
    leads = rows[1:]

    # Filtra apenas os leads alvo (correspondência exata pelo nome)
    leads_filtrados = [r for r in leads if r[1] in LEADS_ALVO]

    if not leads_filtrados:
        print("⚠️ Nenhum lead da lista LEADS_ALVO foi encontrado na planilha.")
        return

    print(f"🎯 Leads encontrados para envio: {len(leads_filtrados)}")
    for r in leads_filtrados:
        print(f"  - {r[1]} | Tel: {r[5]} | Empresa: {r[0]}")

    print()
    modo = input(
        "Deseja executar em MODO REAL ou MODO TESTE?\nDigite 'real' ou 'teste': "
    ).strip().lower()

    if modo not in ("real", "teste"):
        print("❌ Opção inválida. Execução abortada.")
        return

    delay_aleatorio = False
    if modo == "real":
        d = input("Ativar INTERVALO SEGURO ALEATÓRIO (5 a 10 min entre envios)? (S/N): ").strip().lower()
        if d == "s":
            delay_aleatorio = True
            print("🛡️ Intervalo seguro ativado!")

    print(f"\n🚀 Iniciando envio em MODO: {modo.upper()}\n")

    sucesso_count = 0
    erro_count = 0
    ignorado_count = 0
    total = len(leads_filtrados)

    for idx, row in enumerate(leads_filtrados, 1):
        empresa = row[0]
        nome = row[1]
        tel_original = str(row[5]) if row[5] else "Vazio"
        telefone = validar_e_formatar_telefone(row[5])

        if not telefone:
            print(f"⚠️ [{idx}/{total}] Ignorado (ainda inválido): {nome} ({tel_original})")
            ignorado_count += 1
            continue

        timestamp_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Payload enviado ao webhook — ajuste os campos conforme o seu fluxo no BotConversa
        payload = {
            "lead name": str(nome) if nome else "",
            "timestamp": timestamp_atual,
            "lead phone": telefone,
            "lead company": str(empresa) if empresa else "",
        }

        if modo == "teste":
            print(f"[{idx}/{total}] [TESTE] Payload: {payload}")
            sucesso_count += 1
        else:
            try:
                response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
                if response.status_code in (200, 201):
                    print(f"✅ [{idx}/{total}] Enviado com sucesso: {nome} ({telefone})")
                    sucesso_count += 1
                else:
                    print(f"⚠️ [{idx}/{total}] Falha (Status {response.status_code}): {nome}")
                    erro_count += 1
            except Exception as e:
                print(f"❌ [{idx}/{total}] Erro ao enviar {nome}: {e}")
                erro_count += 1

            if idx < total:
                if delay_aleatorio:
                    espera = random.randint(300, 600)
                    print(f"⏳ Aguardando {round(espera / 60, 1)} min ({espera}s)...")
                    time.sleep(espera)
                else:
                    time.sleep(1)

    print("\n================ RESUMO ================")
    print(f"Modo: {modo.upper()}")
    print(f"Enviados com sucesso:       {sucesso_count}")
    print(f"Ignorados (ainda inválidos): {ignorado_count}")
    print(f"Erros / Falhas:             {erro_count}")
    print("========================================")


if __name__ == "__main__":
    enviar_leads_corrigidos()
