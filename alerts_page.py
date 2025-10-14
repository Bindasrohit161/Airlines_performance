def show_page(params):
    """
    Alerts-only view for Packaging and Ingredient needs.
    Reads datasets from the DataApp artifact and displays concise business-language
    alerts for any row where Action_Needed is not 'Sufficient'.
    """
    ########################################################################
    # imports and setup
    ########################################################################
    from utils.notebookhelpers.helpers import da_helper, Helpers

    import streamlit as st
    import pandas as pd
    import base64

    # Setup context (kept for parity with reference)
    context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

    # Custom CSS for styling
    st.markdown(
        """
        <style>
        .main-title {font-size: 24px; font-weight: bold; margin-bottom: 20px; color: #1E3D59;}
        .section-title {font-size: 20px; font-weight: bold; margin-top: 20px; margin-bottom: 10px; color: #2E5266;}
        .alert-card {background: #FFF8E1; border: 1px solid #FFE082; border-radius: 8px; padding: 12px 14px; margin: 8px 0;}
        .alert-title {font-weight: 700; color: #6D4C41;}
        .alert-body {color: #4E342E;}
        .pill {display:inline-block; padding:2px 8px; border-radius:999px; font-size:12px; margin-left:8px; background:#FFECB3; color:#5D4037;}
        .muted {color:#6B7280; font-size:13px;}
        .download-btn {display: inline-block; padding: 5px 10px; background-color: #4CAF50; color: white;
                       text-decoration: none; border-radius: 4px; margin-top: 10px; font-size: 12px;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    ########################################################################
    # Helper functions
    ########################################################################

    @st.cache_data(ttl=3600)
    def load_data(dataset_name):
        """Load dataset from DataApp artifact with caching."""
        try:
            file_path = da_helper.get_artifact(
                artifact_id='DataApp',
                artifact_name=f'{dataset_name}.csv',
            )
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            st.error(f"Error loading {dataset_name}: {str(e)}")
            return None

    def create_download_link(df: pd.DataFrame, filename: str) -> str:
        """Create a download link for a dataframe (CSV)."""
        csv = df.to_csv(index=False)
        b64 = base64.b64encode(csv.encode()).decode()
        href = f'<a href="data:file/csv;base64,{b64}" download="{filename}.csv" class="download-btn">Download CSV</a>'
        return href

    def normalize_action(value: object) -> str:
        text = '' if pd.isna(value) else str(value)
        return text.strip()

    def is_actionable(value: object) -> bool:
        text = normalize_action(value)
        if text == '':
            return False
        return text.lower() != 'sufficient'

    def render_alert(title: str, action: str, subtitle: str = None):
        """Render a stylized alert card."""
        st.markdown(
            f"""
            <div class='alert-card'>
              <div class='alert-title'>⚠️ {title} <span class='pill'>Action Needed</span></div>
              <div class='alert-body'>{action}</div>
              {f"<div class='muted'>{subtitle}</div>" if subtitle else ''}
            </div>
            """,
            unsafe_allow_html=True,
        )

    def build_ing_ingredient_alerts(df: pd.DataFrame):
        actionable = df[df['Action_Needed'].apply(is_actionable)] if 'Action_Needed' in df.columns else pd.DataFrame()
        count = len(actionable)
        st.metric("Ingredient Alerts", count)
        if count == 0:
            st.success("No ingredient alerts. All items are sufficient.")
            return
        for _, row in actionable.iterrows():
            ingredient_name = row.get('ingredient', 'Unknown Ingredient')
            action_text = normalize_action(row.get('Action_Needed'))
            subtitle_bits = []
            if 'october_Need' in row and not pd.isna(row['october_Need']):
                subtitle_bits.append(f"Oct need: {row['october_Need']}")
            if 'november_Need' in row and not pd.isna(row['november_Need']):
                subtitle_bits.append(f"Nov need: {row['november_Need']}")
            if 'december_Need' in row and not pd.isna(row['december_Need']):
                subtitle_bits.append(f"Dec need: {row['december_Need']}")
            subtitle = " · ".join(subtitle_bits) if subtitle_bits else None
            render_alert(title=f"Ingredient — {ingredient_name}", action=action_text, subtitle=subtitle)

        # Optional download of actionable subset
        st.markdown(create_download_link(actionable, "ingredient_alerts"), unsafe_allow_html=True)

    def build_single_pack_alerts(df: pd.DataFrame):
        actionable = df[df['Action_Needed'].apply(is_actionable)] if 'Action_Needed' in df.columns else pd.DataFrame()
        count = len(actionable)
        st.metric("Single Pack Alerts", count)
        if count == 0:
            st.success("No single-pack alerts. All items are sufficient.")
            return
        for _, row in actionable.iterrows():
            bar = str(row.get('bar_name', 'Unknown Bar') or 'Unknown Bar')
            pkg_raw = row.get('packaging_item', '')
            pkg = str(pkg_raw if pd.notna(pkg_raw) else '').strip()
            label = f"{bar}{f' — {pkg}' if pkg else ''}"
            action_text = normalize_action(row.get('Action_Needed'))
            subtitle_bits = []
            if 'october_Need' in row and not pd.isna(row['october_Need']):
                subtitle_bits.append(f"Oct need: {int(row['october_Need'])}")
            if 'november_Need' in row and not pd.isna(row['november_Need']):
                subtitle_bits.append(f"Nov need: {int(row['november_Need'])}")
            if 'december_Need' in row and not pd.isna(row['december_Need']):
                subtitle_bits.append(f"Dec need: {int(row['december_Need'])}")
            subtitle = " · ".join(subtitle_bits) if subtitle_bits else None
            render_alert(title=f"Single Pack — {label}", action=action_text, subtitle=subtitle)

        st.markdown(create_download_link(actionable, "single_pack_alerts"), unsafe_allow_html=True)

    def build_multi_pack_alerts(df: pd.DataFrame):
        actionable = df[df['Action_Needed'].apply(is_actionable)] if 'Action_Needed' in df.columns else pd.DataFrame()
        count = len(actionable)
        st.metric("Multi-Pack Alerts", count)
        if count == 0:
            st.success("No multi-pack alerts. All items are sufficient.")
            return
        for _, row in actionable.iterrows():
            bar = str(row.get('bar_name', 'Unknown Bar') or 'Unknown Bar')
            pkg_raw = row.get('packaging_item', '')
            pkg = str(pkg_raw if pd.notna(pkg_raw) else '').strip()
            pack_size_raw = row.get('pack_size', None)
            size_suffix = ''
            if pack_size_raw is not None and pd.notna(pack_size_raw) and str(pack_size_raw).strip() != '':
                try:
                    size_suffix = f" ({int(float(pack_size_raw))}-pack)"
                except (ValueError, TypeError):
                    size_suffix = ''
            label = f"{bar}{f' — {pkg}' if pkg else ''}{size_suffix}"
            action_text = normalize_action(row.get('Action_Needed'))
            subtitle_bits = []
            if 'october_Boxes_Need' in row and not pd.isna(row['october_Boxes_Need']):
                subtitle_bits.append(f"Oct boxes: {int(row['october_Boxes_Need'])}")
            if 'november_Boxes_Need' in row and not pd.isna(row['november_Boxes_Need']):
                subtitle_bits.append(f"Nov boxes: {int(row['november_Boxes_Need'])}")
            if 'december_Boxes_Need' in row and not pd.isna(row['december_Boxes_Need']):
                subtitle_bits.append(f"Dec boxes: {int(row['december_Boxes_Need'])}")
            subtitle = " · ".join(subtitle_bits) if subtitle_bits else None
            render_alert(title=f"Multi-Pack — {label}", action=action_text, subtitle=subtitle)

        st.markdown(create_download_link(actionable, "multi_pack_alerts"), unsafe_allow_html=True)

    ########################################################################
    # UI Layout
    ########################################################################

    st.markdown("<div class='main-title'>Alerts — Packaging & Ingredient Needs</div>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Ingredients", "Single Pack", "Multi-Pack"])

    with tab1:
        st.markdown("<div class='section-title'>Ingredient Alerts</div>", unsafe_allow_html=True)
        ing_df = load_data('Ingredient_needs')
        if ing_df is not None:
            build_ing_ingredient_alerts(ing_df)

    with tab2:
        st.markdown("<div class='section-title'>Single Pack Alerts</div>", unsafe_allow_html=True)
        single_df = load_data('single_pack_forecast')
        if single_df is not None:
            build_single_pack_alerts(single_df)

    with tab3:
        st.markdown("<div class='section-title'>Multi-Pack Alerts</div>", unsafe_allow_html=True)
        multi_df = load_data('multi_pack_forecast')
        if multi_df is not None:
            build_multi_pack_alerts(multi_df)
