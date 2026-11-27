import streamlit as st
from huggingface_hub import InferenceClient
from PIL import Image
import base64
import io

st.set_page_config(page_title="AI Визажист", page_icon="💄", layout="wide")
st.title("💄 AI-Визажист: Подбор идеального макияжа")

# ВСТАВЬ СЮДА ТОКЕН ОТ HUGGING FACE
HF_TOKEN = st.secrets["HF_TOKEN"]

if not HF_TOKEN or HF_TOKEN == "ВСТАВЬ_СЮДА_СВОЙ_HF_TOKEN":
    st.error("⚠️ Ошибка: Вставь токен от Hugging Face в код.")
    st.stop()

client = InferenceClient(token=HF_TOKEN)

col1, col2 = st.columns(2)

with col1:
    st.subheader("📸 Ваше фото")
    uploaded_file = st.camera_input("Сделайте снимок")
    if not uploaded_file:
        uploaded_file = st.file_uploader("...или загрузите фото", type=["jpg", "png", "jpeg"])

with col2:
    st.subheader("🧴 Ваш тип кожи")
    skin_type = st.selectbox("Выберите тип кожи:", 
        ("Сухая", "Нормальная", "Жирная", "Комбинированная", "Проблемная"))
    occasion = st.text_input("Для какого случая макияж?", "На каждый день")

if st.button("🪄 Подобрать макияж", type="primary", use_container_width=True):
    if uploaded_file is not None:
        with st.spinner("🔍 ИИ анализирует внешность..."):
            image = Image.open(uploaded_file)
            
            buffered = io.BytesIO()
            image.save(buffered, format="JPEG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
            
            prompt = f"""Ты — профессиональный визажист. Проанализируй внешность девушки на фото.

1. ОПРЕДЕЛИ ВНЕШНОСТЬ: форма лица, цвет глаз и волос, оттенок кожи (тёплый/холодный).

2. ПОДБЕРИ МАКИЯЖ с учётом типа кожи "{skin_type}" и случая "{occasion}". 
   Опиши технику нанесения теней, форму бровей, оттенок помады и румян.

3. РЕКОМЕНДАЦИИ ПО ПРОДУКТАМ: учитывая тип кожи "{skin_type}", подскажи, 
   какие по текстуре продукты купить (праймер, тон, румяна, пудра, спрей), 
   чтобы макияж держался идеально. Дай советы по уходу перед макияжем.

Отвечай структурировано, с эмодзи и заголовками. На русском языке."""

            response = client.chat.completions.create(
                model="meta-llama/Llama-3.2-11B-Vision-Instruct",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}}
                    ]
                }],
                max_tokens=2048
            )
            
            st.success("✅ Анализ завершён!")
            st.markdown("### 🎨 Ваш персональный образ:")
            st.write(response.choices[0].message.content)
    else:
        st.warning("Пожалуйста, загрузите или сделайте фото!")
