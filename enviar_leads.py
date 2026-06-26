import os
import time
import datetime
import random

import openpyxl
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Carrega variáveis de ambiente do arquivo .env (se existir)
# Copie `.env.example` para `.env` e preencha os valores antes de executar.
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# CONFIGURAÇÕES
# Defina estas variáveis no arquivo .env (nunca hardcode aqui).
# ---------------------------------------------------------------------------

# URL do webhook do BotConversa (obtida no painel > Automações > Webhooks)
WEBHOOK_URL = os.getenv("BOTCONVERSA_WEBHOOK_URL", "")

# Nome do arquivo Excel com os leads (deve estar na mesma pasta que este script)
PLANILHA_NOME = os.getenv("PLANILHA_LEADS", "leads_botconversa.xlsx")


def validar_e_formatar_telefone(val):
    """
    Valida e formata um número de telefone para o padrão internacional brasileiro (E.164).

    Regras:
    - Remove caracteres não numéricos e sufixos ".0" (de células numéricas no Excel).
    - Se iniciar com "55" e tiver 12 ou 13 dígitos → retorna como está.
    - Se tiver 10 ou 11 dígitos → adiciona o DDI "55" e retorna.
    - Qualquer outro formato → retorna None (inválido).

    Exemplos válidos de entrada:
        "5511999998888"  → "5511999998888"
        "11999998888"    → "5511999998888"
        "(11) 99999-8888" → "5511999998888"
    """
    if val is None:
        return None

    # Converte para string e remove decimais ".0" que o Excel pode gerar
    str_val = str(val).strip()
    if str_val.endswith(".0"):
        str_val = str_val[:-2]

    # Extrai apenas os dígitos
    digits = "".join(c for c in str_val if c.isdigit())

    # Valida o comprimento esperado
    if digits.startswith("55"):
        if len(digits) in (12, 13):
            return digits
    else:
        # Assume DDI 55 ausente — adiciona
        if len(digits) in (10, 11):
            return "55" + digits

    return None  # Formato inválido ou suspeito


def enviar_leads():
    """
    Lê a planilha de leads, valida os telefones e envia cada lead
    para o webhook do BotConversa via HTTP POST.

    Estrutura esperada da planilha (linha 1 = cabeçalho):
        Coluna 1 → Nome da Empresa
        Coluna 2 → Nome da Pessoa
        Coluna 6 → Telefone de Contato
    """

    # Valida se a URL do webhook foi configurada
    if not WEBHOOK_URL:
        print("❌ Erro: A variável de ambiente BOTCONVERSA_WEBHOOK_URL não está definida.")
        print("   Configure o arquivo .env antes de executar. Veja .env.example.")
        return

    if not os.path.exists(PLANILHA_NOME):
        print(f"❌ Erro: O arquivo '{PLANILHA_NOME}' não foi encontrado no diretório atual.")
        return

    print("📖 Carregando planilha...")
    wb = openpyxl.load_workbook(PLANILHA_NOME, data_only=True)
    sheet = wb.active

    # Lê todas as linhas (inclusive cabeçalho)
    rows = list(sheet.iter_rows(values_only=True))
    if len(rows) <= 1:
        print("❌ A planilha está vazia ou possui apenas o cabeçalho.")
        return

    headers = rows[0]
    leads = rows[1:]

    print(f"📊 Total de leads encontrados: {len(leads)}")
    print("\n--- Mapeamento de Colunas Detectado ---")
    print(f"Nome Empresa ->  Coluna 1 ('{headers[0]}')")
    print(f"Nome Pessoa  ->  Coluna 2 ('{headers[1]}')")
    print(f"Contato      ->  Coluna 6 ('{headers[5]}')")
    print("--------------------------------------\n")

    # -----------------------------------------------------------------------
    # Modo de execução: 'teste' (apenas log) ou 'real' (envio efetivo)
    # -----------------------------------------------------------------------
    modo = input(
        "Deseja executar em MODO REAL (enviar para o webhook) ou MODO TESTE (apenas mostrar no terminal)?\n"
        "Digite 'real' ou 'teste': "
    ).strip().lower()

    if modo not in ("real", "teste"):
        print("❌ Opção inválida. Execução abortada.")
        return

    delay_modo = "padrao"
    delay_min = 1.0
    delay_max = 1.0

    if modo == "real":
        delay_input = input(
            "Deseja ativar o INTERVALO SEGURO ALEATÓRIO (5 a 10 minutos entre envios)? (S/N): "
        ).strip().lower()

        if delay_input == "s":
            delay_modo = "aleatorio"
            delay_min = 300   # 5 minutos
            delay_max = 600   # 10 minutos
            print("🛡️ Intervalo seguro ativado: entre 5 e 10 minutos de espera aleatória a cada lead.")
        else:
            delay_custom = input("Defina o intervalo fixo em segundos entre cada envio (Padrão: 1.0): ").strip()
            if delay_custom:
                try:
                    delay_min = float(delay_custom)
                    delay_max = delay_min
                except ValueError:
                    print("⚠️ Valor inválido para delay. Usando padrão de 1.0 segundo.")

    print(f"\n🚀 Iniciando processamento em MODO: {modo.upper()}\n")

    sucesso_count = 0
    erro_count = 0
    ignorado_count = 0

    for idx, row in enumerate(leads, 1):
        # Mapeamento das colunas da planilha
        empresa = row[0]
        nome = row[1]
        telefone_original = str(row[5]).strip() if row[5] is not None else "Vazio"
        telefone = validar_e_formatar_telefone(row[5])

        # Ignora linhas completamente vazias
        if not nome and not row[5] and not empresa:
            continue

        if not telefone:
            print(f"⚠️ [{idx}/{len(leads)}] Ignorado (Telefone inválido/suspeito): {nome} ({telefone_original})")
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
            print(f"[{idx}/{len(leads)}] [TESTE] Payload: {payload}")
            sucesso_count += 1
        else:
            try:
                response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
                if response.status_code in (200, 201):
                    print(f"✅ [{idx}/{len(leads)}] Enviado com sucesso: {nome} ({telefone})")
                    sucesso_count += 1
                else:
                    print(f"⚠️ [{idx}/{len(leads)}] Falha no webhook (Status: {response.status_code}): {nome}")
                    erro_count += 1
            except Exception as e:
                print(f"❌ [{idx}/{len(leads)}] Erro ao enviar {nome}: {e}")
                erro_count += 1

            # Aguarda apenas se não for o último lead
            if idx < len(leads):
                if delay_modo == "aleatorio":
                    tempo_espera = random.randint(int(delay_min), int(delay_max))
                    minutos_espera = round(tempo_espera / 60, 2)
                    print(f"⏳ Aguardando {minutos_espera} minutos ({tempo_espera}s) para simular comportamento humano...")
                    time.sleep(tempo_espera)
                else:
                    time.sleep(delay_min)

    print("\n================ RESUMO ================")
    print(f"Modo: {modo.upper()}")
    print(f"Processados com sucesso: {sucesso_count}")
    print(f"Ignorados (suspeitos):   {ignorado_count}")
    print(f"Erros / Falhas:          {erro_count}")
    print("========================================")


if __name__ == "__main__":
    enviar_leads()
