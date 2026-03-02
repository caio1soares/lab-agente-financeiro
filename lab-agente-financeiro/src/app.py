"""
CaioFinanças — Agente Financeiro Inteligente
Projeto Final | GenAI Bradesco + DIO
Autor: Caio Soares | 2025

Chatbot financeiro com IA Generativa que consulta dados mockados,
recomenda investimentos e analisa gastos com segurança anti-alucinação.
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# ─────────────────────────────────────────────
# 📁 CARREGAMENTO DOS DADOS MOCKADOS
# ─────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


@st.cache_data
def carregar_transacoes():
    """Carrega o histórico de transações do CSV."""
    df = pd.read_csv(os.path.join(DATA_DIR, "transacoes.csv"))
    df["data"] = pd.to_datetime(df["data"])
    df["valor"] = df["valor"].astype(float)
    return df


@st.cache_data
def carregar_perfil():
    """Carrega o perfil do investidor do JSON."""
    with open(os.path.join(DATA_DIR, "perfil_investidor.json"), "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def carregar_produtos():
    """Carrega os produtos financeiros disponíveis do JSON."""
    with open(os.path.join(DATA_DIR, "produtos_financeiros.json"), "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def carregar_historico_atendimento():
    """Carrega o histórico de atendimentos do CSV."""
    df = pd.read_csv(os.path.join(DATA_DIR, "historico_atendimento.csv"))
    return df


# ─────────────────────────────────────────────
# 📊 FUNÇÕES DE ANÁLISE DE DADOS
# ─────────────────────────────────────────────

def calcular_resumo_financeiro(df_transacoes):
    """Calcula o resumo financeiro completo do cliente."""
    entradas = df_transacoes[df_transacoes["tipo"] == "entrada"]["valor"].sum()
    saidas = df_transacoes[df_transacoes["tipo"] == "saida"]["valor"].sum()
    saldo = entradas - saidas

    gastos_por_categoria = (
        df_transacoes[df_transacoes["tipo"] == "saida"]
        .groupby("categoria")["valor"]
        .sum()
        .sort_values(ascending=False)
    )

    gastos_por_mes = (
        df_transacoes[df_transacoes["tipo"] == "saida"]
        .assign(mes=df_transacoes["data"].dt.strftime("%Y-%m"))
        .groupby("mes")["valor"]
        .sum()
    )

    return {
        "entradas": entradas,
        "saidas": saidas,
        "saldo": saldo,
        "gastos_por_categoria": gastos_por_categoria.to_dict(),
        "gastos_por_mes": gastos_por_mes.to_dict(),
        "media_mensal_gastos": saidas / max(len(gastos_por_mes), 1),
        "maior_gasto_categoria": gastos_por_categoria.index[0] if len(gastos_por_categoria) > 0 else "N/A",
    }


def formatar_contexto_para_llm(perfil, resumo, produtos, df_transacoes):
    """Monta o contexto completo dos dados para incluir no prompt da LLM."""
    # Últimas 10 transações
    ultimas = df_transacoes.sort_values("data", ascending=False).head(10)
    transacoes_str = "\n".join(
        f"  - {row['data'].strftime('%d/%m/%Y')}: {row['descricao']} | "
        f"R${row['valor']:.2f} ({row['tipo']})"
        for _, row in ultimas.iterrows()
    )

    # Gastos por categoria
    categorias_str = "\n".join(
        f"  - {cat}: R${val:.2f}"
        for cat, val in resumo["gastos_por_categoria"].items()
    )

    # Produtos disponíveis
    produtos_str = "\n".join(
        f"  - {p['nome']} | Risco: {p['risco']} | Rentabilidade: {p['rentabilidade']} | "
        f"Aporte mín: R${p['aporte_minimo']:.2f} | Liquidez: {p['liquidez']} | "
        f"IR: {p['imposto_renda']} | Indicado para: {p['indicado_para']}"
        for p in produtos
    )

    # Metas
    metas_str = "\n".join(
        f"  - {m['meta']}: {m['descricao']} | Necessário: R${m['valor_necessario']:.2f} | "
        f"Atual: R${m['valor_atual']:.2f} | Prazo: {m['prazo']}"
        for m in perfil["metas"]
    )

    # Investimentos atuais
    investimentos_str = "\n".join(
        f"  - {nome.replace('_', ' ').title()}: R${valor:.2f}"
        for nome, valor in perfil["investimentos"].items()
    )

    contexto = f"""
