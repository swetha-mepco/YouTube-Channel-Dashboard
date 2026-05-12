"""
Task 16: Reports & Exports
==========================
Run Method Version
"""

import sys
import os
import json
import io
from datetime import datetime

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

import streamlit as st
import pandas as pd
import plotly.express as px
import openpyxl

from openpyxl.styles import (
    Font,
    Alignment,
)

from reportlab.lib.pagesizes import letter

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image,
)

from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)

from reportlab.lib import colors
from reportlab.lib.units import inch

from PIL import Image as PILImage

import matplotlib.pyplot as plt

from database.db import get_session
from sqlalchemy import text

from analytics_queries import (
    get_filtered_videos,
    get_channel_metrics,
    get_leaderboard,
)

# ============================================================
# Templates Storage
# ============================================================
TEMPLATES_FILE = "report_templates.json"

if os.path.exists(TEMPLATES_FILE):

    with open(TEMPLATES_FILE, "r") as f:
        templates = json.load(f)

else:
    templates = {}


# ============================================================
# Save Templates
# ============================================================
def save_templates():

    with open(TEMPLATES_FILE, "w") as f:
        json.dump(templates, f, indent=2)


# ============================================================
# Get Channels
# ============================================================
def get_all_channels():

    session = get_session()

    query = text(
        """
        SELECT channel_uid, name
        FROM channels
        ORDER BY name
        """
    )

    result = session.execute(query).fetchall()

    session.close()

    return pd.DataFrame(
        result,
        columns=["channel_uid", "name"],
    )


# ============================================================
# Create PDF Report
# ============================================================
def create_pdf_report(
    title,
    data_sections,
    charts_paths,
    filename,
):

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
    )

    styles = getSampleStyleSheet()

    story = []

    # ========================================================
    # Title
    # ========================================================
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=24,
        spaceAfter=30,
        alignment=1,
    )

    story.append(
        Paragraph(
            f"<b>{title}</b>",
            title_style,
        )
    )

    story.append(
        Paragraph(
            f"<i>Generated: "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 20))

    # ========================================================
    # Tables
    # ========================================================
    for section_name, df in data_sections.items():

        if not df.empty:

            data = [df.columns.tolist()] + df.values.tolist()

            table = Table(data)

            table.setStyle(
                TableStyle(
                    [
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.grey,
                        ),
                        (
                            "TEXTCOLOR",
                            (0, 0),
                            (-1, 0),
                            colors.whitesmoke,
                        ),
                        (
                            "ALIGN",
                            (0, 0),
                            (-1, -1),
                            "CENTER",
                        ),
                        (
                            "FONTNAME",
                            (0, 0),
                            (-1, 0),
                            "Helvetica-Bold",
                        ),
                        (
                            "FONTSIZE",
                            (0, 0),
                            (-1, 0),
                            12,
                        ),
                        (
                            "BOTTOMPADDING",
                            (0, 0),
                            (-1, 0),
                            12,
                        ),
                        (
                            "BACKGROUND",
                            (0, 1),
                            (-1, -1),
                            colors.beige,
                        ),
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            1,
                            colors.black,
                        ),
                    ]
                )
            )

            story.append(
                Paragraph(
                    f"<b>{section_name}</b>",
                    styles["Heading2"],
                )
            )

            story.append(table)

            story.append(Spacer(1, 12))

    # ========================================================
    # Charts
    # ========================================================
    for chart_name, chart_path in charts_paths.items():

        if os.path.exists(chart_path):

            img = PILImage.open(chart_path)

            img_width, img_height = img.size

            story.append(
                Paragraph(
                    f"<b>{chart_name}</b>",
                    styles["Heading2"],
                )
            )

            story.append(
                Image(
                    chart_path,
                    width=6 * inch,
                    height=4 * inch,
                )
            )

            story.append(Spacer(1, 12))

    doc.build(story)

    return filename


