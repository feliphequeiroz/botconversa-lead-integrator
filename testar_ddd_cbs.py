import os
import time
import datetime

import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Carrega variáveis de ambiente do arquivo .env
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# CONFIGURAÇÕES — defina no arquivo .env
# ---------------------------------------------------------------------------

# URL do webhook do BotConversa
WEBHOOK_URL = os.getenv("BOTCONVERSA_WEBHOOK_URL", "")

# ---------------------------------------------------------------------------
# NÚMERO BASE PARA TESTE DE DDD
#
# Preencha com os dígitos do número SEM o DDD e SEM o DDI (55).
# O script combinará automaticamente este número com cada DDD da lista abaixo.
#
# Exemplo (número fictício): "999998888"
# ---------------------------------------------------------------------------
NUMERO_BASE = os.getenv("NUMERO_BASE_TESTE", "")  # Ex: "999998888"

# ---------------------------------------------------------------------------
# NOME/EMPRESA DO LEAD DE TESTE
#
# Usado apenas no payload enviado ao webhook para identificar o teste.
# Substitua pelo nome genérico que desejar ver no BotConversa.
# ---------------------------------------------------------------------------
NOME_LEAD_TESTE = os.getenv("NOME_LEAD_TESTE", "Lead Teste DDD")
EMPRESA_LEAD_TESTE = os.getenv("EMPRESA_LEAD_TESTE", "Empresa Teste")

# ---------------------------------------------------------------------------
# LISTA DE DDDs BRASILEIROS PARA TESTAR
#
# Adicione ou remova DDDs conforme necessário.
# Formato: ("DDD", "Descrição da cidade/estado")
# ---------------------------------------------------------------------------
DDDS = [
    ("11", "São Paulo - SP"),
    ("21", "Rio de Janeiro - RJ"),
    ("31", "Belo Horizonte - MG"),
    ("41", "Curitiba - PR"),
    ("51", "Porto Alegre - RS"),
    ("61", "Brasília - DF"),
    ("71", "Salvador - BA"),
    ("81", "Recife - PE"),
    ("85", "Fortaleza - CE"),
    ("91", "Belém - PA"),
    ("92", "Manaus - AM"),
    ("98", "São Luís - MA"),
    ("99", "Imperatriz - MA"),
]


def main():
    """
    Testa combinações de DDD para um número base, enviando cada combinação
    ao webhook do BotConversa.

    Use este script quando você conhece o número de um lead mas não sabe
    qual DDD está associado a ele. O script envia o número com cada DDD
    da lista e você verifica no BotConversa qual entregou a mensagem.
    """

    if not WEBHOOK_URL:
        print("❌ Erro: BOTCONVERSA_WEBHOOK_URL não definida no .env.")
        return

    if not NUMERO_BASE:
        print("❌ Erro: NUMERO_BASE_TESTE não definida no .env.")
        print("   Preencha com os dígitos do número SEM DDD. Ex: NUMERO_BASE_TESTE=999998888")
        return

    print("=" * 55)
    print("🔎 TESTE DE DDD — BotConversa Lead Integrator")
    print("=" * 55)
    print(f"Número base:           {NUMERO_BASE}")
    print(f"Lead de teste:         {NOME_LEAD_TESTE}")
    print(f"Total de DDDs a testar: {len(DDDS)}")
    print("=" * 55)
    print()

    modo = input(
        "Deseja executar em MODO REAL ou MODO TESTE?\nDigite 'real' ou 'teste': "
    ).strip().lower()

    if modo not in ("real", "teste"):
        print("❌ Opção inválida. Execução abortada.")
        return

    print()

    for ddd, cidade in DDDS:
        telefone_completo = f"55{ddd}{NUMERO_BASE}"
        timestamp_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Payload enviado ao webhook — identifica cada tentativa pelo DDD testado
        payload = {
            "lead name": f"{NOME_LEAD_TESTE} (DDD {ddd} - {cidade})",
            "timestamp": timestamp_atual,
            "lead phone": telefone_completo,
            "lead company": EMPRESA_LEAD_TESTE,
        }

        if modo == "teste":
            print(f"[TESTE] DDD {ddd} ({cidade}): {telefone_completo}")
        else:
            try:
                response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
                if response.status_code in (200, 201):
                    print(f"✅ Enviado: DDD {ddd} ({cidade}) -> {telefone_completo}")
                else:
                    print(f"⚠️ Falha (Status {response.status_code}): DDD {ddd} ({cidade})")
            except Exception as e:
                print(f"❌ Erro: DDD {ddd} ({cidade}): {e}")

            # Aguarda 1 segundo entre cada envio para não sobrecarregar o webhook
            time.sleep(1)

    print()
    print("=" * 55)
    print("✅ Teste concluído!")
    print("Verifique no BotConversa qual DDD entregou a mensagem.")
    print("=" * 55)


if __name__ == "__main__":
    main()
