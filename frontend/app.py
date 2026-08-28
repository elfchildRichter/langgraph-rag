import os
import sys
import requests
import streamlit as st
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.i18n import t

# --- 1. 頁面基本設定 ---
st.set_page_config(
    page_title="LangGraph Adaptive RAG System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").strip().rstrip("/")
if not (BACKEND_URL.startswith("http://") or BACKEND_URL.startswith("https://")):
    BACKEND_URL = f"https://{BACKEND_URL}"

# Session State Initialization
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

def L(key: str, **kwargs) -> str:
    """Helper shortcut for current language localization."""
    return t(key, lang=st.session_state.lang, **kwargs)

# 專業藍色科技風格 CSS 樣式系統 (Enterprise Blue Design System)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .block-container {
        padding-top: 3rem;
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
    
    /* 無外框精緻副標題 */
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

# 全域語言選擇器 (Global Language Selector in Sidebar)
with st.sidebar:
    lang_choice = st.selectbox(
        L("lang_selector_label"),
        options=["繁體中文", "English"],
        index=0 if st.session_state.lang == "zh" else 1,
        key="global_lang_selector"
    )
    new_lang = "en" if lang_choice == "English" else "zh"
    if new_lang != st.session_state.lang:
        st.session_state.lang = new_lang
        st.rerun()

# --- 4. 認證畫面 (未登入) ---
if not st.session_state.access_token:
    _, col_center, _ = st.columns([1, 1.8, 1])
    with col_center:
        st.markdown(f'''
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <div class="main-header">{L("app_title")}</div>
            <div class="sub-header">{L("app_subtitle")}</div>
        </div>
        ''', unsafe_allow_html=True)

        tab_login, tab_register = st.tabs([L("tab_login"), L("tab_register")])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input(L("username_label"))
                password = st.text_input(L("password_label"), type="password")
                submit = st.form_submit_button(L("login_btn"), type="primary", use_container_width=True)

                if submit:
                    if not username or not password:
                        st.warning(L("fill_username_pw"))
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
                                st.success(L("welcome_back", username=st.session_state.username))
                                st.rerun()
                            else:
                                detail = res.json().get("detail", L("login_failed"))
                                st.error(f"❌ {detail}")
                        except Exception as e:
                            st.error(L("connection_failed", error=str(e)))

        with tab_register:
            st.caption(L("register_note"))
            with st.form("register_form"):
                reg_user = st.text_input(L("new_username_label"))
                reg_pass = st.text_input(L("set_password_label"), type="password")
                reg_pass_confirm = st.text_input(L("confirm_password_label"), type="password")
                if st.form_submit_button(L("register_btn"), type="secondary", use_container_width=True):
                    if not reg_user or not reg_pass:
                        st.warning(L("fill_all_fields"))
                    elif reg_pass != reg_pass_confirm:
                        st.error(L("pw_mismatch"))
                    else:
                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/api/auth/register",
                                json={"username": reg_user, "password": reg_pass},
                                timeout=5
                            )
                            if res.status_code == 200:
                                msg = res.json().get("message", L("register_success_default"))
                                st.info(f"📝 {msg}")
                            else:
                                detail = res.json().get("detail", L("register_failed"))
                                st.error(detail)
                        except Exception as e:
                            st.error(L("connection_failed", error=str(e)))
    st.stop()

# --- 5. 主系統介面 (已登入狀態) ---
refresh_user_profile()

with st.sidebar:
    st.markdown("---")
    role_badge = f'<span class="badge-admin">ADMIN</span>' if st.session_state.role == 'admin' else f'<span class="badge-user">USER</span>'
    st.markdown(f"### 👤 {st.session_state.username} {role_badge}", unsafe_allow_html=True)
    
    # 顯示配額資訊
    quota = st.session_state.quota or {}
    if quota.get("is_unlimited"):
        st.markdown(f"""
        <div class="quota-card">
            <div class="quota-title">{L("daily_quota_title")}</div>
            <div class="quota-number">{L("unlimited_quota")}</div>
            <small style="color: #94A3B8;">{L("admin_vip_note")}</small>
        </div>
        """, unsafe_allow_html=True)
    else:
        rem = quota.get("remaining", 0)
        lim = quota.get("limit", 20)
        used = quota.get("used", 0)
        pct = min(1.0, max(0.0, used / lim if lim > 0 else 0))
        st.markdown(f"""
        <div class="quota-card">
            <div class="quota-title">{L("daily_quota_rem_title")}</div>
            <div class="quota-number">{rem} <span style="font-size: 1rem; color: #94A3B8;">/ {lim} {L("times_unit")}</span></div>
        </div>
        """, unsafe_allow_html=True)
        st.progress(pct)

    if st.button(L("logout_btn"), use_container_width=True):
        st.session_state.access_token = None
        st.session_state.username = None
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.subheader(L("sys_model_settings"))
    
    default_provider_env = os.getenv("LLM_PROVIDER", "ollama").lower()
    default_index = 0 if default_provider_env == "ollama" else 1
    provider_choice = st.radio(
        L("llm_provider_label"),
        options=["Ollama", "Google Gemini"],
        index=default_index,
        help=L("llm_provider_help")
    )
    provider_key = "ollama" if provider_choice == "Ollama" else "google"

    retrieval_k = st.slider(L("top_k_label"), min_value=1, max_value=10, value=3)
    enable_web_search = st.checkbox(L("web_search_label"), value=False)
    show_trace = st.checkbox(L("show_trace_label"), value=True)

