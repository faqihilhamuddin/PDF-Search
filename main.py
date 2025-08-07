import streamlit as st
import fitz  
import re
from PIL import Image
import openai

#blom bisa, gada duit hehe
client = openai.OpenAI(
    api_key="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"
)

st.set_page_config(page_title="boost", layout="centered")
st.title("SEARCH ASSISTANT")

def split_sentences(text):
    return re.split(r'(?<=[.!?]) +', text)

def highlight(text, keyword):
    pattern = re.compile(re.escape(keyword), re.IGNORECASE)
    return pattern.sub(f':orange[{keyword}]', text)

def cari(doc, keyword, start_page, end_page):
    keyword = keyword.lower()
    hasil = []
    for page_num in range(start_page - 1, end_page):
        if page_num < 0 or page_num >= len(doc):
            continue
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

def gambar(doc, nohal):
    page = doc[nohal]
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    return img

uploaded_file = st.file_uploader("Upload file PDF", type=["pdf"])

if uploaded_file:
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    total_pages = len(doc)
    st.success(f"Berhasil upload, Total halaman: {total_pages}")

    st.markdown("### 🔍 Pencarian berdasarkan keyword")
    keyword = st.text_input("Masukkan keyword yang ingin dicari:")

    col1, col2 = st.columns(2)
    with col1:
        start_page = st.number_input("Halaman mulai", min_value=1, max_value=total_pages, value=1)
    with col2:
        end_page = st.number_input("Halaman akhir", min_value=1, max_value=total_pages, value=total_pages)

    if keyword:
        hasil = cari(doc, keyword, start_page, end_page)
        st.markdown(f"### Hasil pencarian untuk: *{keyword}*")
        if hasil:
            st.info(f"Ditemukan {len(hasil)} hasil dalam halaman {start_page}–{end_page}")
            for i, item in enumerate(hasil):
                st.markdown(f"📄 Halaman {item['halaman']}")
                st.markdown(highlight(item['kalimat'], keyword))

                if st.checkbox(f"Lihat halaman lengkap (halaman {item['halaman']})", key=f"img{i}"):
                    img = gambar(doc, item['halaman'] - 1)
                    st.image(img, caption=f"Halaman {item['halaman']}", use_container_width=True)

                with st.expander("Tanyakan pada AI!!"):
                    user_question = st.text_input(f"Pertanyaan ke AI (#{i+1}):", key=f"q{i}")
                    if user_question:
                        prompt = f"Ada kalimat ini di dokumen: \"{item['kalimat']}\"\n\nPertanyaanku: {user_question}"
                        with st.spinner("Sedang dijawab..."):
                            try:
                                response = client.chat.completions.create(
                                    model="gpt-3.5-turbo",
                                    messages=[{"role": "user", "content": prompt}]
                                )
                                jawaban = response.choices[0].message.content
                                st.success(jawaban)
                            except Exception as e:
                                st.error(f"Error untuk akses GPT: {type(e).__name__} - {e}")
        else:
            st.warning("Keyword tidak ditemukan dalam halaman yang dipilih.")

    st.markdown("---")
    st.markdown("### Pencarian Berdasarkan Halaman")

    col3, col4 = st.columns(2)
    with col3:
        view_start = st.number_input("Halaman mulai (lihat)", min_value=1, max_value=total_pages, value=1, key="view_start")
    with col4:
        view_end = st.number_input("Halaman akhir (lihat)", min_value=1, max_value=total_pages, value=1, key="view_end")

    if st.button("Tampilkan halaman-halaman"):
        for page_num in range(view_start, view_end + 1):
            if 1 <= page_num <= total_pages:
                st.markdown(f"#### Halaman {page_num}")
                img = gambar(doc, page_num - 1)
                st.image(img, caption=f"Halaman {page_num}", use_container_width=True)
