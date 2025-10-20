# ============================================================================
# SIMPLIFIED DATA CONSOLIDATION - CLEAN & CONCISE
# ============================================================================

# 1. IMPORTS
from utils.notebookhelpers.helpers import Helpers
import pandas as pd

# 2. INITIALIZE
context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

# 3. LOAD DATA (5 datasets)
data = {
    'ingredients': Helpers.getEntityData(context, 'bar_calc_Ingredients'),
    'ingredient_forecast': Helpers.getEntityData(context, 'Ingredient Forecast'),
    'multi_pack': Helpers.getEntityData(context, 'multyPackForecast'),
    'production': Helpers.getEntityData(context, 'production_gap'),
    'single_pack': Helpers.getEntityData(context, 'single_packForecast')
}

# 4. BUILD MASTER DATAFRAME
# Start with production gap as base
master = data['production'].copy()

# Merge ingredients (if available)
if 'bar_name' in data['ingredients'].columns:
    master = master.merge(data['ingredients'], on='bar_name', how='left')

# Merge packaging data
for pack_type, df in [('single_pack', data['single_pack']), 
                       ('multi_pack', data['multi_pack'])]:
    if 'bar_name' in df.columns:
        # Rename columns to avoid conflicts
        df_renamed = df.add_prefix(f'{pack_type}_')
        df_renamed.rename(columns={f'{pack_type}_bar_name': 'bar_name'}, inplace=True)
        master = master.merge(df_renamed, on='bar_name', how='left')

# 5. CALCULATE KEY METRICS
# Total forecast
master['total_forecast'] = (master['forecastOctober'] + 
                            master['forecastNovember'] + 
                            master['forecastDecember'])

# Inventory coverage (months)
master['coverage_months'] = master['onHand'] / (master['total_forecast'] / 3)
master['coverage_months'] = master['coverage_months'].fillna(float('inf'))

# Priority score (simplified: based on production need and coverage)
master['priority'] = (
    (master['totalProductionNeeded'] > 0).astype(int) * 2 +  # Need production? +2
    (master['coverage_months'] < 1).astype(int) * 3 +        # Less than 1 month? +3
    (master['coverage_months'] < 2).astype(int) * 1          # Less than 2 months? +1
)

# 6. SORT BY PRIORITY
master = master.sort_values('priority', ascending=False)

# 7. SAVE OUTPUT
output_df_1 = master
Helpers.save_output_dataset(context=context, 
                           output_name='master_production_data', 
                           data_frame=output_df_1)

# 8. DISPLAY SUMMARY
print(f"✅ Consolidated {len(master)} bars")
print(f"📊 Columns: {master.shape[1]}")
print(f"🎯 Top priority: {master.iloc[0]['bar_name'] if len(master) > 0 else 'N/A'}")