# --- 6. 頂部頁面導覽頁籤 (Top Page Navigation Tabs) ---
if st.session_state.role == "admin":
    tab_chat, tab_account, tab_admin = st.tabs([L("tab_chat"), L("tab_account"), L("tab_admin")])
else:
    tab_chat, tab_account = st.tabs([L("tab_chat"), L("tab_account")])
    tab_admin = None

# --- TAB 1: RAG 智能問答 ---
with tab_chat:
    st.markdown(f'<div class="main-header">{L("app_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{L("app_subtitle")}</div>', unsafe_allow_html=True)
    
    if st.session_state.uploaded_file_paths:
        file_names = [os.path.basename(p) for p in st.session_state.uploaded_file_paths]
        file_info_text = ", ".join(file_names)
    else:
        file_info_text = L("no_doc_selected")

    active_model_name = os.getenv("OLLAMA_MODEL", "gpt-oss:120b") if provider_key == "ollama" else os.getenv("GOOGLE_MODEL", "gemini-3.6-flash")
    st.markdown(f'<div class="doc-status-bar">{L("current_doc")}<b>{file_info_text}</b> | {L("provider_label")}<b>{provider_choice}</b> | {L("model_label")}<b><code>{active_model_name}</code></b></div>', unsafe_allow_html=True)

    if st.session_state.vector_index_status:
        st.success(st.session_state.vector_index_status)

    # 文件上傳與向量庫區塊
    st.markdown(f"##### {L('upload_section_title')}")
    c_up1, c_up2 = st.columns([3, 1])
    with c_up1:
        uploaded_files = st.file_uploader(
            L("upload_file_label"),
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=f"uploader_{st.session_state.file_uploader_key}"
        )
    with c_up2:
        btn_build = st.button(L("build_vector_btn"), use_container_width=True)
        if st.session_state.uploaded_file_paths or st.session_state.messages:
            if st.button(L("clear_workspace_btn"), use_container_width=True):
                st.session_state.uploaded_file_paths = []
                st.session_state.messages = []
                st.session_state.vector_index_status = None
                st.session_state.file_uploader_key += 1
                st.toast(L("clear_workspace_toast"), icon="🧹")
                st.rerun()

    if btn_build:
        if uploaded_files:
            with st.spinner(L("building_index_spinner")):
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
                        st.session_state.vector_index_status = L("index_success_msg", names=names_str)
                        st.toast(L("index_success_toast"), icon="✅")
                        st.rerun()
                    else:
                        st.error(res.json().get("detail", L("upload_failed")))
                except Exception as e:
                    st.error(L("upload_error", error=str(e)))
        else:
            st.info(L("select_file_first"))

    # 渲染歷史訊息
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("web_search_used"):
                st.info(L("web_search_notice"))
            if "trace" in message and show_trace and message["trace"]:
                with st.expander(L("view_trace")):
                    for t_log in message["trace"]:
                        st.text(t_log)
            if "docs" in message and message["docs"]:
                with st.expander(L("view_sources")):
                    for idx, doc in enumerate(message["docs"], 1):
                        src = doc.get("metadata", {}).get("source", L("unknown_source"))
                        st.markdown(f"**[{idx}] {L('source_label')} `{src}`**")
                        st.caption(doc.get("page_content", "")[:300] + "...")

    # 使用者輸入
    if prompt := st.chat_input(L("chat_placeholder")):
        quota = st.session_state.quota or {}
        if not quota.get("is_unlimited") and quota.get("remaining", 0) <= 0:
            st.error(L("quota_exceeded"))
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                status_box = st.status(L("calling_backend_status"), expanded=True)
                
                try:
                    status_box.write(L("sending_request_status"))
                    payload = {
                        "question": prompt,
                        "provider": provider_key,
                        "k": retrieval_k,
                        "enable_web_search": enable_web_search,
                        "file_paths": st.session_state.uploaded_file_paths if st.session_state.uploaded_file_paths else None,
                        "lang": st.session_state.lang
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
                        status_box.update(label=L("workflow_complete_status"), state="complete", expanded=False)

                        message_placeholder.markdown(answer)

                        # 判斷是否使用網路搜尋
                        has_web_search = enable_web_search or any("web_search" in str(t_log).lower() for t_log in trace_logs)
                        if has_web_search:
                            st.info(L("web_search_notice"))

                        if docs:
                            with st.expander(L("view_sources")):
                                for idx, doc in enumerate(docs, 1):
                                    src = doc.get("metadata", {}).get("source", L("unknown_source"))
                                    st.markdown(f"**[{idx}] {L('source_label')} `{src}`**")
                                    st.caption(doc.get("page_content", "")[:300] + "...")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "trace": trace_logs,
                            "docs": docs,
                            "web_search_used": has_web_search
                        })
                    else:
                        detail = res.json().get("detail", L("backend_error_status"))
                        status_box.update(label=L("backend_error_status"), state="error", expanded=True)
                        st.error(L("backend_error_msg", code=res.status_code, detail=detail))
                except Exception as e:
                    status_box.update(label=L("connection_failed_status"), state="error", expanded=True)
                    st.error(L("connection_failed_msg", error=str(e)))

# --- TAB 2: 個人帳號設定 ---
with tab_account:
    st.markdown(f'<div class="main-header">{L("account_title")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">{L("account_subtitle")}</div>', unsafe_allow_html=True)

    st.subheader(L("account_info_section"))
    c1, c2, c3 = st.columns(3)
    c1.metric(L("current_username"), st.session_state.username)
    c2.metric(L("role_permission"), L("role_admin") if st.session_state.role == "admin" else L("role_user"))
    q_rem = L("unlimited_quota") if (st.session_state.quota or {}).get("is_unlimited") else f"{(st.session_state.quota or {}).get('remaining', 0)} {L('times_unit')}"
    c3.metric(L("daily_quota_rem_title"), q_rem)

    st.markdown("---")
    st.subheader(L("change_pw_section"))
    with st.form("personal_change_pw_form"):
        old_p = st.text_input(L("old_password"), type="password")
        new_p = st.text_input(L("new_password"), type="password")
        confirm_p = st.text_input(L("confirm_new_password"), type="password")
        btn_pw = st.form_submit_button(L("submit_change_pw"), type="primary")

        if btn_pw:
            if not old_p or not new_p:
                st.warning(L("fill_pw_fields"))
            elif new_p != confirm_p:
                st.error(L("pw_mismatch"))
            elif len(new_p) < 4:
                st.error(L("pw_len_error"))
            else:
                try:
                    res_pw = requests.post(
                        f"{BACKEND_URL}/api/user/change-password",
                        headers=get_auth_headers(),
                        json={"old_password": old_p, "new_password": new_p},
                        timeout=5
                    )
                    if res_pw.status_code == 200:
                        st.success(L("pw_changed_success"))
                    else:
                        st.error(res_pw.json().get("detail", L("pw_change_failed")))
                except Exception as e:
                    st.error(L("connection_failed", error=str(e)))

