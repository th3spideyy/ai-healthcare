import streamlit as st

def render_top_header():
    """Renders the Canva-aligned top header bar with branding and user status."""
    is_auth = st.session_state.get("authenticated", False)
    user = st.session_state.get("user") or {}
    
    col_brand, col_nav, col_user = st.columns([3, 4, 3])
    
    with col_brand:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 10px; padding: 10px 0; margin-top: 6px;">
                <span class="iconbox" style="margin: 0; width: 38px; height: 38px; font-size: 1.15rem;">🩺</span>
                <span style="color: #155c73; font-size: 1.3rem; font-weight: 800; letter-spacing: -0.02em;">
                    MediCare AI
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_nav:
        st.markdown(
            """
            <div style="padding-top: 18px;">
                <span class="tiny muted">Personal overview · 14 November 2026</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_user:
        st.markdown("<div style='padding-top: 8px;'></div>", unsafe_allow_html=True)
        if is_auth:
            c_name, c_btn = st.columns([2, 1])
            with c_name:
                initials = "".join([part[0] for part in user.get("full_name", "User").split()[:2]]).upper() or "AS"
                role = user.get("role", "user").upper()
                st.markdown(
                    f"""
                    <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px;">
                        <span style="font-size: 0.8rem; font-weight: 700; color: #155c73;">{user.get('full_name', 'User')}</span>
                        <span class="badge badge-blue">{role}</span>
                        <div style="width: 34px; height: 34px; border-radius: 50%; background: #d5eee9; color: #08675f; display: grid; place-items: center; font-weight: 800; font-size: 0.85rem;">
                            {initials}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with c_btn:
                if st.button("🚪 Logout", key="top_logout_btn", use_container_width=True):
                    st.session_state["authenticated"] = False
                    st.session_state["token"] = None
                    st.session_state["user"] = None
                    st.rerun()
        else:
            st.markdown(
                """
                <div style="display: flex; justify-content: flex-end; align-items: center; gap: 6px;">
                    <a href="/Login_Register?mode=login" target="_self" style="color: #087c76; font-size: 0.85rem; font-weight: 700; text-decoration: none;">Login / Register</a>
                </div>
                """,
                unsafe_allow_html=True
            )


def render_workspace_sidebar(active_page: str, user: dict) -> None:
    """
    Renders the role-based workspace sidebar.
    Strictly hides Admin Panel from Patient (ROLE_USER) and Doctor (ROLE_DOCTOR) accounts.
    """
    role = (user or {}).get("role", "ROLE_USER")

    def _item(href: str, key: str, label: str, svg: str) -> str:
        is_act = active_page == key
        style = ' style="background-color: #dff2f1 !important; color: #076c70 !important;"' if is_act else ""
        cls = "workspace-item active" if is_act else "workspace-item"
        span_style = ' style="color: #076c70 !important; font-weight: 800;"' if is_act else ""
        return f'<a href="{href}" target="_self" class="{cls}"{style}>{svg}<span{span_style}>{label}</span></a>'

    svg_chat = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>'
    svg_rep = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>'
    svg_med = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4.5" y1="19.5" x2="19.5" y2="4.5"></line><path d="M10.5 4.5l9 9a4.95 4.95 0 1 1-7 7l-9-9a4.95 4.95 0 1 1 7-7z"></path></svg>'
    svg_apt = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>'
    svg_prof = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>'
    svg_admin = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>'
    svg_auth = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"></path><polyline points="10 17 15 12 10 7"></polyline><line x1="15" y1="12" x2="3" y2="12"></line></svg>'

    if role == "ROLE_ADMIN":
        eyebrow = "ADMIN WORKSPACE"
        links_html = (
            _item("/Admin_Panel", "admin", "Admin dashboard", svg_admin)
            + _item("/Dashboard", "dashboard", "Overview", "")
            + '<div class="workspace-divider"></div>'
            + _item("/Profile", "profile", "Profile & settings", svg_prof)
            + '<div class="workspace-divider"></div>'
            + _item("/Login_Register", "auth", "Switch account", svg_auth)
        )
    elif role == "ROLE_DOCTOR":
        eyebrow = "DOCTOR WORKSPACE"
        links_html = (
            _item("/Dashboard", "dashboard", "Doctor dashboard", "")
            + '<div class="workspace-divider"></div>'
            + _item("/Appointments", "appointments", "Appointments & Visits", svg_apt)
            + _item("/Medical_Reports", "reports", "Reports", svg_rep)
            + _item("/Profile", "profile", "Doctor profile", svg_prof)
            + '<div class="workspace-divider"></div>'
            + _item("/Login_Register", "auth", "Switch account", svg_auth)
        )
    else:
        eyebrow = "PATIENT WORKSPACE"
        links_html = (
            _item("/Dashboard", "dashboard", "Dashboard", "")
            + '<div class="workspace-divider"></div>'
            + _item("/AI_Chatbot", "chat", "AI assistant", svg_chat)
            + _item("/Medical_Reports", "reports", "Reports", svg_rep)
            + _item("/Medications", "medications", "Medications", svg_med)
            + _item("/Appointments", "appointments", "Appointments", svg_apt)
            + _item("/Profile", "profile", "Profile", svg_prof)
            + '<div class="workspace-divider"></div>'
            + _item("/Login_Register", "auth", "Switch account", svg_auth)
        )

    sidebar_html = (
        '<div class="workspace-sidebar">'
        f'<div class="workspace-eyebrow">{eyebrow}</div>'
        f'{links_html}'
        '</div>'
    )
    st.markdown(sidebar_html, unsafe_allow_html=True)
