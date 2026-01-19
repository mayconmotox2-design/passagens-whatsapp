import streamlit as st
import random
from datetime import datetime, timedelta
import time
import json

# Configuração da página
st.set_page_config(page_title="Monitor de Ofertas - WhatsApp", page_icon="✈️", layout="centered")

# CSS customizado
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        background-color: #25D366;
        color: white;
        border-radius: 8px;
        padding: 12px;
        font-weight: bold;
        font-size: 16px;
    }
    .stButton>button:hover {
        background-color: #1eaf57;
    }
    .oferta-card {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #25D366;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# --- Funções de Lógica ---

def buscar_passagens_mock(destino, tipo_viagem, origem_codigo):
    """
    SUBSTITUA ESTA FUNÇÃO pela integração real com RapidAPI Skyscanner:
    
    Exemplo:
    url = "https://skyscanner-api.p.rapidapi.com/v3/flights/live/search/create"
    headers = {
        "X-RapidAPI-Key": "SUA_CHAVE_AQUI",
        "X-RapidAPI-Host": "skyscanner-api.p.rapidapi.com"
    }
    payload = {
        "query": {
            "market": "BR",
            "locale": "pt-BR",
            "currency": "BRL",
            "adults": 1,
            "cabinClass": "economy",
            "originPlace": origem_codigo,
            "destinationPlace": destino_codigo
        }
    }
    """
    # Simulação de preços realistas
    if destino in ["Lisboa", "Porto", "Faro"]:
        preco = random.randint(1800, 3500)
    else:
        preco = random.randint(280, 900)
        
    data_ida = datetime.now() + timedelta(days=random.randint(20, 90))
    
    passagem = {
        "origem": origem_codigo,
        "destino": destino,
        "preco": preco,
        "data_ida": data_ida.strftime("%d/%m/%Y"),
        "tipo": tipo_viagem,
        "companhia": random.choice(["LATAM", "Gol", "Azul", "TAP", "Air France", "Iberia"])
    }
    
    if tipo_viagem == "Ida e Volta":
        passagem["data_volta"] = (data_ida + timedelta(days=random.randint(5, 15))).strftime("%d/%m/%Y")
    
    return passagem

def formatar_texto_whatsapp(passagem, numero_oferta):
    """Gera texto otimizado para WhatsApp com formatação rica"""
    
    # Define bandeira e categoria
    if passagem["destino"] in ["Lisboa", "Porto", "Faro"]:
        bandeira = "🇵🇹"
        categoria = "EUROPA"
    else:
        bandeira = "🇧🇷"
        categoria = "BRASIL"

    texto = f"""✈️ *OFERTA #{numero_oferta} - {categoria}* {bandeira}

🎯 *{passagem["destino"].upper()}*
💰 *R$ {passagem["preco"]},00*

📅 Ida: {passagem["data_ida"]}"""

    if "data_volta" in passagem:
        texto += f"\n📅 Volta: {passagem['data_volta']}"

    texto += f"""
🛫 Saída: {passagem["origem"]}
✈️ Cia: {passagem["companhia"]}
🎫 {passagem["tipo"]}

⚡ *VAGAS LIMITADAS!*

📲 Maycon Passagens - Seu próximo destino está aqui!

#Passagens #Viagem #{passagem["destino"].replace(" ", "")} #Promoção #ViajarBarato"""
    
    return texto

def gerar_resumo_ofertas(lista_ofertas):
    """Gera um texto resumo com todas as ofertas para envio único"""
    texto_completo = """🌟 *OFERTAS DO DIA - MAYCON PASSAGENS* 🌟

📢 Separamos as MELHORES tarifas de hoje!

━━━━━━━━━━━━━━━

"""
    
    nacionais = [o for o in lista_ofertas if o["destino"] not in ["Lisboa", "Porto", "Faro"]]
    internacionais = [o for o in lista_ofertas if o["destino"] in ["Lisboa", "Porto", "Faro"]]
    
    if nacionais:
        texto_completo += "🇧🇷 *DESTINOS NACIONAIS:*\n\n"
        for i, oferta in enumerate(nacionais, 1):
            texto_completo += f"{i}. *{oferta['destino']}* - R$ {oferta['preco']}\n"
            texto_completo += f"   {oferta['data_ida']} | {oferta['tipo']}\n\n"
    
    if internacionais:
        texto_completo += "\n🇵🇹 *PORTUGAL:*\n\n"
        for i, oferta in enumerate(internacionais, 1):
            texto_completo += f"{i}. *{oferta['destino']}* - R$ {oferta['preco']}\n"
            texto_completo += f"   {oferta['data_ida']} | {oferta['tipo']}\n\n"
    
    texto_completo += """━━━━━━━━━━━━━━━

⚠️ Tarifas sujeitas a disponibilidade!

📲 *Maycon Passagens*
_Levando você mais longe_

#Ofertas #Viagem #Promoção"""
    
    return texto_completo

# --- Interface Principal ---

st.title("📲 Gerador de Ofertas WhatsApp")
st.caption("Sistema automatizado para gerar conteúdo promocional diário")

# Sidebar com configurações
with st.sidebar:
    st.header("⚙️ Configuração")
    
    origem = st.selectbox(
        "Aeroporto de Origem",
        ["GRU - São Paulo", "GIG - Rio de Janeiro", "REC - Recife", "BSB - Brasília", "CGH - Congonhas"]
    )
    origem_codigo = origem.split(" - ")[0]
    
    st.divider()
    
    st.markdown("**🎯 Meta Diária:**")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Nacional", "7", "🇧🇷")
    with col2:
        st.metric("Portugal", "3", "🇵🇹")
    
    st.divider()
    
    # Opção de formato de saída
    formato_saida = st.radio(
        "Formato de Saída:",
        ["Individual (10 mensagens)", "Resumo (1 mensagem)"],
        help="Individual: 10 ofertas separadas | Resumo: Lista completa em 1 mensagem"
    )

# Botão principal de ação
if st.button("🚀 GERAR OFERTAS DO DIA", use_container_width=True):
    
    destinos_br = [
        "Rio de Janeiro", "Salvador", "Fortaleza", "Maceió", "Natal", 
        "Florianópolis", "Gramado", "Foz do Iguaçu", "Porto Seguro", "Recife"
    ]
    destinos_pt = ["Lisboa", "Porto", "Faro"]
    
    lista_ofertas = []
    
    # Barra de progresso com status
    with st.status("🔍 Buscando as melhores tarifas...", expanded=True) as status:
        
        # 1. Busca Nacional (7 ofertas)
        st.write("🇧🇷 Varrendo destinos nacionais...")
        progress_bar = st.progress(0)
        
        for idx in range(7):
            destino = random.choice(destinos_br)
            tipo = "Apenas Ida" if random.random() < 0.7 else "Ida e Volta"
            oferta = buscar_passagens_mock(destino, tipo, origem_codigo)
            lista_ofertas.append(oferta)
            progress_bar.progress((idx + 1) / 10)
            time.sleep(0.15)
            
        # 2. Busca Internacional (3 ofertas)
        st.write("🇵🇹 Buscando trechos para Portugal...")
        
        for idx in range(3):
            destino = random.choice(destinos_pt)
            tipo = "Ida e Volta"
            oferta = buscar_passagens_mock(destino, tipo, origem_codigo)
            lista_ofertas.append(oferta)
            progress_bar.progress((7 + idx + 1) / 10)
            time.sleep(0.15)
            
        status.update(label="✅ 10 Ofertas Geradas com Sucesso!", state="complete", expanded=False)

    # Exibição dos Resultados
    st.success(f"🎉 {len(lista_ofertas)} ofertas prontas para publicação!")
    
    # Estatísticas rápidas
    col1, col2, col3 = st.columns(3)
    with col1:
        preco_min = min(o["preco"] for o in lista_ofertas)
        st.metric("Menor Preço", f"R$ {preco_min}")
    with col2:
        preco_max = max(o["preco"] for o in lista_ofertas)
        st.metric("Maior Preço", f"R$ {preco_max}")
    with col3:
        preco_medio = sum(o["preco"] for o in lista_ofertas) / len(lista_ofertas)
        st.metric("Preço Médio", f"R$ {preco_medio:.0f}")
    
    st.divider()
    
    # Formato Individual
    if formato_saida == "Individual (10 mensagens)":
        st.subheader("📋 Ofertas Individuais")
        st.caption("Copie cada oferta clicando no ícone no canto superior direito de cada bloco")
        
        for i, oferta in enumerate(lista_ofertas, 1):
            with st.container():
                # Badge de categoria
                categoria = "🇵🇹 PORTUGAL" if oferta["destino"] in ["Lisboa", "Porto", "Faro"] else "🇧🇷 BRASIL"
                st.markdown(f"**Oferta #{i}** | {categoria} | {oferta['destino']} | R$ {oferta['preco']}")
                
                # Texto formatado para WhatsApp
                texto_zap = formatar_texto_whatsapp(oferta, i)
                st.code(texto_zap, language="markdown")
                st.divider()
    
    # Formato Resumo
    else:
        st.subheader("📋 Resumo Completo (1 Mensagem)")
        st.caption("Copie o resumo de todas as ofertas de uma vez")
        
        texto_resumo = gerar_resumo_ofertas(lista_ofertas)
        st.code(texto_resumo, language="markdown")
    
    # Botão de download JSON (útil para histórico)
    st.divider()
    
    dados_json = json.dumps(lista_ofertas, ensure_ascii=False, indent=2)
    st.download_button(
        label="💾 Baixar Dados (JSON)",
        data=dados_json,
        file_name=f"ofertas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

else:
    # Tela inicial com instruções
    st.info("👆 **Clique no botão verde para gerar as ofertas do dia**")
    
    with st.expander("📖 Como Usar"):
        st.markdown("""
        ### 🎯 Passo a Passo:
        
        1. **Configure** o aeroporto de origem na barra lateral
        2. **Escolha** o formato de saída (individual ou resumo)
        3. **Clique** em "GERAR OFERTAS DO DIA"
        4. **Copie** os textos usando o botão de copiar nos blocos
        5. **Cole** diretamente no WhatsApp Web/Desktop
        
        ### 🤖 Automação Diária:
        
        Para executar automaticamente todo dia:
        
        **Windows (Task Scheduler):**
```
        Programa: python.exe
        Argumentos: -m streamlit run app.py
        Gatilho: Diariamente às 08:00
```
        
        **Linux/Mac (Cron):**
```bash
        0 8 * * * cd /seu/projeto && python3 -m streamlit run app.py
```
        
        ### 🔌 Integração com API Real:
        
        Substitua a função `buscar_passagens_mock()` pela chamada real ao:
        - **RapidAPI Skyscanner**
        - **Amadeus API**
        - **Kiwi.com API**
        
        ### 📦 Bibliotecas:
```
        streamlit==1.31.0
```
        """)
    
    with st.expander("🎨 Recursos do Sistema"):
        st.markdown("""
        ✅ Geração automática de 10 ofertas (7 BR + 3 PT)  
        ✅ Formatação otimizada para WhatsApp  
        ✅ Botão de copiar nativo (st.code)  
        ✅ Modo individual ou resumo  
        ✅ Estatísticas de preços  
        ✅ Download de dados em JSON  
        ✅ Visual limpo e profissional  
        """)

# Rodapé
st.divider()
st.caption("💼 Maycon Passagens © 2026 | Sistema de Geração Automática de Ofertas")
```

---

## 📄 **Arquivo 2: `requirements.txt`**
```
streamlit==1.31.0
