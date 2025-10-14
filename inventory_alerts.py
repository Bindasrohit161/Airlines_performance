def show_page(params):
    '''
    Displays production and inventory alerts with clean business-language notifications
    '''
    ########################################################################
    # imports and setup
    ########################################################################    
    from utils.notebookhelpers.helpers import da_helper, Helpers
    
    import streamlit as st
    import pandas as pd
    import base64
    
    # Setup context
    context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())
    
    # Custom CSS for styling
    st.markdown("""
    <style>
    .main-title {font-size: 28px; font-weight: bold; margin-bottom: 30px; color: #1E3D59;}
    .section-title {font-size: 22px; font-weight: bold; margin-top: 25px; margin-bottom: 15px; color: #2E5266;}
    .alert-box {
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
        border-left: 5px solid;
    }
    .critical-alert {
        background-color: #ffebee;
        border-color: #f44336;
        color: #b71c1c;
    }
    .warning-alert {
        background-color: #fff3e0;
        border-color: #ff9800;
        color: #e65100;
    }
    .info-alert {
        background-color: #e3f2fd;
        border-color: #2196f3;
        color: #0d47a1;
    }
    .alert-header {
        font-weight: bold;
        font-size: 16px;
        margin-bottom: 8px;
    }
    .alert-detail {
        font-size: 14px;
        line-height: 1.5;
        color: #333;
    }
    .metric-card {
        background-color: #f5f5f5;
        padding: 15px;
        border-radius: 8px;
        text-align: center;
        margin: 10px 0;
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
        color: #1E3D59;
    }
    .metric-label {
        font-size: 14px;
        color: #666;
        margin-top: 5px;
    }
    .download-btn {
        display: inline-block; 
        padding: 8px 15px; 
        background-color: #4CAF50; 
        color: white; 
        text-decoration: none; 
        border-radius: 4px; 
        margin-top: 10px; 
        font-size: 14px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    ########################################################################
    # Helper functions
    ########################################################################
    
    @st.cache_data(ttl=3600)
    def load_data(dataset_name):
        """Load dataset with caching"""
        try:
            file_path = da_helper.get_artifact(
                    artifact_id='DataApp', 
                    artifact_name=f'{dataset_name}.csv'
                )
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            st.error(f"Error loading {dataset_name}: {str(e)}")
            return None
    
    def create_download_link(df, filename):
        """Create a download link for a dataframe"""
        csv = df.to_csv(index=False)
        b64 = base64.b64encode(csv.encode()).decode()
        href = f'<a href="data:file/csv;base64,{b64}" download="{filename}.csv" class="download-btn">📥 Download Full Report</a>'
        return href
    
    def format_number(num):
        """Format numbers with thousand separators"""
        if pd.isna(num):
            return "0"
        if isinstance(num, (int, float)):
            if num >= 1000:
                return f"{num:,.0f}"
            elif num < 10:
                return f"{num:.1f}"
            else:
                return f"{num:.0f}"
        return str(num)
    
    def create_production_alert(row):
        """Create business-friendly production alerts"""
        alerts = []
        bar_name = row['barName']
        
        # Check each month for production needs
        months = ['october', 'november', 'december']
        month_names = {'october': 'October', 'november': 'November', 'december': 'December'}
        
        for month in months:
            need_col = f'{month}Need'
            if need_col in row and row[need_col] > 0:
                need = format_number(row[need_col])
                alerts.append(f"• {month_names[month]}: Produce {need} units to meet demand")
        
        if alerts:
            total_need = format_number(row.get('totalProductionNeeded', 0))
            return {
                'bar': bar_name,
                'severity': 'warning' if row.get('totalProductionNeeded', 0) < 5000 else 'critical',
                'summary': f"Production needed for {bar_name}",
                'details': alerts,
                'total': f"Total 3-month production requirement: {total_need} units"
            }
        return None
    
    def create_ingredient_alert(row):
        """Create business-friendly ingredient alerts"""
        action = row.get('Action_Needed', '')
        if action and action != 'Sufficient':
            ingredient = row['ingredient']
            
            # Parse the action message for cleaner display
            if 'Order' in action:
                # Extract quantity from action message
                import re
                match = re.search(r'Order ([\d.]+) lbs', action)
                if match:
                    qty = float(match.group(1))
                    formatted_qty = format_number(qty)
                    
                    # Determine urgency based on timeline
                    urgency = 'URGENT' if 'October' in action else 'SOON'
                    
                    return {
                        'ingredient': ingredient,
                        'severity': 'critical',
                        'summary': f"{urgency}: Order {formatted_qty} lbs of {ingredient}",
                        'details': [
                            f"• Current inventory: {format_number(row.get('Total_OnHand', 0))} lbs",
                            f"• October requirement: {format_number(row.get('october_Need', 0))} lbs",
                            f"• 3-month total requirement: {format_number(row.get('Total_Need_3mo', 0))} lbs"
                        ],
                        'action': action
                    }
        return None
    
    def create_packaging_alert(row, pack_type='single'):
        """Create business-friendly packaging alerts"""
        action = row.get('Action_Needed', '')
        if action and action != 'Sufficient':
            bar_name = row['bar_name']
            packaging_item = row.get('packaging_item', 'Packaging')
            
            if pack_type == 'multi':
                unit = 'boxes'
                need_cols = ['october_Boxes_Need', 'november_Boxes_Need', 'december_Boxes_Need']
                total_col = 'Total_Boxes_Need_3mo'
            else:
                unit = 'units'
                need_cols = ['october_Need', 'november_Need', 'december_Need']
                total_col = 'Total_Need_3mo'
            
            details = []
            for col, month in zip(need_cols, ['October', 'November', 'December']):
                if col in row and row[col] > 0:
                    details.append(f"• {month}: {format_number(row[col])} {unit} needed")
            
            if details:
                return {
                    'bar': bar_name,
                    'packaging': packaging_item,
                    'severity': 'warning',
                    'summary': f"Packaging shortage for {bar_name}",
                    'details': details,
                    'total': f"Total 3-month requirement: {format_number(row.get(total_col, 0))} {unit}"
                }
        return None
    
    def display_alert(alert, alert_type='general'):
        """Display a formatted alert box"""
        severity_class = {
            'critical': 'critical-alert',
            'warning': 'warning-alert',
            'info': 'info-alert'
        }.get(alert.get('severity', 'info'), 'info-alert')
        
        icon = {
            'critical': '🚨',
            'warning': '⚠️',
            'info': 'ℹ️'
        }.get(alert.get('severity', 'info'), 'ℹ️')
        
        st.markdown(f"""
        <div class="alert-box {severity_class}">
            <div class="alert-header">{icon} {alert['summary']}</div>
            <div class="alert-detail">
                {'<br>'.join(alert.get('details', []))}
                {f"<br><strong>{alert.get('total', '')}</strong>" if alert.get('total') else ''}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    ########################################################################
    # UI Layout
    ########################################################################
    
    # Main title
    st.markdown("<div class='main-title'>🏭 Production & Inventory Alert Dashboard</div>", unsafe_allow_html=True)
    
    # Create tabs for different alert categories
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "🏭 Production Alerts", 
        "🥜 Ingredient Alerts", 
        "📦 Single Pack Alerts", 
        "📦 Multi-Pack Alerts"
    ])
    
    # Load all data
    production_data = load_data("production_gap")
    ingredient_data = load_data("Ingredient_needs")
    single_pack_data = load_data("single_pack_forecast")
    multi_pack_data = load_data("multi_pack_forecast")
    
    # Tab 1: Overview
    with tab1:
        st.markdown("<div class='section-title'>Executive Summary</div>", unsafe_allow_html=True)
        
        # Collect all alerts
        all_alerts = {
            'production': [],
            'ingredients': [],
            'single_pack': [],
            'multi_pack': []
        }
        
        # Process production alerts
        if production_data is not None:
            for _, row in production_data.iterrows():
                if row.get('totalProductionNeeded', 0) > 0:
                    alert = create_production_alert(row)
                    if alert:
                        all_alerts['production'].append(alert)
        
        # Process ingredient alerts
        if ingredient_data is not None:
            for _, row in ingredient_data.iterrows():
                alert = create_ingredient_alert(row)
                if alert:
                    all_alerts['ingredients'].append(alert)
        
        # Process packaging alerts
        if single_pack_data is not None:
            for _, row in single_pack_data.iterrows():
                alert = create_packaging_alert(row, 'single')
                if alert:
                    all_alerts['single_pack'].append(alert)
        
        if multi_pack_data is not None:
            for _, row in multi_pack_data.iterrows():
                alert = create_packaging_alert(row, 'multi')
                if alert:
                    all_alerts['multi_pack'].append(alert)
        
        # Display summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{len(all_alerts['production'])}</div>
                <div class="metric-label">Production Alerts</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{len(all_alerts['ingredients'])}</div>
                <div class="metric-label">Ingredient Alerts</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{len(all_alerts['single_pack'])}</div>
                <div class="metric-label">Single Pack Alerts</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{len(all_alerts['multi_pack'])}</div>
                <div class="metric-label">Multi-Pack Alerts</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Display critical alerts summary
        st.markdown("<div class='section-title'>⚡ Critical Actions Required</div>", unsafe_allow_html=True)
        
        critical_count = 0
        for alert_list in all_alerts.values():
            for alert in alert_list:
                if alert.get('severity') == 'critical':
                    display_alert(alert)
                    critical_count += 1
        
        if critical_count == 0:
            st.success("✅ No critical alerts at this time")
    
    # Tab 2: Production Alerts
    with tab2:
        st.markdown("<div class='section-title'>Production Requirements</div>", unsafe_allow_html=True)
        
        if production_data is not None and len(all_alerts['production']) > 0:
            st.info(f"📌 {len(all_alerts['production'])} products require production in the next 3 months")
            
            for alert in sorted(all_alerts['production'], 
                              key=lambda x: x.get('severity') == 'critical', 
                              reverse=True):
                display_alert(alert)
            
            # Add download link for production data
            production_alerts_df = production_data[production_data['totalProductionNeeded'] > 0]
            st.markdown(create_download_link(production_alerts_df, "production_alerts"), 
                       unsafe_allow_html=True)
        else:
            st.success("✅ No production alerts - All products have sufficient inventory")
    
    # Tab 3: Ingredient Alerts
    with tab3:
        st.markdown("<div class='section-title'>Ingredient Procurement Requirements</div>", 
                   unsafe_allow_html=True)
        
        if ingredient_data is not None and len(all_alerts['ingredients']) > 0:
            st.warning(f"🛒 {len(all_alerts['ingredients'])} ingredients need immediate ordering")
            
            for alert in all_alerts['ingredients']:
                display_alert(alert)
            
            # Add download link for ingredient alerts
            ingredient_alerts_df = ingredient_data[ingredient_data['Action_Needed'] != 'Sufficient']
            st.markdown(create_download_link(ingredient_alerts_df, "ingredient_alerts"), 
                       unsafe_allow_html=True)
        else:
            st.success("✅ All ingredients are sufficiently stocked")
    
    # Tab 4: Single Pack Alerts
    with tab4:
        st.markdown("<div class='section-title'>Single Bar Packaging Requirements</div>", 
                   unsafe_allow_html=True)
        
        if single_pack_data is not None and len(all_alerts['single_pack']) > 0:
            st.info(f"📦 {len(all_alerts['single_pack'])} single pack items need attention")
            
            for alert in all_alerts['single_pack']:
                display_alert(alert)
            
            # Add download link
            single_alerts_df = single_pack_data[single_pack_data['Action_Needed'] != 'Sufficient']
            st.markdown(create_download_link(single_alerts_df, "single_pack_alerts"), 
                       unsafe_allow_html=True)
        else:
            st.success("✅ All single bar packaging is sufficiently stocked")
    
    # Tab 5: Multi-Pack Alerts
    with tab5:
        st.markdown("<div class='section-title'>Multi-Pack Packaging Requirements</div>", 
                   unsafe_allow_html=True)
        
        if multi_pack_data is not None and len(all_alerts['multi_pack']) > 0:
            st.info(f"📦 {len(all_alerts['multi_pack'])} multi-pack items need attention")
            
            for alert in all_alerts['multi_pack']:
                display_alert(alert)
            
            # Add download link
            multi_alerts_df = multi_pack_data[multi_pack_data['Action_Needed'] != 'Sufficient']
            st.markdown(create_download_link(multi_alerts_df, "multi_pack_alerts"), 
                       unsafe_allow_html=True)
        else:
            st.success("✅ All multi-pack packaging is sufficiently stocked")