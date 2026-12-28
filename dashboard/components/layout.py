
import streamlit as st

from utils.constants import (
    APP_NAME,
    APP_VERSION,
    ASSETS_DIR,
    REFERENCE_DATE,
    PREDICTION_HORIZON,
)


def load_custom_css():
    """Apply the application's custom styling."""

    css_path = ASSETS_DIR / "styles.css"

    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True,
        )


def render_sidebar():
    """Display application branding."""

    with st.sidebar:
        st.markdown(
            """
            <div class="retainiq-brand">RetainIQ</div>
            <div class="retainiq-subtitle">
                CUSTOMER INTELLIGENCE PLATFORM
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(f"Historical snapshot: {REFERENCE_DATE}")
        st.caption(f"Prediction horizon: {PREDICTION_HORIZON} days")
        st.caption("Currency: GBP (£)")
        st.divider()


def render_page_header(title, description):
    """Display a consistent page heading."""

    st.title(title)
    st.caption(description)
    st.divider()


def render_footer():
    """Display application footer."""

    st.markdown(
        f"""
        <div class="retainiq-footer">
            {APP_NAME} v{APP_VERSION}
            | Customer Intelligence & Retention Analytics
            | Historical retail data
        </div>
        """,
        unsafe_allow_html=True,
    )
