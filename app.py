import streamlit as st
import os
import time
import json
from pathlib import Path
from ocr.pipeline import run_ocr
from ocr.nlp import analyze_text_content  # Upewnij się, że masz tam funkcję z poprzedniego kroku
from ocr.llm import explain_text_with_gemma

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:26b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")

# Konfiguracja strony
st.set_page_config(page_title="OCR AI Pipeline", layout="wide")


# Funkcja do przewijania strony (kotwice JS)
def scroll_to(id):
    st.components.v1.html(
        f"""<script>
            var element = window.parent.document.getElementById('{id}');
            if (element) {{ element.scrollIntoView({{behavior: 'smooth'}}); }}
        </script>""", height=0
    )


# --- SIDEBAR (STATUS KROKÓW) ---
with st.sidebar:
    st.title("Status Projektu")

    s1_icon = "🟢" if "files_ready" in st.session_state else "⚪"
    s2_icon = "🟢" if "ocr_done" in st.session_state else ("🔵" if "processing" in st.session_state else "⚪")
    s3_icon = "🟢" if "ocr_done" in st.session_state else "⚪"

    st.markdown(f"{s1_icon} **Krok 1:** Wczytywanie")
    st.markdown(f"{s2_icon} **Krok 2:** Analiza obrazu OCR")
    st.markdown(f"{s3_icon} **Krok 3:** Wynik tekst i metadane")

    st.markdown("---")
    if st.button("Resetuj całkowicie", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# --- INTERFEJS GŁÓWNY ---
st.title("OCR Pipeline Explorer")

# KROK 1: Wczytywanie
st.markdown('<div id="step1"></div>', unsafe_allow_html=True)
st.subheader("Krok 1: Wczytywanie danych")

col_up, col_ps = st.columns([2, 1])
with col_up:
    uploaded_files = st.file_uploader(
        "Wgraj zdjęcia (jedno lub wiele)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

# Budowanie listy zadań
current_tasks = []
if uploaded_files:
    current_tasks = uploaded_files

if current_tasks:
    current_id = "-".join([getattr(f, 'name', 'pasted') for f in current_tasks])
    if "last_id" not in st.session_state or st.session_state.last_id != current_id:
        keys_to_clear = ["files_ready", "ocr_done", "ocr_result", "processing", "current_idx"]
        for key in keys_to_clear:
            if key in st.session_state: del st.session_state[key]
        st.session_state.last_id = current_id
        st.session_state.files_ready = True
        st.rerun()

    st.write(f"📂 Przygotowano do analizy: **{len(current_tasks)}** plików.")
    st.markdown("---")

    # KROK 2: Analiza OCR
    st.markdown('<div id="step2"></div>', unsafe_allow_html=True)
    st.subheader("Krok 2: Analiza obrazu OCR")

    if "ocr_done" not in st.session_state:
        if st.button("Uruchom silnik OCR", use_container_width=True):
            st.session_state.processing = True
            all_results = []

            with st.status("Przetwarzanie...", expanded=True) as status:
                for file in current_tasks:
                    fname = getattr(file, 'name', f"pasted_{int(time.time())}.png")
                    st.write(f"Analizuję: {fname}...")

                    temp_path = fname
                    with open(temp_path, "wb") as f:
                        f.write(file.getbuffer() if hasattr(file, 'getbuffer') else file.read())

                    # 1. OCR
                    res = run_ocr(temp_path, "data/output")

                    # 2. NLP (Automatyczne metryki)
                    file_stem = Path(fname).stem
                    txt_p = os.path.join("data/output", f"{file_stem}.txt")
                    if os.path.exists(txt_p):
                        with open(txt_p, "r", encoding="utf-8") as tf:
                            ocr_text = tf.read()

                        res["analysis"] = analyze_text_content(ocr_text)

                        st.write("Wysyłam tekst OCR do Gemma...")
                        res["gemma_comment"] = explain_text_with_gemma(
                            ocr_text,
                            model=OLLAMA_MODEL,
                            ollama_url=OLLAMA_URL
                        )

                    all_results.append(res)
                    if os.path.exists(temp_path): os.remove(temp_path)

                status.update(label="Zakończono analizę!", state="complete")

            st.session_state.ocr_result = all_results
            st.session_state.ocr_done = True
            st.rerun()
    else:
        st.success("✅ Wszystkie obrazy zostały przetworzone.")
        st.markdown("---")

        # KROK 3: Wyniki
        st.markdown('<div id="step3"></div>', unsafe_allow_html=True)
        st.subheader("Krok 3: Wynik tekst i metadane")

        results = st.session_state.ocr_result
        total = len(results)
        if "current_idx" not in st.session_state: st.session_state.current_idx = 0

        # Nawigacja
        c_prev, c_info, c_next = st.columns([1, 2, 1])
        with c_prev:
            if st.button("⬅️ Poprzedni", disabled=(st.session_state.current_idx == 0), use_container_width=True):
                st.session_state.current_idx -= 1
                st.rerun()
        with c_info:
            st.markdown(f"<h4 style='text-align: center;'>Plik {st.session_state.current_idx + 1} z {total}</h4>",
                        unsafe_allow_html=True)
        with c_next:
            if st.button("Następny ➡️", disabled=(st.session_state.current_idx == total - 1), use_container_width=True):
                st.session_state.current_idx += 1
                st.rerun()

        # WYŚWIETLANIE
        curr = results[st.session_state.current_idx]
        fname = curr.get('filename', 'Pasted Image')
        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.write(f"**Tekst odczytany z:** `{fname}`")
            file_stem = Path(fname).stem
            txt_path = os.path.join("data/output", f"{file_stem}.txt")

            if os.path.exists(txt_path):
                with open(txt_path, "r", encoding="utf-8") as f:
                    content = f.read()
                st.text_area("Wynik OCR", content, height=300, key=f"txt_{st.session_state.current_idx}",
                             label_visibility="collapsed")

                # Metryki NLP
                stats = curr.get("analysis", {})
                m1, m2, m3 = st.columns(3)
                m1.metric("Słowa", stats.get("word_count", 0))
                m2.metric("Sentyment", stats.get("sentiment", "N/A"))
                m3.metric("Score", stats.get("score", 0))

                gemma_result = curr.get("gemma_comment", {})

                st.markdown("---")
                st.write("#### Komentarz Gemma")

                if gemma_result.get("success"):
                    st.info(gemma_result.get("comment", "Brak komentarza."))
                else:
                    st.warning(gemma_result.get("comment", "Gemma nie zwróciła odpowiedzi."))
                    if gemma_result.get("error"):
                        st.caption(gemma_result.get("error"))

                # --- TWOJA OCENA (Skala 0-5) ---
                st.markdown("---")
                st.write("#### 📝 Twoja weryfikacja")

                # Inicjalizacja kluczy z domyślnym zerem
                if 'user_feedback' not in curr:
                    curr['user_feedback'] = {"ocr_quality": 0, "nlp_accuracy": 0, "comment": ""}

                f1, f2 = st.columns(2)

                # Suwaki w skali 0-5
                curr['user_feedback']['ocr_quality'] = f1.slider(
                    "Jakość OCR", 0, 5, curr['user_feedback']['ocr_quality'],
                    key=f"q_{st.session_state.current_idx}"
                )

                curr['user_feedback']['nlp_accuracy'] = f2.slider(
                    "Jakość Emocji", 0, 5, curr['user_feedback']['nlp_accuracy'],
                    key=f"n_{st.session_state.current_idx}"
                )

                curr['user_feedback']['comment'] = st.text_input(
                    "Uwagi:",
                    curr['user_feedback']['comment'],
                    key=f"c_{st.session_state.current_idx}",
                    placeholder="Komentarz"
                )

                if st.button("💾 Zapisz ocenę do JSON", use_container_width=True,
                             key=f"save_{st.session_state.current_idx}"):
                    # Trwały zapis do folderu data/output
                    json_path = os.path.join("data/output", f"{file_stem}.json")
                    with open(json_path, 'w', encoding='utf-8') as jf:
                        json.dump(curr, jf, indent=4, ensure_ascii=False)
                    st.success(f"Oceny zapisane w pliku: {file_stem}.json")

            st.write("**Metadane JSON:**")
            st.json(curr)

        with col_right:
            st.write("**Oryginalny obraz:**")
            if uploaded_files:
                st.image(uploaded_files[st.session_state.current_idx], use_container_width=True)
            elif pasted_data:
                st.image(pasted_data, use_container_width=True)
else:
    st.info("Wgraj obrazy, aby rozpocząć proces.")