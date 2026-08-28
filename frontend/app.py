import os
import sys
import requests
import streamlit as st

# 確保專案根目錄納入 sys.path 以讀取 src.i18n
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.i18n import t

# --- 1. 頁面基本設定 ---
st.set_page_config(
    page_title="LangGraph Adaptive RAG 系統",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").strip().rstrip("/")
if not (BACKEND_URL.startswith("http://") or BACKEND_URL.startswith("https://")):
    BACKEND_URL = f"https://{BACKEND_URL}"

# 專業藍色科技風格 CSS 樣式系統 (Enterprise Blue Design System)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2rem;
    }

    /* 主頁面背景質感與氛圍光 */
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at 15% 15%, rgba(219, 234, 254, 0.45) 0%, rgba(239, 246, 255, 0.7) 35%, rgba(248, 250, 252, 1) 85%) !important;
    }

    /* 側邊欄專屬優雅質感 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F8FAFC 0%, #EFF6FF 100%) !important;
        border-right: 1px solid #DBEAFE !important;
    }

    /* 藍色系專業漸層主標題 */
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        line-height: 1.35;
        padding-top: 4px;
        padding-bottom: 4px;
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 50%, #0284C7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.4rem;
    }
    
    /* 無外框精緻副標題 (加大字體) */
    .sub-header {
        font-size: 1.15rem;
        font-weight: 600;
        color: #475569;
        margin-top: -0.1rem;
        margin-bottom: 1.1rem;
        letter-spacing: 0.015em;
    }

    /* 當前檔案與模型狀態標籤列 */
    .doc-status-bar {
        font-size: 0.9rem;
        color: #1E3A8A;
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 8px;
        padding: 6px 14px;
        margin-bottom: 1.2rem;
        display: inline-block;
    }

    /* 頂部頁籤 (Tabs) 高級藍色風格 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F1F5F9;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
    }

    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 8px;
        padding: 0px 22px;
        font-weight: 600;
        font-size: 0.92rem;
        color: #64748B;
        border: none;
        transition: all 0.2s ease-in-out;
    }

    .stTabs [aria-selected="true"] {
        background: #FFFFFF !important;
        color: #2563EB !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.15), 0 1px 3px rgba(0,0,0,0.05) !important;
    }

    /* 藍色卡片容器 */
    .quota-card {
        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
        border: 1px solid #BFDBFE;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 14px;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.06);
    }
    .quota-title {
        font-size: 0.8rem;
        color: #1E40AF;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .quota-number {
        font-size: 1.5rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-top: 2px;
    }

    /* 狀態 Badge 樣式 */
    .badge-admin {
        background: linear-gradient(135deg, #1E40AF 0%, #2563EB 100%);
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        box-shadow: 0 2px 4px rgba(30, 64, 175, 0.2);
    }
    .badge-user {
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%);
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    .badge-approved {
        background: linear-gradient(135deg, #059669 0%, #10B981 100%);
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-pending {
        background: linear-gradient(135deg, #D97706 0%, #F59E0B 100%);
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-rejected {
        background: linear-gradient(135deg, #4B5563 0%, #6B7280 100%);
        color: #FFFFFF;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .user-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    /* 按鈕微調 */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. Session State 初始化 ---
if "lang" not in st.session_state:
    st.session_state.lang = "zh"
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "username" not in st.session_state:
    st.session_state.username = None
if "role" not in st.session_state:
    st.session_state.role = "user"
if "quota" not in st.session_state:
    st.session_state.quota = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_file_paths" not in st.session_state:
    st.session_state.uploaded_file_paths = []
if "file_uploader_key" not in st.session_state:
    st.session_state.file_uploader_key = 0
if "vector_index_status" not in st.session_state:
    st.session_state.vector_index_status = None

lang = st.session_state.lang

# --- 2.5 全局側邊欄 - 語言切換選單 (可在未登入與已登入狀態下隨時切換) ---
with st.sidebar:
    lang_index = 0 if lang == "zh" else 1
    selected_lang_label = st.radio(
        t("lang_selector_label", lang),
        options=["繁體中文", "English"],
        index=lang_index,
        horizontal=True,
        key="global_lang_selector"
    )
    new_lang = "zh" if selected_lang_label == "繁體中文" else "en"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

    st.markdown("---")

# --- 3. 工具函式 ---
def get_auth_headers():
    if st.session_state.access_token:
        return {"Authorization": f"Bearer {st.session_state.access_token}"}
    return {}

def refresh_user_profile():
    if not st.session_state.access_token:
        return
    try:
        res = requests.get(f"{BACKEND_URL}/api/user/me", headers=get_auth_headers(), timeout=5)
        if res.status_code == 200:
            data = res.json()
            st.session_state.username = data.get("username")
            st.session_state.role = data.get("role")
            st.session_state.quota = data.get("quota")
        else:
            st.session_state.access_token = None
    except Exception:
        pass

# --- 4. 認證畫面 (未登入) ---
if not st.session_state.access_token:
    _, col_center, _ = st.columns([1, 1.8, 1])
    with col_center:
        st.markdown(f'''
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <div class="main-header">{t("app_title", lang)}</div>
            <div class="sub-header">{t("app_subtitle", lang)}</div>
        </div>
        ''', unsafe_allow_html=True)

        tab_login, tab_register = st.tabs([t("tab_login", lang), t("tab_register", lang)])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input(t("username_label", lang))
                password = st.text_input(t("password_label", lang), type="password")
                submit = st.form_submit_button(t("login_btn", lang), type="primary", use_container_width=True)

                if submit:
                    if not username or not password:
                        st.warning(t("fill_username_pw", lang))
                    else:
                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/api/auth/login",
                                json={"username": username, "password": password},
                                timeout=5
                            )
                            if res.status_code == 200:
                                data = res.json()
                                st.session_state.access_token = data.get("access_token")
                                st.session_state.username = data.get("username")
                                st.session_state.role = data.get("role")
                                st.session_state.quota = data.get("quota")
                                st.success(t("welcome_back", lang, username=st.session_state.username))
                                st.rerun()
                            else:
                                detail = res.json().get("detail", t("login_failed", lang))
                                st.error(f"❌ {detail}")
                        except Exception as e:
                            st.error(t("connection_failed", lang, error=str(e)))

        with tab_register:
            st.caption(t("register_note", lang))
            with st.form("register_form"):
                reg_user = st.text_input(t("new_username_label", lang))
                reg_pass = st.text_input(t("set_password_label", lang), type="password")
                reg_pass_confirm = st.text_input(t("confirm_password_label", lang), type="password")
                if st.form_submit_button(t("register_btn", lang), type="secondary", use_container_width=True):
                    if not reg_user or not reg_pass:
                        st.warning(t("fill_all_fields", lang))
                    elif reg_pass != reg_pass_confirm:
                        st.error(t("pw_mismatch", lang))
                    else:
                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/api/auth/register",
                                json={"username": reg_user, "password": reg_pass},
                                timeout=5
                            )
                            if res.status_code == 200:
                                msg = res.json().get("message", t("register_success_default", lang))
                                st.info(f"📝 {msg}")
                            else:
                                detail = res.json().get("detail", t("register_failed", lang))
                                st.error(detail)
                        except Exception as e:
                            st.error(t("connection_failed", lang, error=str(e)))
    st.stop()

# --- 5. 主系統介面 (已登入狀態) ---
refresh_user_profile()

# 簡潔側邊欄 (Sidebar Profile & Settings)
with st.sidebar:
    role_badge = f'<span class="badge-admin">ADMIN</span>' if st.session_state.role == 'admin' else f'<span class="badge-user">USER</span>'
    st.markdown(f"### 👤 {st.session_state.username} {role_badge}", unsafe_allow_html=True)
    
    # 顯示配額資訊
    quota = st.session_state.quota or {}
    if quota.get("is_unlimited"):
        st.markdown(f"""
        <div class="quota-card">
            <div class="quota-title">{t("daily_quota_title", lang)}</div>
            <div class="quota-number">{t("unlimited_quota", lang)}</div>
            <small style="color: #94A3B8;">{t("admin_vip_note", lang)}</small>
        </div>
        """, unsafe_allow_html=True)
    else:
        rem = quota.get("remaining", 0)
        lim = quota.get("limit", 20)
        used = quota.get("used", 0)
        pct = min(1.0, max(0.0, used / lim if lim > 0 else 0))
        st.markdown(f"""
        <div class="quota-card">
            <div class="quota-title">{t("daily_quota_rem_title", lang)}</div>
            <div class="quota-number">{rem} <span style="font-size: 1rem; color: #94A3B8;">/ {lim} {t("times_unit", lang)}</span></div>
        </div>
        """, unsafe_allow_html=True)
        st.progress(pct)

    if st.button(t("logout_btn", lang), use_container_width=True):
        st.session_state.access_token = None
        st.session_state.username = None
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.subheader(t("sys_model_settings", lang))
    
    default_provider_env = os.getenv("LLM_PROVIDER", "ollama").lower()
    default_index = 0 if default_provider_env == "ollama" else 1
    provider_choice = st.radio(
        t("llm_provider_label", lang),
        options=["Ollama", "Google Gemini"],
        index=default_index,
        help=t("llm_provider_help", lang)
    )
    provider_key = "ollama" if provider_choice == "Ollama" else "google"

    retrieval_k = st.slider(t("top_k_label", lang), min_value=1, max_value=10, value=3)
    enable_web_search = st.checkbox(t("web_search_label", lang), value=False)
    show_trace = st.checkbox(t("show_trace_label", lang), value=True)

# --- 6. 頂部頁面導覽頁籤 (Top Page Navigation Tabs) ---
if st.session_state.role == "admin":
    tab_chat, tab_account, tab_admin = st.tabs([t("tab_chat", lang), t("tab_account", lang), t("tab_admin", lang)])
else:
    tab_chat, tab_account = st.tabs([t("tab_chat", lang), t("tab_account", lang)])
    tab_admin = None

# --- TAB 1: 💬 RAG 智能問答 ---
with tab_chat:
    st.markdown(f'<div class="main-header">{t("app_title", lang)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{t("app_subtitle", lang)}</div>', unsafe_allow_html=True)
    
    if st.session_state.uploaded_file_paths:
        file_names = [os.path.basename(p) for p in st.session_state.uploaded_file_paths]
        file_info_text = ", ".join(file_names)
    else:
        file_info_text = t("no_doc_selected", lang)

    active_model_name = os.getenv("OLLAMA_MODEL", "gpt-oss:120b") if provider_key == "ollama" else os.getenv("GOOGLE_MODEL", "gemini-3.6-flash")
    st.markdown(f'<div class="doc-status-bar">{t("current_doc", lang)}<b>{file_info_text}</b> | {t("provider_label", lang)}<b>{provider_choice}</b> | {t("model_label", lang)}<b><code>{active_model_name}</code></b></div>', unsafe_allow_html=True)

    if st.session_state.vector_index_status:
        st.success(st.session_state.vector_index_status)

    # 文件上傳與向量庫區塊 (直接在智能問答頁面展示)
    st.markdown(f"##### {t('upload_section_title', lang)}")
    c_up1, c_up2 = st.columns([3, 1])
    with c_up1:
        uploaded_files = st.file_uploader(
            t("upload_file_label", lang),
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=f"uploader_{st.session_state.file_uploader_key}"
        )
    with c_up2:
        btn_build = st.button(t("build_vector_btn", lang), use_container_width=True)
        if st.session_state.uploaded_file_paths or st.session_state.messages:
            if st.button(t("clear_workspace_btn", lang), use_container_width=True):
                st.session_state.uploaded_file_paths = []
                st.session_state.messages = []
                st.session_state.vector_index_status = None
                st.session_state.file_uploader_key += 1
                st.toast(t("clear_workspace_toast", lang), icon="🧹")
                st.rerun()

    if btn_build:
        if uploaded_files:
            with st.spinner(t("building_index_spinner", lang)):
                try:
                    files_payload = [("files", (f.name, f.getvalue(), f.type)) for f in uploaded_files]
                    res = requests.post(
                        f"{BACKEND_URL}/api/rag/upload",
                        headers=get_auth_headers(),
                        files=files_payload,
                        timeout=30
                    )
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state.uploaded_file_paths = data.get("file_paths", [])
                        names_str = ", ".join([f.name for f in uploaded_files])
                        st.session_state.vector_index_status = t("index_success_msg", lang, names=names_str)
                        st.toast(t("index_success_toast", lang), icon="✅")
                        st.rerun()
                    else:
                        st.error(res.json().get("detail", t("upload_failed", lang)))
                except Exception as e:
                    st.error(t("upload_error", lang, error=str(e)))
        else:
            st.info(t("select_file_first", lang))

    # 渲染歷史訊息
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("web_search_used"):
                st.info(t("web_search_notice", lang))
            if "trace" in message and show_trace and message["trace"]:
                with st.expander(t("view_trace", lang)):
                    for t_log in message["trace"]:
                        st.text(t_log)
            if "docs" in message and message["docs"]:
                with st.expander(t("view_sources", lang)):
                    for idx, doc in enumerate(message["docs"], 1):
                        src = doc.get("metadata", {}).get("source", t("unknown_source", lang))
                        st.markdown(f"**[{idx}] {t('source_label', lang)} `{src}`**")
                        st.caption(doc.get("page_content", "")[:300] + "...")

    # 使用者輸入
    if prompt := st.chat_input(t("chat_placeholder", lang)):
        quota = st.session_state.quota or {}
        if not quota.get("is_unlimited") and quota.get("remaining", 0) <= 0:
            st.error(t("quota_exceeded", lang))
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                status_box = st.status(t("calling_backend_status", lang), expanded=True)
                
                try:
                    status_box.write(t("sending_request_status", lang))
                    payload = {
                        "question": prompt,
                        "provider": provider_key,
                        "k": retrieval_k,
                        "enable_web_search": enable_web_search,
                        "file_paths": st.session_state.uploaded_file_paths if st.session_state.uploaded_file_paths else None
                    }
                    
                    res = requests.post(
                        f"{BACKEND_URL}/api/rag/chat",
                        headers=get_auth_headers(),
                        json=payload,
                        timeout=120
                    )
                    
                    if res.status_code == 200:
                        data = res.json()
                        answer = data.get("answer", "")
                        trace_logs = data.get("trace", [])
                        docs = data.get("documents", [])
                        new_quota = data.get("quota")
                        
                        if new_quota:
                            st.session_state.quota = new_quota

                        for log_line in trace_logs:
                            status_box.write(log_line)
                        status_box.update(label=t("workflow_complete_status", lang), state="complete", expanded=False)

                        message_placeholder.markdown(answer)

                        # 判斷是否使用網路搜尋
                        has_web_search = enable_web_search or any("web_search" in str(t_item).lower() for t_item in trace_logs)
                        if has_web_search:
                            st.info(t("web_search_notice", lang))

                        if docs:
                            with st.expander(t("view_sources", lang)):
                                for idx, doc in enumerate(docs, 1):
                                    src = doc.get("metadata", {}).get("source", t("unknown_source", lang))
                                    st.markdown(f"**[{idx}] {t('source_label', lang)} `{src}`**")
                                    st.caption(doc.get("page_content", "")[:300] + "...")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "trace": trace_logs,
                            "docs": docs,
                            "web_search_used": has_web_search
                        })
                    else:
                        detail = res.json().get("detail", t("backend_error_status", lang))
                        status_box.update(label=t("backend_error_status", lang), state="error", expanded=True)
                        st.error(t("backend_error_msg", lang, code=res.status_code, detail=detail))
                except Exception as e:
                    status_box.update(label=t("connection_failed_status", lang), state="error", expanded=True)
                    st.error(t("connection_failed_msg", lang, error=str(e)))

# --- TAB 2: 🔑 個人帳號設定 ---
with tab_account:
    st.markdown(f'<div class="main-header">{t("account_title", lang)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{t("account_subtitle", lang)}</div>', unsafe_allow_html=True)

    st.subheader(t("account_info_section", lang))
    c1, c2, c3 = st.columns(3)
    c1.metric(t("current_username", lang), st.session_state.username)
    c2.metric(t("role_permission", lang), t("role_admin", lang) if st.session_state.role == "admin" else t("role_user", lang))
    q_rem = t("unlimited_quota", lang) if (st.session_state.quota or {}).get("is_unlimited") else f"{(st.session_state.quota or {}).get('remaining', 0)} {t('times_unit', lang)}"
    c3.metric(t("daily_quota_rem_title", lang), q_rem)

    st.markdown("---")
    st.subheader(t("change_pw_section", lang))
    with st.form("personal_change_pw_form"):
        old_p = st.text_input(t("old_password", lang), type="password")
        new_p = st.text_input(t("new_password", lang), type="password")
        confirm_p = st.text_input(t("confirm_new_password", lang), type="password")
        btn_pw = st.form_submit_button(t("submit_change_pw", lang), type="primary")

        if btn_pw:
            if not old_p or not new_p:
                st.warning(t("fill_pw_fields", lang))
            elif new_p != confirm_p:
                st.error(t("pw_mismatch", lang))
            elif len(new_p) < 4:
                st.error(t("pw_len_error", lang))
            else:
                try:
                    res_pw = requests.post(
                        f"{BACKEND_URL}/api/user/change-password",
                        headers=get_auth_headers(),
                        json={"old_password": old_p, "new_password": new_p},
                        timeout=5
                    )
                    if res_pw.status_code == 200:
                        st.success(t("pw_changed_success", lang))
                    else:
                        st.error(res_pw.json().get("detail", t("pw_change_failed", lang)))
                except Exception as e:
                    st.error(t("connection_failed", lang, error=str(e)))

# --- TAB 3: 👥 統一用戶管理 (Admin Only) ---
if tab_admin and st.session_state.role == "admin":
    with tab_admin:
        st.markdown(f'<div class="main-header">{t("admin_title", lang)}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sub-header">{t("admin_subtitle", lang)}</div>', unsafe_allow_html=True)

        try:
            res_all = requests.get(f"{BACKEND_URL}/api/users/all", headers=get_auth_headers(), timeout=5)
            if res_all.status_code == 200:
                all_users = res_all.json().get("users", [])
                
                # 統計指標
                total_cnt = len(all_users)
                pending_cnt = sum(1 for u in all_users if u.get("status") == "pending")
                approved_cnt = sum(1 for u in all_users if u.get("status") == "approved")

                m1, m2, m3 = st.columns(3)
                m1.metric(t("metric_total_users", lang), f"{total_cnt} {t('persons_unit', lang)}")
                m2.metric(t("metric_approved_users", lang), f"{approved_cnt} {t('persons_unit', lang)}")
                m3.metric(t("metric_pending_users", lang), f"{pending_cnt} {t('persons_unit', lang)}", delta_color="inverse")

                st.markdown("---")

                if not all_users:
                    st.info(t("no_users_found", lang))
                else:
                    for u in all_users:
                        u_name = u["username"]
                        u_role = u["role"]
                        u_status = u.get("status", "approved")
                        u_time = u.get("created_at", "")[:19]

                        # Status badge styling
                        if u_status == "approved":
                            status_html = f'<span class="badge-approved">{t("badge_approved", lang)}</span>'
                        elif u_status == "pending":
                            status_html = f'<span class="badge-pending">{t("badge_pending", lang)}</span>'
                        else:
                            status_html = f'<span class="badge-rejected">{t("badge_rejected", lang)}</span>'

                        role_html = f'<span class="badge-admin">{t("badge_admin_role", lang)}</span>' if u_role == "admin" else f'<span class="badge-user">{t("badge_user_role", lang)}</span>'

                        with st.container():
                            st.markdown(f"""
                            <div class="user-card">
                                <div><b>{t('card_username', lang)}</b>: <code>{u_name}</code> | <b>{t('card_role', lang)}</b>: {role_html} | <b>{t('card_status', lang)}</b>: {status_html} | <small style="color:#64748B;">{t('card_reg_time', lang)}: {u_time}</small></div>
                            </div>
                            """, unsafe_allow_html=True)

                            # 操作按鈕列
                            btn_col1, btn_col2, btn_col3, btn_col4 = st.columns([1, 1, 1, 1.2])

                            # 1. 審核狀態操作
                            with btn_col1:
                                if u_status != "approved":
                                    if st.button(t("btn_approve", lang), key=f"app_btn_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/review", headers=get_auth_headers(), json={"username": u_name, "action": "approve"})
                                        if r.status_code == 200:
                                            st.success(t("user_approved_msg", lang, username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", t("action_failed", lang)))
                                else:
                                    if st.button(t("btn_reject", lang), key=f"rej_btn_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/review", headers=get_auth_headers(), json={"username": u_name, "action": "reject"})
                                        if r.status_code == 200:
                                            st.warning(t("user_rejected_msg", lang, username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", t("action_failed", lang)))

                            # 2. 角色權限操作
                            with btn_col2:
                                if u_role == "user":
                                    if st.button(t("btn_promote_admin", lang), key=f"role_up_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/role", headers=get_auth_headers(), json={"username": u_name, "role": "admin"})
                                        if r.status_code == 200:
                                            st.success(t("user_promoted_msg", lang, username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", t("action_failed", lang)))
                                else:
                                    if u_name != "admin": # 保護主管理員
                                        if st.button(t("btn_demote_user", lang), key=f"role_down_{u_name}", use_container_width=True):
                                            r = requests.post(f"{BACKEND_URL}/api/admin/users/role", headers=get_auth_headers(), json={"username": u_name, "role": "user"})
                                            if r.status_code == 200:
                                                st.info(t("user_demoted_msg", lang, username=u_name))
                                                st.rerun()
                                            else:
                                                st.error(r.json().get("detail", t("action_failed", lang)))

                            # 3. 重置密碼操作 (Expander)
                            with btn_col3:
                                with st.popover(t("popover_reset_pw", lang)):
                                    st.write(t("reset_pw_for", lang, username=u_name))
                                    admin_new_pw = st.text_input(t("new_password", lang), type="password", key=f"new_pw_input_{u_name}")
                                    if st.button(t("submit_reset", lang), key=f"submit_reset_{u_name}"):
                                        if not admin_new_pw or len(admin_new_pw) < 4:
                                            st.error(t("pw_len_error", lang))
                                        else:
                                            r = requests.post(f"{BACKEND_URL}/api/admin/users/reset-password", headers=get_auth_headers(), json={"username": u_name, "new_password": admin_new_pw})
                                            if r.status_code == 200:
                                                st.success(t("user_pw_reset_success", lang, username=u_name))
                                            else:
                                                st.error(r.json().get("detail", t("reset_failed", lang)))

                            # 4. 刪除帳號操作
                            with btn_col4:
                                if st.button(t("btn_delete_user", lang), key=f"del_btn_{u_name}", use_container_width=True):
                                    r = requests.delete(f"{BACKEND_URL}/api/admin/users/{u_name}", headers=get_auth_headers())
                                    if r.status_code == 200:
                                        st.success(t("user_deleted_msg", lang, username=u_name))
                                        st.rerun()
                                    else:
                                        st.error(r.json().get("detail", t("delete_failed", lang)))
                        st.markdown("<hr style='margin: 8px 0; border-top: 1px dashed #CBD5E1;'>", unsafe_allow_html=True)
            else:
                st.error(t("cannot_load_users", lang))
        except Exception as e:
            st.error(t("load_users_error", lang, error=str(e)))
