import streamlit as st
import google.generativeai as genai
from PIL import Image
import json

st.set_page_config(page_title="Lector de Remisiones y Facturas", page_icon="📋")
st.title("📋 Lector Automático de Remisiones")

api_key = st.sidebar.text_input("Ingresa tu Gemini API Key:", type="password")

if api_key:
    genai.configure(api_key=api_key)

uploaded_file = st.file_uploader("Sube la foto de la factura / remisión", type=["jpg", "png", "jpeg"])

if uploaded_file and api_key:
    image = Image.open(uploaded_file)
    st.image(image, caption="Imagen cargada", use_column_width=True)
    
    if st.button("🚀 Procesar Factura"):
        with st.spinner("Leyendo factura e identificando productos..."):
            prompt = """
            Analiza la imagen de esta nota de remisión/factura y extrae los siguientes datos en formato JSON estricto:
            {
                "conductor": "Nombre del conductor",
                "placa": "Número de placa y marca del vehículo",
                "licencia_ci": "Cédula / Licencia si figura en el documento",
                "hora_fecha": "Fecha y hora de emisión",
                "nota_remision": "Número de remisión y folio",
                "destino": "Dirección o zona de destino",
                "productos": [
                    {
                        "codigo": "Código",
                        "tipo_y_medida": "Ej. Maxiplaca 2.40m, Flexiteja 2.44m, etc.",
                        "descripcion": "Descripción completa",
                        "unidades": "Cantidad de unidades/piezas",
                        "peso": "Peso en KG"
                    }
                ],
                "peso_total": "Peso total en KG"
            }
            Si algún dato no figura en la foto, coloca 'No especificado'.
            """
            
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content([prompt, image])
            
            clean_json = response.text.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_json)
            
            st.success("✅ ¡Procesado con éxito!")
            
            st.subheader("📍 Datos del Envío")
            st.write(f"**Conductor:** {data.get('conductor')}")
            st.write(f"**Placa:** {data.get('placa')}")
            st.write(f"**C.I. / Licencia:** {data.get('licencia_ci')}")
            st.write(f"**Fecha/Hora:** {data.get('hora_fecha')}")
            st.write(f"**Nota de Remisión:** {data.get('nota_remision')}")
            st.write(f"**Destino:** {data.get('destino')}")
            
            st.subheader("📦 Productos")
            for prod in data.get("productos", []):
                st.write(f"• **{prod.get('tipo_y_medida')}** | Cant: {prod.get('unidades')} PZA | Peso: {prod.get('peso')} KG | Cód: {prod.get('codigo')}")
                
            st.write(f"**⚖️ Peso Total:** {data.get('peso_total')} KG")
            
            texto_wa = f"""📋 *REGISTRO DE DESPACHO*

📍 *DATOS DEL ENVÍO*
• *Conductor:* {data.get('conductor')}
• *Placa:* {data.get('placa')}
• *C.I. / Licencia:* {data.get('licencia_ci')}
• *Fecha/Hora:* {data.get('hora_fecha')}
• *N° Remisión:* {data.get('nota_remision')}
• *Destino:* {data.get('destino')}

📦 *PRODUCTOS*
"""
            for prod in data.get("productos", []):
                texto_wa += f"• {prod.get('tipo_y_medida')} - {prod.get('unidades')} PZA - {prod.get('peso')} KG\n"
                
            texto_wa += f"\n⚖️ *PESO TOTAL:* {data.get('peso_total')} KG"
            
            st.subheader("💬 Texto Listo para WhatsApp")
            st.code(texto_wa, language="text")
      
