"""Ayrı Zeta Sohbet / Araştırma görünümü."""
from __future__ import annotations

import streamlit as st

from zeta_context import build_session_context, should_attach_context
from zeta_research import search_sources, should_research
from zeta_chat_service import stream_anthropic_reply

STARTERS = [
    "Zeta ve Spektral Nabız platformunu tanıt.",
    "Günlük yaşam, uyku ve odak için güvenli öneriler ver.",
    "Son EKG analizimi mevcut ölçüm özetine göre değerlendir.",
]


def _render_sources(sources: list[dict]) -> None:
    if not sources:
        return
    with st.expander(f"Kaynaklar · {len(sources)} bağlantı", expanded=False):
        for i, source in enumerate(sources, 1):
            title = source.get("title") or f"Kaynak {i}"
            url = source.get("url") or ""
            snippet = source.get("snippet") or ""
            if url:
                st.markdown(f"**[{i}] [{title}]({url})**")
            else:
                st.markdown(f"**[{i}] {title}**")
            if snippet:
                st.caption(snippet)


def _answer(prompt: str) -> None:
    history = st.session_state.setdefault("zeta_chat_messages", [])
    history.append({"role": "user", "content": prompt})
    del history[:-24]
    context = build_session_context(st.session_state)  # Her yanıtta aktif analiz özeti modele bağlam olarak verilir.
    research_required = should_research(prompt)
    sources: list[dict] = []
    research_note = "Bu soru için canlı araştırma gerekli görülmedi."

    with st.chat_message("assistant", avatar="✦"):
        status = st.status("Zeta soruyu değerlendiriyor…", expanded=False)
        with status:
            if research_required:
                st.write("Kaynaklar inceleniyor…")
                sources, research_note = search_sources(prompt)
                st.write(research_note)
            else:
                st.write(research_note)
            st.write("Aktif EKG oturumu ve proje bağlamı kontrol ediliyor…")
        status.update(label="Zeta yanıt hazırlıyor…", state="running", expanded=False)
        answer = st.write_stream(stream_anthropic_reply(history, context=context, sources=sources))
        status.update(label="Zeta yanıtı hazır", state="complete", expanded=False)
        _render_sources(sources)
        with st.expander("Yanıtı kopyala", expanded=False):
            st.code(answer, language="markdown")

    history.append({"role": "assistant", "content": answer, "sources": sources})
    del history[:-24]


def render() -> None:
    st.markdown('<div class="zeta-chat-heading"><span class="zeta-chat-kicker">ZETA INTELLIGENCE INTERFACE</span><h2>Zeta Sohbet & Araştırma</h2><p>Proje bilgisi, analiz bağlamı ve gerektiğinde otomatik kaynak araştırması tek bir sohbet alanında.</p></div>', unsafe_allow_html=True)

    controls = st.columns([1, 5])
    with controls[0]:
        if st.button("Sohbeti temizle", key="zeta_clear_chat", use_container_width=True):
            st.session_state.zeta_chat_messages = []
            st.rerun()
    with controls[1]:
        st.caption("Otomatik araştırma etkin: güncellik, bilimsel doğrulama veya teknik kaynak gerektiğinde Zeta kendisi arama kararı verir. Manuel araştırma anahtarı bulunmaz.")

    history = st.session_state.setdefault("zeta_chat_messages", [])
    for message in history:
        with st.chat_message(message["role"], avatar="◈" if message["role"] == "user" else "✦"):
            st.markdown(message.get("content", ""))
            if message["role"] == "assistant":
                _render_sources(message.get("sources", []))

    st.markdown('<div class="zeta-quick-label">HIZLI BAŞLANGIÇ</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    prompt_from_button = None
    for index, starter in enumerate(STARTERS):
        with cols[index]:
            if st.button(starter, key=f"zeta_starter_{index}", use_container_width=True):
                prompt_from_button = starter

    prompt = prompt_from_button or st.chat_input("Zeta'ya bir soru yazın…")
    if prompt and prompt.strip():
        _answer(prompt.strip())
        st.rerun()
