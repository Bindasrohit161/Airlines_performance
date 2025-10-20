# ============================================================================
# PRODUCTION DATA CONSOLIDATION PIPELINE
# ============================================================================

# ----------------------------------------------------------------------------
# STEP 1: IMPORTS (cleaned and organized)
# ----------------------------------------------------------------------------
from utils.notebookhelpers.helpers import Helpers
import pandas as pd

# Initialize context
context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

# ----------------------------------------------------------------------------
# STEP 2: LOAD ALL DATA SOURCES
# ----------------------------------------------------------------------------
print("Loading data sources...")

# Load each dataset
bar_ingredients = Helpers.getEntityData(context, 'bar_calc_Ingredients')
ingredient_forecast = Helpers.getEntityData(context, 'Ingredient Forecast')
multi_pack_forecast = Helpers.getEntityData(context, 'multyPackForecast')
production_gap = Helpers.getEntityData(context, 'production_gap')
single_pack_forecast = Helpers.getEntityData(context, 'single_packForecast')

print(f"✓ Loaded {len([bar_ingredients, ingredient_forecast, multi_pack_forecast, production_gap, single_pack_forecast])} datasets")

# ----------------------------------------------------------------------------
# STEP 3: CONSOLIDATE DATA INTO MASTER DATAFRAME
# ----------------------------------------------------------------------------
print("\nConsolidating data...")

# Start with production gap as base
master_df = production_gap.copy()

# 3.1 - Add ingredient recipe data
if 'bar_name' in bar_ingredients.columns:
    master_df = master_df.merge(
        bar_ingredients[['bar_name', 'lbs_per_bar', 'ingredient_name']], 
        on='bar_name', 
        how='left'
    )
    print("✓ Added ingredient recipes")

# 3.2 - Add single packaging data
if 'bar_name' in single_pack_forecast.columns:
    single_cols = ['bar_name', 'packaging_item', 'Total_OnHand', 'Action_Needed']
    master_df = master_df.merge(
        single_pack_forecast[single_cols].rename(columns={
            'packaging_item': 'single_pack_item',
            'Total_OnHand': 'single_pack_onhand',
            'Action_Needed': 'single_pack_action'
        }),
        on='bar_name',
        how='left'
    )
    print("✓ Added single pack data")

# 3.3 - Add multi-pack packaging data  
if 'bar_name' in multi_pack_forecast.columns:
    multi_cols = ['bar_name', 'packaging_item', 'pack_size', 'Total_OnHand', 'Action_Needed']
    master_df = master_df.merge(
        multi_pack_forecast[multi_cols].rename(columns={
            'packaging_item': 'multi_pack_item',
            'Total_OnHand': 'multi_pack_onhand',
            'Action_Needed': 'multi_pack_action'
        }),
        on='bar_name',
        how='left'
    )
    print("✓ Added multi-pack data")

# ----------------------------------------------------------------------------
# STEP 4: ADD CALCULATED FIELDS
# ----------------------------------------------------------------------------
print("\nAdding calculated metrics...")

# 4.1 - Total 3-month forecast
master_df['total_3mo_forecast'] = (
    master_df['forecastOctober'] + 
    master_df['forecastNovember'] + 
    master_df['forecastDecember']
)

# 4.2 - Inventory coverage in months
master_df['inventory_coverage_months'] = master_df.apply(
    lambda x: x['onHand'] / (x['total_3mo_forecast'] / 3) 
    if x['total_3mo_forecast'] > 0 else float('inf'), 
    axis=1
)

# 4.3 - Priority scoring (0-10 scale)
def calculate_priority(row):
    score = 0
    
    # Production need score (0-3 points)
    if row['totalProductionNeeded'] > 10000:
        score += 3
    elif row['totalProductionNeeded'] > 5000:
        score += 2
    elif row['totalProductionNeeded'] > 0:
        score += 1
    
    # Inventory coverage score (0-3 points)
    if row['inventory_coverage_months'] < 1:
        score += 3
    elif row['inventory_coverage_months'] < 2:
        score += 2
    elif row['inventory_coverage_months'] < 3:
        score += 1
    
    # Packaging constraint score (0-4 points)
    if pd.notna(row.get('single_pack_action')) and 'Order' in str(row['single_pack_action']):
        score += 2
    if pd.notna(row.get('multi_pack_action')) and 'Order' in str(row['multi_pack_action']):
        score += 2
    
    return score

master_df['priority_score'] = master_df.apply(calculate_priority, axis=1)

# 4.4 - Priority level classification
master_df['priority_level'] = master_df['priority_score'].apply(
    lambda x: 'CRITICAL' if x >= 7 else 
              'HIGH' if x >= 4 else 
              'MEDIUM' if x >= 2 else 
              'LOW'
)

print("✓ Added priority scores and levels")
print("✓ Added inventory coverage metrics")

# ----------------------------------------------------------------------------
# STEP 5: SORT BY PRIORITY
# ----------------------------------------------------------------------------
master_df = master_df.sort_values('priority_score', ascending=False)
print(f"\n✓ Sorted {len(master_df)} bars by priority")

# ----------------------------------------------------------------------------
# STEP 6: SUMMARY STATISTICS
# ----------------------------------------------------------------------------
print("\n" + "="*60)
print("CONSOLIDATION SUMMARY")
print("="*60)
print(f"Total bars: {len(master_df)}")
print(f"Bars needing production: {(master_df['totalProductionNeeded'] > 0).sum()}")
print(f"Total production needed: {master_df['totalProductionNeeded'].sum():,.0f} bars")
print(f"Critical priority bars: {(master_df['priority_level'] == 'CRITICAL').sum()}")
print(f"High priority bars: {(master_df['priority_level'] == 'HIGH').sum()}")

# Display top 3 priority bars
print("\nTop 3 Priority Bars:")
for idx, row in master_df.head(3).iterrows():
    print(f"  • {row['bar_name']}: {row['priority_level']} (Score: {row['priority_score']})")

# ----------------------------------------------------------------------------
# STEP 7: SAVE OUTPUT
# ----------------------------------------------------------------------------
print("\nSaving consolidated data...")

# Save to context
Helpers.save_output_dataset(
    context=context, 
    output_name='master_production_data', 
    data_frame=master_df
)

print("✓ Data saved successfully!")
print(f"✓ Output shape: {master_df.shape[0]} rows × {master_df.shape[1]} columns")

# Return the final dataframe
output_df_1 = master_df