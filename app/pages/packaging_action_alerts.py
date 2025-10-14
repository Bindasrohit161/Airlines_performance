def show_page(params):
    '''
    Displays action alerts for ingredients, single packs, and multi-packs
    based on DataApp artifact datasets. Excludes 'Sufficient' items.
    '''
    ########################################################################
    # imports and setup
    ########################################################################    
    from utils.notebookhelpers.helpers import da_helper, Helpers

    import streamlit as st
    import pandas as pd

    # Setup context
    context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

    # Custom CSS for clean alert presentation
    st.markdown(
        """
        <style>
        .main-title {font-size: 24px; font-weight: bold; margin-bottom: 20px; color: #1E3D59;}
        .section-title {font-size: 20px; font-weight: bold; margin-top: 12px; margin-bottom: 8px; color: #2E5266;}
        .alert-item {background: #fff; border: 1px solid #e6e6e6; border-left: 6px solid #e55353; padding: 10px 12px; margin: 8px 0; border-radius: 6px;}
        .alert-item .hdr {font-weight: 700; color: #1E3D59;}
        .alert-item .sub {color: #4a5568; font-size: 14px; margin-top: 2px;}
        .pill {display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; margin-left: 8px; background: #fde8e8; color: #9b1c1c;}
        .ok {border-left-color: #2fb344;}
        .count {color: #2E5266; font-size: 13px; margin-bottom: 12px;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    ########################################################################
    # Helper functions
    ########################################################################

    @st.cache_data(ttl=3600)
    def load_data(dataset_name):
        """Load dataset from DataApp artifact with caching"""
        file_path = da_helper.get_artifact(
            artifact_id='DataApp', 
            artifact_name=f'{dataset_name}.csv'
        )
        return pd.read_csv(file_path)

    def get_action_rows(df, action_col='Action_Needed'):
        if df is None or df.empty:
            return df
        # Normalize column names used downstream
        df = df.copy()
        # Keep only rows where action is not 'Sufficient' and not NA
        if action_col not in df.columns:
            return pd.DataFrame(columns=df.columns)
        mask = df[action_col].fillna('').astype(str).str.strip().str.lower() != 'sufficient'
        return df[mask]

    def _alert_card_html(row, name_cols):
        """Return HTML for a single alert card."""
        primary_parts = []
        for col_name in name_cols:
            if col_name in row and pd.notnull(row[col_name]):
                primary_parts.append(str(row[col_name]))
        primary = ' • '.join(primary_parts) if primary_parts else 'Item'
        action_text = str(row.get('Action_Needed', '')).strip()
        return (
            f"""
            <div class='alert-item'>
                <div class='hdr'>{primary}<span class='pill'>Action Needed</span></div>
                <div class='sub'>{action_text}</div>
            </div>
            """
        )

    def render_alerts(df, title, name_cols, num_cols: int = 4):
        st.markdown(f"<div class='section-title'>{title}</div>", unsafe_allow_html=True)
        if df is None or df.empty:
            st.info("No action needed.")
            return

        st.markdown(f"<div class='count'>{len(df)} items need action</div>", unsafe_allow_html=True)

        # Render cards in a responsive grid (num_cols cards per row)
        total_rows = len(df)
        for start in range(0, total_rows, num_cols):
            cols = st.columns(num_cols)
            for offset, col in enumerate(cols):
                idx = start + offset
                if idx >= total_rows:
                    break
                row = df.iloc[idx]
                col.markdown(_alert_card_html(row, name_cols), unsafe_allow_html=True)

    ########################################################################
    # UI Layout
    ########################################################################

    st.markdown("<div class='main-title'>Production & Packaging Action Alerts</div>", unsafe_allow_html=True)

    # Load datasets
    try:
        ingredients_df = load_data('Ingredient_needs')
    except Exception as e:
        ingredients_df = None
        st.error(f"Error loading Ingredient_needs: {e}")

    try:
        single_df = load_data('single_pack_forecast')
    except Exception as e:
        single_df = None
        st.error(f"Error loading single_pack_forecast: {e}")

    try:
        multi_df = load_data('multi_pack_forecast')
    except Exception as e:
        multi_df = None
        st.error(f"Error loading multi_pack_forecast: {e}")

    # Filter to only action-needed rows
    ingredients_actions = get_action_rows(ingredients_df, action_col='Action_Needed')
    single_actions = get_action_rows(single_df, action_col='Action_Needed')
    multi_actions = get_action_rows(multi_df, action_col='Action_Needed')

    # Render sections
    render_alerts(ingredients_actions, 'Ingredient Alerts', name_cols=['ingredient'])
    render_alerts(single_actions, 'Single Pack Alerts', name_cols=['bar_name', 'packaging_item'])
    render_alerts(multi_actions, 'Multi-Pack Alerts', name_cols=['bar_name', 'packaging_item'])