# ============================================================
# MAIN RUN FUNCTION
# ============================================================
def run():

    # ========================================================
    # Page Header
    # ========================================================
    

    st.markdown("---")

    # ========================================================
    # Sidebar
    # ========================================================
    st.sidebar.title("⚙️ Report Builder")

    report_type = st.sidebar.selectbox(
        "Data Source",
        [
            "Filtered Videos (Task14)",
            "Channel Metrics (Task15)",
            "Leaderboard",
            "Custom",
        ],
    )

    # ========================================================
    # Channels
    # ========================================================
    channels_df = get_all_channels()

    if not channels_df.empty:

        channel_names = channels_df["name"].tolist()

    else:

        channel_names = []

    # ========================================================
    # Filters
    # ========================================================
    if report_type == "Filtered Videos (Task14)":

        search_query = st.sidebar.text_input(
            "Search",
            key="search_f",
        )

        view_ranges = st.sidebar.multiselect(
            "View Ranges",
            [
                "0-10k",
                "10k-100k",
                "100k-1M",
                "1M+",
            ],
            key="views_f",
        )

        filters = (
            {"search": search_query}
            if search_query
            else {}
        )

    elif report_type == "Channel Metrics (Task15)":

        selected_channels = st.sidebar.multiselect(
            "Channels",
            channel_names,
            max_selections=3,
            key="chans",
        )

    elif report_type == "Leaderboard":

        metric = st.sidebar.selectbox(
            "By Metric",
            [
                "subscribers",
                "total_video_views",
                "avg_engagement_rate",
            ],
            key="metric",
        )

    elif report_type == "Custom":

        custom_metrics = st.sidebar.multiselect(
            "Metrics",
            [
                "Filtered Videos",
                "Channel Metrics",
                "Leaderboard",
                "Monthly Trends",
            ],
            key="custom_metrics",
        )

        custom_charts = st.sidebar.multiselect(
            "Charts",
            [
                "Views Hist",
                "Engagement Scatter",
                "Trends",
                "Heatmap",
            ],
            key="custom_charts",
        )

    st.sidebar.markdown("---")

    # ========================================================
    # Load Data
    # ========================================================
    if report_type == "Filtered Videos (Task14)":

        df = get_filtered_videos(filters)

        if df.empty:

            st.warning("No data. Adjust filters.")

            return

        st.subheader("📋 Filtered Videos Table")

        st.dataframe(
            df[
                [
                    "title",
                    "channel_name",
                    "view_count",
                    "engagement_rate",
                ]
            ].head(20),
            use_container_width=True,
        )

        main_df = df

    elif report_type == "Channel Metrics (Task15)":

        if selected_channels:

            uids = channels_df[
                channels_df["name"].isin(
                    selected_channels
                )
            ]["channel_uid"].tolist()

            main_df = get_channel_metrics(uids)

        else:

            main_df = pd.DataFrame()

    elif report_type == "Leaderboard":

        main_df = get_leaderboard(metric)

    else:

        main_df = pd.DataFrame()

    # ========================================================
    # Charts Preview
    # ========================================================
    col1, col2 = st.columns(2)

    if (
        report_type
        in ["Filtered Videos (Task14)", "Custom"]
        and not main_df.empty
    ):

        with col1:

            fig1 = px.histogram(
                main_df,
                x="view_count",
                nbins=20,
                title="Views Distribution",
            )

            st.plotly_chart(
                fig1,
                use_container_width=True,
            )

        with col2:

            fig2 = px.scatter(
                main_df,
                x="view_count",
                y="engagement_rate",
                title="Engagement vs Views",
            )

            st.plotly_chart(
                fig2,
                use_container_width=True,
            )

    # ========================================================
    # Export Section
    # ========================================================
    st.subheader("📥 Export Options")

    col_csv, col_excel, col_pdf = st.columns(3)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M"
    )

    filename_base = (
        f"youtube_report_"
        f"{report_type.replace(' ', '_').lower()}_"
        f"{timestamp}"
    )

    # ========================================================
    # CSV Export
    # ========================================================
    with col_csv:

        csv = main_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📄 CSV",
            csv,
            f"{filename_base}.csv",
            "text/csv",
        )

    # ========================================================
    # Excel Export
    # ========================================================
    with col_excel:

        output = io.BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl",
        ) as writer:

            main_df.to_excel(
                writer,
                sheet_name="Data",
                index=False,
            )

            worksheet = writer.sheets["Data"]

            for col in worksheet.columns:

                max_len = max(
                    (
                        len(str(cell.value))
                        for cell in col
                    ),
                    default=10,
                )

                worksheet.column_dimensions[
                    col[0].column_letter
                ].width = min(max_len + 2, 50)

            header_font = Font(bold=True)

            for cell in worksheet[1]:

                cell.font = header_font

                cell.alignment = Alignment(
                    horizontal="center"
                )

        st.download_button(
            "📊 Excel",
            output.getvalue(),
            f"{filename_base}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    # ========================================================
    # PDF Export
    # ========================================================
    with col_pdf:

        if st.button("📄 Generate PDF Report"):

            chart_paths = {}

            try:

                if not main_df.empty:

                    # Histogram
                    plt.figure(figsize=(8, 4))

                    plt.hist(
                        main_df["view_count"]
                        if "view_count"
                        in main_df
                        else range(len(main_df)),
                        bins=20,
                    )

                    plt.title(
                        "Views Distribution"
                    )

                    plt.xlabel("View Count")

                    plt.ylabel("Frequency")

                    plt.savefig(
                        "views_hist.png",
                        dpi=100,
                        bbox_inches="tight",
                    )

                    plt.close()

                    chart_paths[
                        "Views Histogram"
                    ] = "views_hist.png"

                    # Scatter
                    if (
                        "engagement_rate"
                        in main_df.columns
                    ):

                        plt.figure(figsize=(8, 4))

                        plt.scatter(
                            main_df["view_count"],
                            main_df["engagement_rate"],
                            alpha=0.6,
                        )

                        plt.title(
                            "Engagement vs Views"
                        )

                        plt.xlabel(
                            "View Count"
                        )

                        plt.ylabel(
                            "Engagement Rate (%)"
                        )

                        plt.savefig(
                            "engagement_scatter.png",
                            dpi=100,
                            bbox_inches="tight",
                        )

                        plt.close()

                        chart_paths[
                            "Engagement Scatter"
                        ] = (
                            "engagement_scatter.png"
                        )

            except Exception as e:

                st.error(
                    f"Chart generation failed: {str(e)}"
                )

            # ====================================================
            # PDF Data
            # ====================================================
            data_sections = {
                "Main Data":
                    (
                        main_df[
                            [
                                "title",
                                "view_count",
                                "engagement_rate",
                            ]
                        ].head(10)
                    )
                    if "title" in main_df
                    else main_df.head(10)
            }

            pdf_file = create_pdf_report(
                "YouTube Analytics Report",
                data_sections,
                chart_paths,
                f"{filename_base}.pdf",
            )

            with open(pdf_file, "rb") as f:

                st.download_button(
                    "📥 Download PDF",
                    f.read(),
                    f"{filename_base}.pdf",
                    "application/pdf",
                )

            # Cleanup
            for path in chart_paths.values():

                if os.path.exists(path):

                    os.remove(path)

            if os.path.exists(pdf_file):

                os.remove(pdf_file)

    # ========================================================
    # Templates
    # ========================================================
    st.subheader(
        "⏰ Scheduled Report Templates"
    )

    template_name = st.text_input(
        "Template Name"
    )

    if st.button(
        "💾 Save Current as Template"
    ):

        config = {
            "report_type": report_type,
            "filters":
                st.session_state
                if "filters"
                in st.session_state
                else {},
            "selected_channels":
                selected_channels
                if "selected_channels"
                in locals()
                else [],
            "timestamp":
                datetime.now().isoformat(),
        }

        templates[template_name] = config

        save_templates()

        st.success(
            f"Saved template: {template_name}"
        )

    # ========================================================
    # Load Templates
    # ========================================================
    template_list = list(
        templates.keys()
    )

    selected_template = st.selectbox(
        "Load Template",
        [""] + template_list,
    )

    if selected_template:

        config = templates[
            selected_template
        ]

        st.json(config)

        if st.button(
            f"📤 Generate from Template: "
            f"{selected_template}"
        ):

            st.success(
                "Template applied! "
                "Regenerate exports above."
            )

    # ========================================================
    # Footer
    # ========================================================
    st.markdown("---")

    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
            <p>
                📊 YouTube Analytics Dashboard                
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )