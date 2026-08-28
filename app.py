import os
import tempfile
import streamlit as st

from src import config
from src.i18n import t
from src.vectorstore import get_retriever, load_documents, split_documents, build_vectorstore
from src.providers import get_llm_and_embeddings
from src.graph import build_rag_graph, run_rag_workflow

# 1. Session State Initialization
if "lang" not in st.session_state:
    st.session_state.lang = "zh"
if "messages" not in st.session_state:
    st.session_state.messages = []

def L(key: str, **kwargs) -> str:
    """Helper shortcut for current language localization."""
    return t(key, lang=st.session_state.lang, **kwargs)

# 2. 頁面基本設定
st.set_page_config(
    page_title="LangGraph Adaptive RAG System",
    layout="wide",
    initial_sidebar_state="auto"
)

# 3. 自訂 CSS 美化
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #64748B;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    /* 隱藏右上方原生 Deploy 部署按鈕 */
    [data-testid="stAppDeployButton"], 
    [data-testid="stDeploymentToolBar"],
    .stAppDeployButton {
        display: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .stChatMessage {
        border-radius: 12px;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-top: 3.8rem !important; /* 保留頂部 Toolbar 空間，防止標題被遮蓋裁切 */
            padding-bottom: 1.5rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
        }
        .main-header {
            font-size: 1.35rem !important;
            line-height: 1.35 !important;
            margin-bottom: 0.3rem !important;
            word-break: break-word !important;
        }
        .sub-header {
            font-size: 0.92rem !important;
            word-break: break-word !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# 4. Sidebar 設定
with st.sidebar:
    st.title(L("sys_control_panel"))
    
    lang_choice = st.selectbox(
        L("lang_selector_label"),
        options=["繁體中文", "English"],
        index=0 if st.session_state.lang == "zh" else 1,
        key="root_lang_selector"
    )
    new_lang = "en" if lang_choice == "English" else "zh"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

    st.markdown("---")
    
    provider_choice = st.radio(
        L("llm_provider_label"),
        options=["Ollama", "Google Gemini"],
        index=0 if config.DEFAULT_PROVIDER == "ollama" else 1,
        help=L("llm_provider_help")
    )
    provider_key = "ollama" if provider_choice == "Ollama" else "google"

    st.markdown("---")
    st.subheader(L("upload_section_title"))
    
    uploaded_files = st.file_uploader(L("upload_file_label"), type=["pdf", "txt", "md"], accept_multiple_files=True)
    
    retrieval_k = st.slider(L("top_k_label"), min_value=1, max_value=10, value=3)
    enable_web_search = st.checkbox(L("web_search_label"), value=True, help=L("web_search_help"))
    show_trace = st.checkbox(L("show_trace_label"), value=True)

    st.markdown("---")
    st.markdown("### About LangGraph RAG" if st.session_state.lang == "en" else "### 關於 LangGraph RAG")
    if st.session_state.lang == "en":
        st.info("""
        **Adaptive & Corrective RAG Workflow (CRAG)**:
        1. **Question Router**: Classifies intent (VectorStore / WebSearch / Direct LLM)
        2. **Retriever**: Chroma Vector Database Retrieval
        3. **Grade Documents**: Evaluates document relevance
        4. **Web Search**: Fallback search if relevance is low
        5. **Generate**: Synthesizes accurate response
        """)
    else:
        st.info("""
        **自適應與自我糾錯 RAG 流程 (CRAG)**：
        1. **Question Router**: 自動判斷問題分類
        2. **Retriever**: Chroma 向量檢索
        3. **Grade Documents**: 評估文件相關度
        4. **Web Search**: 無相關文件時自動備援搜尋 (可開關)
        5. **Generate**: 生成最終準確解答
        """)

@st.cache_resource(show_spinner=False)
def initialize_rag_system(file_paths: tuple, provider: str, k: int, enable_web_search: bool = True):
    retriever = get_retriever(list(file_paths), provider=provider, k=k)
    app = build_rag_graph(retriever=retriever, provider=provider, enable_web_search=enable_web_search)
    return app

# 處理文件路徑
active_file_paths = [config.DEFAULT_PDF_PATH]
if uploaded_files:
    temp_dir = tempfile.mkdtemp()
    active_file_paths = []
    for u_file in uploaded_files:
        p = os.path.join(temp_dir, u_file.name)
        with open(p, "wb") as f:
            f.write(u_file.getbuffer())
        active_file_paths.append(p)

display_filenames = ", ".join([os.path.basename(p) for p in active_file_paths])
active_model_name = config.GOOGLE_MODEL if provider_key == "google" else config.OLLAMA_MODEL
web_status_text = L("web_search_status_on") if enable_web_search else L("web_search_status_off")

# 5. 主畫面標頭
st.markdown(f'<div class="main-header">{L("app_title")}</div>', unsafe_allow_html=True)
doc_str = f"Active Docs ({len(active_file_paths)}):" if st.session_state.lang == "en" else f"當前載入文件 ({len(active_file_paths)} 份)："
st.markdown(f'<div class="sub-header">{doc_str} <code>{display_filenames}</code> | {L("model_label")} <b>{provider_choice} | {active_model_name}</b> | <b>{web_status_text}</b></div>', unsafe_allow_html=True)

# 載入 LangGraph App
try:
    with st.spinner(L("building_index_spinner")):
        app = initialize_rag_system(tuple(active_file_paths), provider_key, retrieval_k, enable_web_search)
    st.success(L("rag_ready"))
except Exception as e:
    st.error(L("system_init_failed", error=str(e)))
    st.stop()

# 6. 渲染聊天歷史紀錄
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "trace" in message and show_trace and message["trace"]:
            with st.expander(L("view_trace")):
                for t_log in message["trace"]:
                    st.text(t_log)
        if "docs" in message and message["docs"]:
            with st.expander(L("view_sources")):
                for idx, doc in enumerate(message["docs"], 1):
                    src = doc.metadata.get("source", L("unknown_source"))
                    st.markdown(f"**[{idx}] {L('source_label')} `{src}`**")
                    st.caption(doc.page_content[:300] + "...")

# 7. 使用者輸入區塊
if prompt := st.chat_input(L("chat_placeholder")):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        status_box = st.status(L("calling_backend_status"), expanded=True)
        
        try:
            status_box.write(L("sending_request_status"))
            result = run_rag_workflow(app, prompt)
            
            trace_logs = result.get("trace", [])
            for log_line in trace_logs:
                status_box.write(log_line)
            status_box.update(label=L("workflow_complete_status"), state="complete", expanded=False)

            answer = result.get("generation", "")
            docs = result.get("documents", [])

            message_placeholder.markdown(answer)

            if docs:
                with st.expander(L("view_sources")):
                    for idx, doc in enumerate(docs, 1):
                        src = doc.metadata.get("source", L("unknown_source"))
                        st.markdown(f"**[{idx}] {L('source_label')} `{src}`**")
                        st.caption(doc.page_content[:300] + "...")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "trace": trace_logs,
                "docs": docs
            })

        except Exception as e:
            status_box.update(label=L("backend_error_status"), state="error", expanded=True)
            st.error(L("connection_failed_msg", error=str(e)))