# --- TAB 3: 統一用戶管理 (Admin Only) ---
if tab_admin and st.session_state.role == "admin":
    with tab_admin:
        st.markdown(f'<div class="main-header">{L("admin_title")}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sub-header">{L("admin_subtitle")}</div>', unsafe_allow_html=True)

        try:
            res_all = requests.get(f"{BACKEND_URL}/api/users/all", headers=get_auth_headers(), timeout=5)
            if res_all.status_code == 200:
                all_users = res_all.json().get("users", [])
                
                # 統計指標
                total_cnt = len(all_users)
                pending_cnt = sum(1 for u in all_users if u.get("status") == "pending")
                approved_cnt = sum(1 for u in all_users if u.get("status") == "approved")

                m1, m2, m3 = st.columns(3)
                m1.metric(L("metric_total_users"), f"{total_cnt} {L('persons_unit')}")
                m2.metric(L("metric_approved_users"), f"{approved_cnt} {L('persons_unit')}")
                m3.metric(L("metric_pending_users"), f"{pending_cnt} {L('persons_unit')}", delta_color="inverse")

                st.markdown("---")

                if not all_users:
                    st.info(L("no_users_found"))
                else:
                    for u in all_users:
                        u_name = u["username"]
                        u_role = u["role"]
                        u_status = u.get("status", "approved")
                        u_time = u.get("created_at", "")[:19]

                        # Status badge styling
                        if u_status == "approved":
                            status_html = f'<span class="badge-approved">{L("badge_approved")}</span>'
                        elif u_status == "pending":
                            status_html = f'<span class="badge-pending">{L("badge_pending")}</span>'
                        else:
                            status_html = f'<span class="badge-rejected">{L("badge_rejected")}</span>'

                        role_html = f'<span class="badge-admin">{L("badge_admin_role")}</span>' if u_role == "admin" else f'<span class="badge-user">{L("badge_user_role")}</span>'

                        with st.container():
                            st.markdown(f"""
                            <div class="user-card">
                                <div><b>{L("card_username")}</b>: <code>{u_name}</code> | <b>{L("card_role")}</b>: {role_html} | <b>{L("card_status")}</b>: {status_html} | <small style="color:#64748B;">{L("card_reg_time")}: {u_time}</small></div>
                            </div>
                            """, unsafe_allow_html=True)

                            # 操作按鈕列
                            btn_col1, btn_col2, btn_col3, btn_col4 = st.columns([1, 1, 1, 1.2])

                            # 1. 審核狀態操作
                            with btn_col1:
                                if u_status != "approved":
                                    if st.button(L("btn_approve"), key=f"app_btn_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/review", headers=get_auth_headers(), json={"username": u_name, "action": "approve"})
                                        if r.status_code == 200:
                                            st.success(L("user_approved_msg", username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", L("action_failed")))
                                else:
                                    if st.button(L("btn_reject"), key=f"rej_btn_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/review", headers=get_auth_headers(), json={"username": u_name, "action": "reject"})
                                        if r.status_code == 200:
                                            st.warning(L("user_rejected_msg", username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", L("action_failed")))

                            # 2. 角色權限操作
                            with btn_col2:
                                if u_role == "user":
                                    if st.button(L("btn_promote_admin"), key=f"role_up_{u_name}", use_container_width=True):
                                        r = requests.post(f"{BACKEND_URL}/api/admin/users/role", headers=get_auth_headers(), json={"username": u_name, "role": "admin"})
                                        if r.status_code == 200:
                                            st.success(L("user_promoted_msg", username=u_name))
                                            st.rerun()
                                        else:
                                            st.error(r.json().get("detail", L("action_failed")))
                                else:
                                    if u_name != "admin": # 保護主管理員
                                        if st.button(L("btn_demote_user"), key=f"role_down_{u_name}", use_container_width=True):
                                            r = requests.post(f"{BACKEND_URL}/api/admin/users/role", headers=get_auth_headers(), json={"username": u_name, "role": "user"})
                                            if r.status_code == 200:
                                                st.info(L("user_demoted_msg", username=u_name))
                                                st.rerun()
                                            else:
                                                st.error(r.json().get("detail", L("action_failed")))

                            # 3. 重置密碼操作 (Expander/Popover)
                            with btn_col3:
                                with st.popover(L("popover_reset_pw")):
                                    st.write(L("reset_pw_for", username=u_name))
                                    admin_new_pw = st.text_input(L("set_password_label"), type="password", key=f"new_pw_input_{u_name}")
                                    if st.button(L("submit_reset"), key=f"submit_reset_{u_name}"):
                                        if not admin_new_pw or len(admin_new_pw) < 4:
                                            st.error(L("pw_len_error"))
                                        else:
                                            r = requests.post(f"{BACKEND_URL}/api/admin/users/reset-password", headers=get_auth_headers(), json={"username": u_name, "new_password": admin_new_pw})
                                            if r.status_code == 200:
                                                st.success(L("user_pw_reset_success", username=u_name))
                                            else:
                                                st.error(r.json().get("detail", L("reset_failed")))

                            # 4. 刪除帳號操作
                            with btn_col4:
                                if st.button(L("btn_delete_user"), key=f"del_btn_{u_name}", use_container_width=True):
                                    r = requests.delete(f"{BACKEND_URL}/api/admin/users/{u_name}", headers=get_auth_headers())
                                    if r.status_code == 200:
                                        st.success(L("user_deleted_msg", username=u_name))
                                        st.rerun()
                                    else:
                                        st.error(r.json().get("detail", L("delete_failed")))
                        st.markdown("<hr style='margin: 8px 0; border-top: 1px dashed #CBD5E1;'>", unsafe_allow_html=True)
            else:
                st.error(L("cannot_load_users"))
        except Exception as e:
            st.error(L("load_users_error", error=str(e)))
