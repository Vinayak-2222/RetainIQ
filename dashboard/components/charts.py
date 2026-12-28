
import plotly.express as px
import streamlit as st

from utils.constants import COLORS


CHART_PALETTE = [
    "#0F766E",
    "#2563EB",
    "#F59E0B",
    "#7C3AED",
    "#DC2626",
    "#64748B",
    "#0891B2",
    "#16A34A",
]


def style_chart(fig, height=380):
    """Apply consistent styling to Plotly charts."""

    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(
            family="Arial, sans-serif",
            size=13,
            color=COLORS["text"],
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=20, r=20, t=60, b=30),
        title_font=dict(size=18),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=13,
        ),
        colorway=CHART_PALETTE,
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E2E8F0",
        automargin=True,
    )

    fig.update_yaxes(
        gridcolor="#E2E8F0",
        automargin=True,
    )

    return fig


def line_chart(
    df, x, y, title,
    color=None, height=380,
    labels=None,
):
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        markers=True,
        labels=labels,
        color_discrete_sequence=CHART_PALETTE,
    )

    return style_chart(fig, height)


def bar_chart(
    df, x, y, title,
    color=None, orientation="v",
    height=380, labels=None,
    color_map=None,
):
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        orientation=orientation,
        title=title,
        labels=labels,
        color_discrete_sequence=CHART_PALETTE,
        color_discrete_map=color_map,
    )

    return style_chart(fig, height)


def donut_chart(
    df, names, values, title,
    color_map=None, height=380,
):
    fig = px.pie(
        df,
        names=names,
        values=values,
        color=names,
        title=title,
        hole=0.60,
        color_discrete_sequence=CHART_PALETTE,
        color_discrete_map=color_map,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
    )

    return style_chart(fig, height)


def display_chart(fig, key=None):
    """Render an interactive Plotly chart."""

    st.plotly_chart(
        fig,
        width="stretch",
        key=key,
        config={
            "displaylogo": False,
            "responsive": True,
        },
    )