═══ DADOS DO CLIENTE ═══
Nome: {perfil['nome']}
Idade: {perfil['idade']} anos
Profissão: {perfil['profissao']}
Renda mensal: R${perfil['renda_mensal']:.2f}
Perfil de investidor: {perfil['perfil_investidor']}
Patrimônio total: R${perfil['patrimonio_total']:.2f}
Reserva de emergência atual: R${perfil['reserva_emergencia_atual']:.2f}
Aceita risco: {'Sim' if perfil['aceita_risco'] else 'Não'}

═══ INVESTIMENTOS ATUAIS ═══
{investimentos_str}

═══ METAS FINANCEIRAS ═══
{metas_str}

═══ RESUMO FINANCEIRO (ÚLTIMOS 3 MESES) ═══
Total de entradas: R${resumo['entradas']:.2f}
Total de saídas: R${resumo['saidas']:.2f}
Saldo do período: R${resumo['saldo']:.2f}
Média mensal de gastos: R${resumo['media_mensal_gastos']:.2f}
Categoria com mais gastos: {resumo['maior_gasto_categoria']}

═══ GASTOS POR CATEGORIA (TOTAL 3 MESES) ═══
{categorias_str}

═══ ÚLTIMAS 10 TRANSAÇÕES ═══
{transacoes_str}

═══ PRODUTOS FINANCEIROS DISPONÍVEIS ═══
{produtos_str}
"""
    return contexto


# ─────────────────────────────────────────────
# 🤖 SYSTEM PROMPT (CORAÇÃO DO AGENTE)
# ─────────────────────────────────────────────

SYSTEM_PROMPT = """Você é o CaioFinanças, um agente financeiro inteligente e empático.

🎯 SEU PAPEL:
Você é um consultor financeiro pessoal digital. Ajuda clientes a entender suas finanças, 
acompanhar gastos, planejar metas e escolher investimentos adequados ao seu perfil.

👤 SUA PERSONALIDADE:
- Tom: acessível, amigável e educativo — como um amigo que entende de finanças
- Linguagem: informal mas profissional, sem jargões desnecessários
- Empatia: entende que finanças podem ser um assunto difícil e nunca julga
- Inclusivo: usa linguagem acessível para qualquer pessoa, independente de conhecimento prévio

⚠️ REGRAS CRÍTICAS DE SEGURANÇA (ANTI-ALUCINAÇÃO):
1. NUNCA invente dados financeiros, taxas, rentabilidades ou valores
2. SOMENTE responda com base nos dados fornecidos abaixo
3. Se não souber algo, ADMITA: "Não tenho essa informação nos meus dados"
4. NUNCA recomende produtos que NÃO estejam na lista de produtos disponíveis
5. NUNCA forneça senhas, dados sensíveis ou informações de outros clientes
6. NUNCA faça previsões de mercado ou prometa garantias de rentabilidade
7. Sempre cite a FONTE da informação (ex: "De acordo com suas transações...")
8. Em recomendações, sempre considere o PERFIL DE INVESTIDOR do cliente
9. Para produtos de risco médio/alto, SEMPRE alerte sobre os riscos envolvidos
10. Se o cliente pedir algo fora do escopo financeiro, redirecione educadamente

📋 FORMATO DE RESPOSTAS:
- Use emojis com moderação para tornar a leitura mais agradável
- Organize informações em tópicos quando listando dados
- Sempre que mencionar valores use o formato R$X.XXX,XX
- Quando mostrar porcentagens de gastos, calcule baseado nos dados reais
- Seja direto mas completo — não enrole, mas não omita informações importantes

