# 💰 CaioFinanças — Agente Financeiro Inteligente

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-API-4285f4?style=for-the-badge&logo=google&logoColor=white)
![Status](https://img.shields.io/badge/Status-Funcional-22c55e?style=for-the-badge)

**Agente financeiro pessoal com IA Generativa — seguro, inteligente e acessível.**

*Projeto Final | Curso GenAI Bradesco + Digital Innovation One*

</div>

---

## 🎯 O que é?

O **CaioFinanças** é um chatbot financeiro inteligente que ajuda você a:

- 📊 **Analisar gastos** por categoria com detalhamento completo
- 💰 **Receber recomendações** de investimento baseadas no seu perfil
- 🎯 **Acompanhar metas** financeiras com barra de progresso
- 📋 **Consultar extrato** e transações recentes
- 🔒 **Sem alucinações** — só responde com base nos dados reais

---

## ⚡ Quickstart

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/lab-agente-financeiro.git
cd lab-agente-financeiro

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute o app
streamlit run src/app.py
```

> **Sem API key?** O app funciona automaticamente no modo offline com motor de regras inteligente!

> **Com API key?** Cole sua chave gratuita do [Google AI Studio](https://aistudio.google.com/apikey) na sidebar para respostas mais naturais.

---

## 🏗️ Arquitetura

```mermaid
flowchart TD
    A["👤 Cliente"] -->|Pergunta| B["💬 Interface Streamlit"]
    B --> C{"🔑 API Key?"}
    C -->|Sim| D["🤖 Google Gemini"]
    C -->|Não| E["⚙️ Motor de Regras"]
    D --> F["📁 Dados Mockados"]
    E --> F
    F --> G["🛡️ Validação Anti-Alucinação"]
    G --> H["✅ Resposta Segura"]
    H --> B
```

---

## 📁 Estrutura do Projeto

```
lab-agente-financeiro/
├── README.md
├── requirements.txt
│
├── data/                          # Dados mockados
│   ├── transacoes.csv             # 45 transações (3 meses)
│   ├── historico_atendimento.csv  # 10 atendimentos anteriores
│   ├── perfil_investidor.json     # Perfil do cliente
│   └── produtos_financeiros.json  # 5 produtos financeiros
│
├── docs/                          # Documentação completa
│   ├── 01-documentacao-agente.md  # Caso de uso e arquitetura
│   ├── 02-base-conhecimento.md    # Estratégia de dados
│   ├── 03-prompts.md              # Engenharia de prompts
│   ├── 04-metricas.md             # Avaliação e testes
│   └── 05-pitch.md                # Roteiro do pitch (3 min)
│
├── src/                           # Código da aplicação
│   └── app.py                     # Chatbot Streamlit completo
│
└── assets/                        # Diagramas e imagens
```

---

## 🔒 Anti-Alucinação

O setor financeiro **não tolera erros**. O CaioFinanças implementa:

| Estratégia | Implementação |
|---|---|
| Dados exclusivos | Respostas SOMENTE baseadas nos CSV/JSON |
| Fonte citada | "De acordo com suas transações..." |
| Admissão | Se não sabe, diz que não sabe |
| Perfil respeitado | Recomendações filtradas por perfil |
| Sem previsões | Recusa previsões de mercado |
| Temperature 0.3 | Respostas mais determinísticas |
| 10 regras explícitas | No system prompt |

---

## 🧪 Testes Realizados

| Cenário | Status |
|---|---|
| Consulta de gastos por categoria | ✅ |
| Recomendação de investimento | ✅ |
| Pergunta fora do escopo | ✅ |
| Produto financeiro inexistente | ✅ |
| Solicitação de dados sensíveis | ✅ |
| Acompanhamento de metas | ✅ |
| Consulta de saldo | ✅ |
| Saudação personalizada | ✅ |
| Detalhes de produto | ✅ |
| Previsão de mercado | ✅ |

Detalhes em [docs/04-metricas.md](docs/04-metricas.md).

---

## 📖 Documentação

| Documento | Conteúdo |
|---|---|
| [Documentação do Agente](docs/01-documentacao-agente.md) | Caso de uso, persona, arquitetura, segurança |
| [Base de Conhecimento](docs/02-base-conhecimento.md) | Dados utilizados e estratégia de integração |
| [Prompts](docs/03-prompts.md) | System prompt, cenários e edge cases |
| [Métricas](docs/04-metricas.md) | 10 cenários de teste com resultados |
| [Pitch](docs/05-pitch.md) | Roteiro de 3 minutos |

---

## 🛠️ Tecnologias

- **[Streamlit](https://streamlit.io/)** — Interface de chat interativa
- **[Google Gemini API](https://ai.google.dev/)** — LLM para respostas naturais (gratuito)
- **[Pandas](https://pandas.pydata.org/)** — Análise e processamento de dados
- **Python 3.10+** — Linguagem principal

---

## 👤 Autor

**Caio Soares** — Desenvolvedor · 26 anos

Projeto final do curso **Formação GenAI com Gemini** do Bradesco em parceria com a [Digital Innovation One](https://www.dio.me/).

---

<div align="center">

*Feito com 💜 e muita vontade de aprender*

</div>
