import streamlit as st
import fitz
import re
import openai

# buat integrasi langsung ke AI tapi masih error -faqih
client = openai.OpenAI(
    api_key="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"
)  

def split_sentences(text):
    return re.split(r'(?<=[.!?]) +', text)

def kywrd(doc, keyword):
    keyword = keyword.lower()
    hasil = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        teks = page.get_text()
        kalimat = split_sentences(teks)
        for kal in kalimat:
            if keyword in kal.lower():
                hasil.append({
                    "halaman": page_num + 1,
                    "kalimat": kal.strip()
                })
    return hasil

st.set_page_config(page_title="Tes Project PDF", layout="centered")
st.title("📄 PDF Search & GPT Chatbot")

uploaded_file = st.file_uploader("Upload File Disini", type=["pdf"])

if uploaded_file:
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    st.success(f"File berhasil dimuat! Total halaman: {len(doc)}")

    keyword = st.text_input("🔍 Masukkan keyword yang ingin dicari di PDF:")

    if keyword:
        hasil = kywrd(doc, keyword)

        st.markdown(f"### Hasil pencarian untuk: `{keyword}`")
        if hasil:
            st.info(f"✅ Terdapat {len(hasil)} hasil dari kata kunci: `{keyword}`")

            for i, item in enumerate(hasil):
                st.markdown(f"📄 **Halaman {item['halaman']}**")
                st.write(f"🔸 {item['kalimat']}")

                with st.expander("Tanya ke GPT tentang kalimat ini"):
                    user_question = st.text_input(f"Pertanyaan ke GPT (#{i+1}):", key=f"q{i}")
                    if user_question:
                        prompt = f"Ada kalimat ini di dokumen: \"{item['kalimat']}\"\n\nPertanyaanku: {user_question}"
                        with st.spinner("GPT sedang menjawab..."):
                            try:
                                response = client.chat.completions.create(
                                    model="gpt-3.5-turbo",
                                    messages=[{"role": "user", "content": prompt}]
                                )
                                jawaban = response.choices[0].message.content
                                st.success(jawaban)
                            except Exception as e:
                                st.error(f"Terjadi error saat akses GPT: {e}")
        else:
            st.warning("⚠️ Keyword tidak ditemukan di file PDF.")
