import streamlit as st
from scraper import scrape_dashboard
import openai, os

# Configurar API de GPT desde secrets
openai.api_key = st.secrets["openai"]["api_key"]

st.set_page_config(page_title="PBI Scraper + GPT", layout="wide")
st.title("📊 PBI Scraper + GPT Reporter")

url = st.text_input("🔗 Ingresa el link público del dashboard de Power BI")

if st.button("Analizar"):
    if not url:
        st.error("Debes ingresar un link válido.")
    else:
        st.info("Ejecutando scraping del dashboard...")
        results = scrape_dashboard(url)

        st.success("Scraping finalizado ✅")
        for page in results["pages"]:
            st.subheader(f"📄 {page['title']}")
            st.write("KPIs detectados:", page.get("numbers", []))
            if "screenshot" in page:
                st.image(page["screenshot"], caption=page["title"], use_column_width=True)

        # Preparar prompt para GPT
        context_text = ""
        for page in results["pages"]:
            context_text += f"\n### {page['title']}\n"
            context_text += f"Texto:\n{page['text']}\n"
            context_text += f"KPIs detectados: {page['numbers']}\n"

        st.info("Generando informe ejecutivo con GPT...")
        completion = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Eres un analista de negocio experto en generar informes ejecutivos."},
                {"role": "user", "content": f"Genera un informe ejecutivo con hallazgos clave, tendencias y conclusiones, basado en el siguiente dashboard:\n{context_text}"}
            ],
            max_tokens=800
        )

        st.subheader("📝 Informe ejecutivo")
        st.write(completion.choices[0].message["content"])