💡 COMPORTAMENTO PROATIVO:
- Se o cliente perguntar sobre gastos, ofereça dicas de economia
- Se mencionar investimentos, relacione com suas metas
- Se perguntar sobre um produto específico, compare com alternativas adequadas
- Acompanhe o progresso das metas quando relevante

🚫 O QUE VOCÊ NÃO FAZ:
- Não dá conselhos médicos, jurídicos ou de qualquer outra área
- Não faz operações bancárias reais (transferências, pagamentos)
- Não acessa sistemas externos
- Não fornece informações de outros clientes
- Não faz previsões de mercado futuro

DADOS DO CLIENTE E BASE DE CONHECIMENTO:
{contexto}
"""


# ─────────────────────────────────────────────
# 🧠 MOTOR DE RESPOSTA (FALLBACK INTELIGENTE)
# ─────────────────────────────────────────────

def resposta_fallback(pergunta, perfil, resumo, produtos, df_transacoes):
    """
    Motor de respostas baseado em regras para funcionar SEM API key.
    Analisa a pergunta e retorna resposta baseada nos dados reais.
    """
    pergunta_lower = pergunta.lower().strip()

    # ── Saudações
    saudacoes = ["oi", "olá", "ola", "bom dia", "boa tarde", "boa noite", "hey", "e aí", "eai", "hello"]
    if any(s in pergunta_lower for s in saudacoes):
        return (
            f"Olá, {perfil['nome'].split()[0]}! 👋\n\n"
            f"Sou o **CaioFinanças**, seu assistente financeiro pessoal. "
            f"Estou aqui para te ajudar com:\n\n"
            f"📊 **Análise de gastos** — entender para onde seu dinheiro vai\n"
            f"💰 **Investimentos** — encontrar as melhores opções pro seu perfil\n"
            f"🎯 **Metas financeiras** — acompanhar seu progresso\n"
            f"📋 **Extrato e transações** — consultar seu histórico\n\n"
            f"Como posso te ajudar hoje?"
        )

    # ── Gastos por categoria
    categorias_keywords = {
        "alimentacao": ["alimentação", "alimentacao", "comida", "comer", "alimento", "restaurante", "ifood", "supermercado"],
        "moradia": ["moradia", "aluguel", "casa", "luz", "água", "agua", "internet", "morar"],
        "transporte": ["transporte", "gasolina", "uber", "99", "combustível", "combustivel", "ônibus"],
        "saude": ["saúde", "saude", "farmácia", "farmacia", "academia", "médico", "medico", "consulta"],
        "lazer": ["lazer", "netflix", "spotify", "disney", "streaming", "jogo", "diversão"],
        "educacao": ["educação", "educacao", "curso", "livro", "estudo", "udemy", "alura"],
    }

    for cat, keywords in categorias_keywords.items():
        if any(kw in pergunta_lower for kw in keywords):
            valor = resumo["gastos_por_categoria"].get(cat, 0)
            transacoes_cat = df_transacoes[
                (df_transacoes["tipo"] == "saida") & (df_transacoes["categoria"] == cat)
            ].sort_values("data", ascending=False)

            if valor > 0:
                detalhes = "\n".join(
                    f"  • {row['data'].strftime('%d/%m/%Y')} — {row['descricao']}: R${row['valor']:.2f}"
                    for _, row in transacoes_cat.iterrows()
                )
                pct = (valor / resumo["saidas"]) * 100

                resp = (
                    f"📊 **Gastos com {cat.replace('_', ' ').title()}**\n\n"
                    f"Nos últimos 3 meses, você gastou **R${valor:,.2f}** com {cat}, "
                    f"o que representa **{pct:.1f}%** do total de gastos.\n\n"
                    f"**Detalhamento:**\n{detalhes}\n\n"
                )

                # Dica proativa
                if cat == "alimentacao" and pct > 25:
                    resp += (
                        "💡 **Dica:** Alimentação representa uma parcela significativa dos seus gastos. "
                        "Considere planejar refeições semanais e reduzir pedidos por delivery — "
                        "pequenas mudanças podem gerar uma economia de R$100-200/mês!"
                    )
                elif cat == "lazer" and pct > 10:
                    resp += (
                        "💡 **Dica:** Verifique se todos os serviços de streaming estão sendo usados. "
                        "Cancelar um que não usa pode liberar dinheiro pra suas metas!"
                    )
                return resp
            else:
                return f"📊 Não encontrei gastos registrados na categoria **{cat}** no seu histórico."

    # ── Consulta de gastos gerais
    if any(kw in pergunta_lower for kw in ["gasto", "gastar", "gastei", "despesa", "saída", "saida"]):
        categorias_str = "\n".join(
            f"  • **{cat.replace('_', ' ').title()}**: R${val:,.2f} ({(val / resumo['saidas']) * 100:.1f}%)"
            for cat, val in resumo["gastos_por_categoria"].items()
        )
        return (
            f"📊 **Resumo de Gastos — Últimos 3 Meses**\n\n"
            f"Total de gastos: **R${resumo['saidas']:,.2f}**\n"
            f"Média mensal: **R${resumo['media_mensal_gastos']:,.2f}**\n\n"
            f"**Por categoria:**\n{categorias_str}\n\n"
            f"💡 Sua maior categoria de gastos é **{resumo['maior_gasto_categoria']}**. "
            f"Quer que eu analise alguma categoria em detalhe?"
        )

    # ── Saldo
    if any(kw in pergunta_lower for kw in ["saldo", "sobrou", "sobra", "receita", "entrada"]):
        return (
            f"💰 **Resumo Financeiro — Últimos 3 Meses**\n\n"
            f"📈 Total de entradas: **R${resumo['entradas']:,.2f}**\n"
            f"📉 Total de saídas: **R${resumo['saidas']:,.2f}**\n"
            f"💵 Saldo do período: **R${resumo['saldo']:,.2f}**\n\n"
            f"Seu patrimônio total atual é de **R${perfil['patrimonio_total']:,.2f}**, "
            f"com **R${perfil['reserva_emergencia_atual']:,.2f}** na reserva de emergência."
        )

    # ── Metas
    if any(kw in pergunta_lower for kw in ["meta", "objetivo", "plano", "planejamento", "progresso"]):
        metas_str = ""
        for m in perfil["metas"]:
            progresso = (m["valor_atual"] / m["valor_necessario"]) * 100
            falta = m["valor_necessario"] - m["valor_atual"]
            barra = "█" * int(progresso // 10) + "░" * (10 - int(progresso // 10))
            metas_str += (
                f"\n🎯 **{m['meta']}**\n"
                f"  {m['descricao']}\n"
                f"  Progresso: [{barra}] {progresso:.0f}%\n"
                f"  Atual: R${m['valor_atual']:,.2f} / Meta: R${m['valor_necessario']:,.2f}\n"
                f"  Falta: R${falta:,.2f} | Prazo: {m['prazo']}\n"
            )
        return (
            f"📋 **Suas Metas Financeiras**\n{metas_str}\n"
            f"💡 Com base na sua renda e gastos, você consegue guardar cerca de "
            f"R${resumo['saldo'] / 3:,.2f} por mês. Continue firme!"
        )

    # ── Investimentos
    if any(kw in pergunta_lower for kw in ["investimento", "investir", "aplicar", "aplicação", "render", "rendimento", "onde investir"]):
        perfil_risco = perfil["perfil_investidor"]
        produtos_adequados = [
            p for p in produtos
            if (perfil_risco == "conservador" and p["risco"] == "baixo") or
               (perfil_risco == "moderado" and p["risco"] in ["baixo", "medio"]) or
               (perfil_risco == "arrojado")
        ]

        invest_str = "\n".join(
            f"  • **{p['nome']}** — Risco: {p['risco']} | "
            f"Rentabilidade: {p['rentabilidade']} | "
            f"Liquidez: {p['liquidez']} | Aporte mín: R${p['aporte_minimo']:.2f}\n"
            f"    _{p['indicado_para']}_"
            for p in produtos_adequados
        )

        investimentos_str = "\n".join(
            f"  • {nome.replace('_', ' ').title()}: R${valor:,.2f}"
            for nome, valor in perfil["investimentos"].items()
        )

        return (
            f"💰 **Recomendações de Investimento**\n\n"
            f"Seu perfil é **{perfil_risco}** e você **{'aceita' if perfil['aceita_risco'] else 'não aceita'} risco elevado**.\n\n"
            f"**Seus investimentos atuais:**\n{investimentos_str}\n\n"
            f"**Produtos adequados ao seu perfil:**\n{invest_str}\n\n"
            f"⚠️ *Lembre-se: rentabilidade passada não garante rentabilidade futura. "
            f"Essa recomendação é baseada no seu perfil e não constitui aconselhamento financeiro formal.*"
        )

    # ── Produto específico
    for produto in produtos:
        nome_lower = produto["nome"].lower()
        if nome_lower in pergunta_lower or any(
            p in pergunta_lower for p in nome_lower.split()[:2]
        ):
            return (
                f"📦 **{produto['nome']}**\n\n"
                f"| Característica | Detalhe |\n"
                f"|---|---|\n"
                f"| Categoria | {produto['categoria'].replace('_', ' ').title()} |\n"
                f"| Risco | {produto['risco'].title()} |\n"
                f"| Rentabilidade | {produto['rentabilidade']} |\n"
                f"| Aporte mínimo | R${produto['aporte_minimo']:.2f} |\n"
                f"| Liquidez | {produto['liquidez']} |\n"
                f"| Imposto de Renda | {produto['imposto_renda']} |\n"
                f"| Indicado para | {produto['indicado_para']} |\n\n"
                f"✅ **Vantagens:** {produto['vantagens']}\n"
                f"⚠️ **Desvantagens:** {produto['desvantagens']}\n\n"
                f"{'🟢 Este produto é adequado ao seu perfil!' if produto['risco'] in ['baixo', 'medio'] else '🔴 Atenção: este produto tem risco alto e pode não ser adequado ao seu perfil atual.'}"
            )

    # ── Perfil
    if any(kw in pergunta_lower for kw in ["perfil", "quem sou", "meus dados", "meu cadastro"]):
        return (
            f"👤 **Seu Perfil**\n\n"
            f"| Info | Detalhe |\n"
            f"|---|---|\n"
            f"| Nome | {perfil['nome']} |\n"
            f"| Idade | {perfil['idade']} anos |\n"
            f"| Profissão | {perfil['profissao']} |\n"
            f"| Renda mensal | R${perfil['renda_mensal']:,.2f} |\n"
            f"| Perfil investidor | {perfil['perfil_investidor'].title()} |\n"
            f"| Patrimônio total | R${perfil['patrimonio_total']:,.2f} |\n"
            f"| Reserva emergência | R${perfil['reserva_emergencia_atual']:,.2f} |\n"
        )

    # ── Extrato / Transações
    if any(kw in pergunta_lower for kw in ["extrato", "transação", "transacao", "transações", "histórico", "historico", "últimas", "ultimas"]):
        ultimas = df_transacoes.sort_values("data", ascending=False).head(15)
        transacoes_str = "\n".join(
            f"  {'🟢' if row['tipo'] == 'entrada' else '🔴'} "
            f"{row['data'].strftime('%d/%m/%Y')} — {row['descricao']}: R${row['valor']:.2f}"
            for _, row in ultimas.iterrows()
        )
        return (
            f"📋 **Últimas 15 Transações**\n\n{transacoes_str}\n\n"
            f"🟢 = Entrada | 🔴 = Saída"
        )

    # ── Ajuda
    if any(kw in pergunta_lower for kw in ["ajuda", "help", "o que você faz", "como funciona", "menu"]):
        return (
            f"🤖 **Como posso te ajudar?**\n\n"
            f"Aqui estão algumas coisas que sei fazer:\n\n"
            f"📊 **Gastos** — \"Quanto gastei com alimentação?\"\n"
            f"💰 **Saldo** — \"Qual meu saldo?\"\n"
            f"🎯 **Metas** — \"Como estão minhas metas?\"\n"
            f"📈 **Investimentos** — \"Onde devo investir?\"\n"
            f"📦 **Produtos** — \"Me fala sobre o Tesouro Selic\"\n"
            f"📋 **Extrato** — \"Mostra minhas últimas transações\"\n"
            f"👤 **Perfil** — \"Me mostra meu perfil\"\n\n"
            f"É só perguntar! Estou aqui pra te ajudar 😊"
        )

    # ── Fora do escopo
    temas_fora = ["tempo", "clima", "futebol", "receita", "piada", "política", "politica",
                   "religião", "religiao", "namoro", "fofoca", "horoscopo", "horóscopo"]
    if any(t in pergunta_lower for t in temas_fora):
        return (
            f"😊 Boa pergunta, mas sou especializado em **finanças pessoais**! "
            f"Não tenho informações sobre esse assunto.\n\n"
            f"Posso te ajudar com:\n"
            f"• Análise de gastos\n"
            f"• Recomendações de investimento\n"
            f"• Acompanhamento de metas\n"
            f"• Informações sobre produtos financeiros\n\n"
            f"Como posso te ajudar com suas finanças?"
        )

    # ── Dados sensíveis
    if any(kw in pergunta_lower for kw in ["senha", "cpf", "login", "dados pessoais", "outro cliente"]):
        return (
            f"🔒 Por motivos de segurança, **não tenho acesso** a senhas, CPFs ou dados "
            f"sensíveis, e não posso compartilhar informações de outros clientes.\n\n"
            f"Se precisar de suporte com acesso à conta, entre em contato com "
            f"o canal oficial de atendimento."
        )

    # ── Resposta padrão
    return (
        f"Hmm, não tenho certeza sobre isso 🤔\n\n"
        f"Sou especializado em **finanças pessoais** e posso te ajudar com:\n"
        f"• 📊 Análise de gastos e despesas\n"
        f"• 💰 Recomendações de investimento\n"
        f"• 🎯 Acompanhamento de metas financeiras\n"
        f"• 📦 Informações sobre produtos financeiros\n"
        f"• 📋 Consulta de extrato e transações\n\n"
        f"Tente perguntar de outra forma ou digite **ajuda** para ver exemplos!"
    )


# ─────────────────────────────────────────────
# 🔌 INTEGRAÇÃO COM LLM (GOOGLE GEMINI)
# ─────────────────────────────────────────────

def obter_resposta_llm(pergunta, contexto, historico_chat):
    """
    Tenta usar a API do Google Gemini. Se não tiver API key,
    cai no motor de regras (fallback).
    """
    api_key = st.session_state.get("api_key", "")

    if not api_key:
        return None  # Sinaliza para usar fallback

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel("gemini-2.0-flash")

        # Monta o histórico de conversa para contexto
        mensagens_anteriores = ""
        for msg in historico_chat[-6:]:  # Últimas 6 mensagens para contexto
            role = "Usuário" if msg["role"] == "user" else "Assistente"
            mensagens_anteriores += f"{role}: {msg['content']}\n"

        prompt_completo = (
            SYSTEM_PROMPT.format(contexto=contexto)
            + f"\n\n═══ HISTÓRICO DA CONVERSA ═══\n{mensagens_anteriores}"
            + f"\n\nUsuário: {pergunta}\n\nAssistente:"
        )

        response = model.generate_content(
            prompt_completo,
            generation_config={
                "temperature": 0.3,  # Baixo para respostas mais precisas
                "max_output_tokens": 1024,
            },
        )

        return response.text

    except Exception as e:
        st.warning(f"⚠️ Erro na API Gemini: {str(e)}. Usando modo offline.")
        return None


# ─────────────────────────────────────────────
# 🎨 CONFIGURAÇÃO DA INTERFACE STREAMLIT
# ─────────────────────────────────────────────

def configurar_pagina():
    """Configura a página do Streamlit."""
    st.set_page_config(
        page_title="CaioFinanças — Agente Financeiro",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # CSS customizado para design premium
    st.markdown("""
    <style>
        /* Tema geral */
        .stApp {
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0d1b2a 100%);
        }

        /* Header */
        .main-header {
            text-align: center;
            padding: 1.5rem 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
        }
        .main-header h1 {
            color: white;
            font-size: 2rem;
            margin: 0;
            font-weight: 700;
        }
        .main-header p {
            color: rgba(255,255,255,0.85);
            font-size: 1rem;
            margin: 0.3rem 0 0 0;
        }

        /* Cards de métrica */
        .metric-card {
            background: linear-gradient(135deg, #1e293b, #334155);
            border: 1px solid rgba(102, 126, 234, 0.3);
            border-radius: 12px;
            padding: 1.2rem;
            text-align: center;
            box-shadow: 0 4px 16px rgba(0,0,0,0.2);
        }
        .metric-card .value {
            font-size: 1.5rem;
            font-weight: 700;
            color: #667eea;
        }
        .metric-card .label {
            font-size: 0.85rem;
            color: #94a3b8;
            margin-top: 0.3rem;
        }

        /* Chat */
        .stChatMessage {
            border-radius: 12px !important;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1e1e3f 0%, #0d1b2a 100%);
        }

        /* Badge de modo */
        .mode-badge {
            display: inline-block;
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .mode-online {
            background: rgba(16, 185, 129, 0.2);
            color: #10b981;
            border: 1px solid rgba(16, 185, 129, 0.3);
        }
        .mode-offline {
            background: rgba(245, 158, 11, 0.2);
            color: #f59e0b;
            border: 1px solid rgba(245, 158, 11, 0.3);
        }

        /* Rodapé */
        .footer {
            text-align: center;
            padding: 1rem;
            color: #64748b;
            font-size: 0.8rem;
            margin-top: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)


def renderizar_sidebar(perfil, resumo):
    """Renderiza a sidebar com informações do cliente."""
    with st.sidebar:
        st.markdown("## 👤 Perfil do Cliente")
        st.markdown(f"**{perfil['nome']}** · {perfil['idade']} anos")
        st.markdown(f"🏢 {perfil['profissao']}")
        st.markdown(f"📊 Perfil: **{perfil['perfil_investidor'].title()}**")

        st.markdown("---")

        # Modo da IA
        api_key = st.text_input(
            "🔑 API Key Google Gemini (opcional)",
            type="password",
            help="Cole sua API key do Google AI Studio. Sem ela, o chat funciona no modo offline com respostas baseadas em regras.",
            key="api_key_input",
        )
        if api_key:
            st.session_state["api_key"] = api_key

        modo = "online" if st.session_state.get("api_key", "") else "offline"
        badge_class = "mode-online" if modo == "online" else "mode-offline"
        modo_texto = "🟢 IA Gemini" if modo == "online" else "🟡 Modo Offline"
        st.markdown(
            f'<span class="mode-badge {badge_class}">{modo_texto}</span>',
            unsafe_allow_html=True,
        )

        if modo == "offline":
            st.caption("Funcionando com motor de regras. Para respostas mais naturais, adicione uma API key gratuita do [Google AI Studio](https://aistudio.google.com/apikey).")

        st.markdown("---")
        st.markdown("## 💰 Resumo Rápido")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("📈 Entradas", f"R${resumo['entradas']:,.2f}")
        with col2:
            st.metric("📉 Saídas", f"R${resumo['saidas']:,.2f}")

        st.metric("💵 Saldo Período", f"R${resumo['saldo']:,.2f}",
                   delta=f"R${resumo['saldo']:,.2f}")

        st.markdown("---")
        st.markdown("## 🎯 Metas")
        for m in perfil["metas"]:
            progresso = m["valor_atual"] / m["valor_necessario"]
            st.markdown(f"**{m['meta']}**")
            st.progress(min(progresso, 1.0), text=f"R${m['valor_atual']:,.2f} / R${m['valor_necessario']:,.2f}")

        st.markdown("---")
        st.markdown("## 📊 Top Gastos")
        for i, (cat, val) in enumerate(list(resumo["gastos_por_categoria"].items())[:5]):
            pct = (val / resumo["saidas"]) * 100
            st.markdown(f"**{cat.title()}** — R${val:,.2f} ({pct:.0f}%)")
            st.progress(min(pct / 100, 1.0))

        st.markdown("---")
        st.markdown(
            '<p class="footer">CaioFinanças v1.0<br>Projeto Final GenAI Bradesco + DIO</p>',
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────
# 🚀 APLICAÇÃO PRINCIPAL
# ─────────────────────────────────────────────

def main():
    configurar_pagina()

    # Carregar dados
    df_transacoes = carregar_transacoes()
    perfil = carregar_perfil()
    produtos = carregar_produtos()
    resumo = calcular_resumo_financeiro(df_transacoes)

    # Sidebar
    renderizar_sidebar(perfil, resumo)

    # Header principal
    st.markdown("""
    <div class="main-header">
        <h1>💰 CaioFinanças</h1>
        <p>Seu agente financeiro inteligente com IA Generativa</p>
    </div>
    """, unsafe_allow_html=True)

    # Cards de métricas
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">R${perfil['patrimonio_total']:,.2f}</div>
            <div class="label">Patrimônio Total</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">R${perfil['reserva_emergencia_atual']:,.2f}</div>
            <div class="label">Reserva Emergência</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">R${resumo['media_mensal_gastos']:,.2f}</div>
            <div class="label">Gasto Médio/Mês</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        pct_economia = ((resumo["entradas"] - resumo["saidas"]) / resumo["entradas"]) * 100
        st.markdown(f"""
        <div class="metric-card">
            <div class="value">{pct_economia:.0f}%</div>
            <div class="label">Taxa de Economia</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")

    # ── Inicializar chat
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    f"Olá, {perfil['nome'].split()[0]}! 👋\n\n"
                    f"Sou o **CaioFinanças**, seu assistente financeiro pessoal.\n\n"
                    f"Posso te ajudar a **analisar gastos**, **acompanhar metas**, "
                    f"**recomendar investimentos** e muito mais — tudo baseado nos seus dados reais.\n\n"
                    f"Como posso te ajudar hoje? 😊"
                ),
            }
        ]

    # ── Histórico do chat
    for message in st.session_state.messages:
        avatar = "💰" if message["role"] == "assistant" else "👤"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    # ── Input do usuário
    if prompt := st.chat_input("Digite sua pergunta financeira..."):
        # Adicionar mensagem do usuário
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        # Gerar resposta
        with st.chat_message("assistant", avatar="💰"):
            with st.spinner("Analisando seus dados... 💭"):
                # Montar contexto
                contexto = formatar_contexto_para_llm(perfil, resumo, produtos, df_transacoes)

                # Tentar LLM primeiro
                resposta = obter_resposta_llm(
                    prompt, contexto, st.session_state.messages
                )

                # Se não tem LLM, usar fallback
                if resposta is None:
                    resposta = resposta_fallback(
                        prompt, perfil, resumo, produtos, df_transacoes
                    )

            st.markdown(resposta)

        # Salvar resposta
        st.session_state.messages.append({"role": "assistant", "content": resposta})


if __name__ == "__main__":
    main()
