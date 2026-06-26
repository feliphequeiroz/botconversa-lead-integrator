# 📤 BotConversa Lead Integrator & DDD Tester

Conjunto de scripts em Python para **validar, formatar e enviar leads** de uma planilha Excel para o BotConversa via Webhook. Inclui também ferramentas para **correção em lote** e um utilitário para **testar combinações de DDD**, verificando qual código regional entrega corretamente a mensagem no WhatsApp.

---

## ✨ Funcionalidades

- ✅ **Leitura automática de planilhas `.xlsx`**
- ✅ **Validação e formatação inteligente de telefones** (insere o DDI `55` automaticamente quando ausente)
- ✅ **Modo de Segurança**: Execução em `TESTE` (apenas log no terminal) ou `REAL` (envio efetivo ao webhook)
- ✅ **Controle de delay**: Opção de delay fixo ou intervalo aleatório (ex: 5 a 10 min) para simular comportamento humano e evitar bloqueios.
- ✅ **Filtro por leads específicos**: Utilitário para reenviar apenas contatos que falharam ou precisaram de correção.
- ✅ **Teste de DDD**: Script focado em campanhas de prospecção onde o DDD do contato é desconhecido.
- ✅ **Segurança por Design**: Uso de variáveis de ambiente (`.env`) para proteger tokens e URLs sensíveis.

---

## 📦 Instalação

1. **Clone o repositório:**
   ```bash
   git clone <URL_DO_SEU_REPOSITORIO>
   cd botconversa-lead-integrator
   ```

2. **Crie e ative um ambiente virtual (Recomendado):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # ou no Windows: .venv\Scripts\activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

---

## ⚙️ Configuração (Variáveis de Ambiente)

Para garantir a segurança dos seus dados, os scripts utilizam um arquivo `.env` para carregar URLs e configurações sem expor dados no código-fonte.

1. Faça uma cópia do arquivo de exemplo:
   ```bash
   cp .env.example .env
   ```

2. Abra o arquivo `.env` gerado e preencha com as suas informações:
   ```env
   BOTCONVERSA_WEBHOOK_URL="https://new-backend.botconversa.com.br/api/v1/webhooks-automation/catch/SEU_ID/SEU_TOKEN/"
   PLANILHA_LEADS="nome_da_sua_planilha.xlsx"
   ```

> ⚠️ **Aviso de Segurança:** NUNCA faça commit do seu arquivo `.env` no Git. Ele já está ignorado por padrão no `.gitignore`.

---

## 🚀 Como Usar os Scripts

### 1. Enviar todos os Leads (`enviar_leads.py`)
Script principal. Lê a planilha configurada no `.env`, valida todos os telefones e envia um a um para o webhook do BotConversa.
```bash
python enviar_leads.py
```
*Durante a execução, o script perguntará se você deseja rodar no modo teste ou real, e se deseja ativar o delay seguro.*

### 2. Corrigir telefones manualmente (`corrigir_planilha.py`)
Utilitário para corrigir telefones diretamente na planilha do Excel quando os dados originais vieram incorretos ou em branco.
Abra o script, edite o dicionário `correcoes` com os nomes exatos e os telefones corretos (com DDI e DDD), e então execute:
```bash
python corrigir_planilha.py
```

### 3. Reenviar apenas leads específicos (`enviar_leads_corrigidos.py`)
Caso alguns leads falhem e você precise reenviá-los após corrigi-los, abra o script, adicione os nomes exatos na lista `LEADS_ALVO` e execute:
```bash
python enviar_leads_corrigidos.py
```
*Ele pulará todos os outros registros da planilha e processará apenas os nomes listados.*

### 4. Testador de DDD (`testar_ddd_cbs.py`)
Você tem um número, mas não sabe o DDD correto. Preencha a variável `NUMERO_BASE_TESTE` no seu `.env` e execute o script. Ele concatenará o número base com uma lista dos DDDs mais comuns do Brasil e fará o envio para o webhook.
```bash
python testar_ddd_cbs.py
```
*Depois, basta olhar no painel do BotConversa (ou no WhatsApp) qual das mensagens foi entregue com sucesso para descobrir o DDD real da pessoa.*

---

## 📂 Estrutura de Arquivos Esperada na Planilha Excel

A planilha informada em `PLANILHA_LEADS` deve conter um cabeçalho na primeira linha e seguir a seguinte ordem de colunas (as lidas pelos scripts):

- **Coluna A (1):** Nome da Empresa
- **Coluna B (2):** Nome da Pessoa
- **Coluna F (6):** Telefone de Contato

Os scripts ignoram linhas vazias e contatos sem telefone.