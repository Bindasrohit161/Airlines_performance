# ============================================================================
# ULTRA-SIMPLE VERSION - MINIMAL CODE
# ============================================================================

from utils.notebookhelpers.helpers import Helpers
import pandas as pd

# Initialize
context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

# Load all datasets at once
datasets = ['bar_calc_Ingredients', 'Ingredient Forecast', 'multyPackForecast', 
            'production_gap', 'single_packForecast']
dfs = {name: Helpers.getEntityData(context, name) for name in datasets}

# Merge all on production_gap base
master = dfs['production_gap'].copy()
for name, df in dfs.items():
    if name != 'production_gap' and 'bar_name' in df.columns:
        master = master.merge(df, on='bar_name', how='left', suffixes=('', f'_{name}'))

# Add priority (higher number = higher priority)
master['priority'] = (master['totalProductionNeeded'] > 0) * 10 - master['onHand'] / 1000

# Sort and save
output_df_1 = master.sort_values('priority', ascending=False)
Helpers.save_output_dataset(context, 'final_data', output_df_1)