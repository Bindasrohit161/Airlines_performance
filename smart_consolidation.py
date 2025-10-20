# ============================================================================
# SMART CONSOLIDATION - HANDLES NAME CONFLICTS & VALIDATION
# ============================================================================

from utils.notebookhelpers.helpers import Helpers
import pandas as pd

# Initialize
context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

# ----------------------------------------------------------------------------
# 1. LOAD DATA WITH VALIDATION
# ----------------------------------------------------------------------------
print("Loading and validating data...")

# Load datasets
data = {
    'production': Helpers.getEntityData(context, 'production_gap'),
    'ingredients': Helpers.getEntityData(context, 'bar_calc_Ingredients'),
    'ingredient_forecast': Helpers.getEntityData(context, 'Ingredient Forecast'),
    'single_pack': Helpers.getEntityData(context, 'single_packForecast'),
    'multi_pack': Helpers.getEntityData(context, 'multyPackForecast')
}

# ----------------------------------------------------------------------------
# 2. STANDARDIZE BAR NAMES
# ----------------------------------------------------------------------------
# Map common name variations
name_mappings = {
    'Protein - Dark Chocolate': 'Dark Chocolate Protein',
    'Protein - Vanilla': 'Sweet Vanilla Protein',
    'Almond Butter Crunch': 'Adventurous Almond Butter Crunch',
    'ROC Chocolate Fudge': 'Cosmic Chocolate Fudge',
    'Yo! Bar - Strawberry Bar': 'Yo! Strawberry',
    'Yo! Bar - Chocolate Brownie': 'Yo! Chocolate Brownie',
    'Yo! Bar - Cookie Dough': 'Yo! Cookie Dough',
    'Yo! Bar - Inside Out Choco Chip': 'ROC Yo! Inside Out Choco Chip',
    'Yo! Bar - Almond Butter Cookie Boogie': 'ROC Yo! Almond Butter Cookie',
    'Yo! Bar - Berry Bounce': 'ROC Yo! Berry Bounce',
}

def standardize_names(df, col_name='bar_name'):
    """Standardize bar names for consistent merging"""
    # First, ensure column exists and is named 'bar_name'
    if 'barName' in df.columns and 'bar_name' not in df.columns:
        df = df.rename(columns={'barName': 'bar_name'})
    
    if 'bar_name' in df.columns:
        # Apply name mappings
        df['bar_name'] = df['bar_name'].replace(name_mappings)
        # Clean up whitespace
        df['bar_name'] = df['bar_name'].str.strip()
    
    return df

# Apply to all datasets
for name, df in data.items():
    data[name] = standardize_names(df)

# ----------------------------------------------------------------------------
# 3. SMART MERGE WITH CONFLICT HANDLING
# ----------------------------------------------------------------------------
print("Merging datasets with conflict resolution...")

# Start with production as base
master = data['production'].copy()

# Define which columns to keep from each dataset to avoid conflicts
merge_specs = {
    'ingredients': {
        'columns': ['bar_name', 'ingredient_name', 'lbs_per_bar'],
        'suffix': '_ingr'
    },
    'single_pack': {
        'columns': ['bar_name', 'packaging_item', 'Total_OnHand', 'october_Need', 
                   'november_Need', 'december_Need', 'Action_Needed'],
        'suffix': '_sp'
    },
    'multi_pack': {
        'columns': ['bar_name', 'packaging_item', 'pack_size', 'Total_OnHand',
                   'october_Boxes_Need', 'november_Boxes_Need', 'december_Boxes_Need',
                   'Action_Needed'],
        'suffix': '_mp'
    }
}

# Merge each dataset
for dataset_name, spec in merge_specs.items():
    if dataset_name in data:
        df = data[dataset_name]
        
        # Select only specified columns if they exist
        available_cols = [col for col in spec['columns'] if col in df.columns]
        if not available_cols or 'bar_name' not in available_cols:
            print(f"  ⚠️ Skipping {dataset_name} - missing required columns")
            continue
        
        df_subset = df[available_cols].copy()
        
        # Rename columns to avoid conflicts (except bar_name)
        rename_map = {col: f"{col}{spec['suffix']}" 
                     for col in available_cols if col != 'bar_name'}
        df_subset = df_subset.rename(columns=rename_map)
        
        # Merge
        master = master.merge(df_subset, on='bar_name', how='left')
        print(f"  ✓ Merged {dataset_name}: {len(available_cols)-1} columns added")

# ----------------------------------------------------------------------------
# 4. AGGREGATE INGREDIENT DATA (if multiple ingredients per bar)
# ----------------------------------------------------------------------------
if 'lbs_per_bar_ingr' in master.columns:
    # Group by bar to get total ingredient weight
    ingredient_summary = master.groupby('bar_name').agg({
        'lbs_per_bar_ingr': ['sum', 'count']
    }).reset_index()
    ingredient_summary.columns = ['bar_name', 'total_lbs_per_bar', 'num_ingredients']
    
    # Merge back
    master = master.drop_duplicates(subset=['bar_name']).drop(columns=['lbs_per_bar_ingr', 'ingredient_name_ingr'], errors='ignore')
    master = master.merge(ingredient_summary, on='bar_name', how='left')

# ----------------------------------------------------------------------------
# 5. ADD PRIORITY CALCULATIONS
# ----------------------------------------------------------------------------
print("Calculating priorities...")

# Total forecast
master['total_3mo_forecast'] = (
    master.get('forecastOctober', 0).fillna(0) +
    master.get('forecastNovember', 0).fillna(0) + 
    master.get('forecastDecember', 0).fillna(0)
)

# Inventory coverage (months)
master['coverage_months'] = master.apply(
    lambda x: x.get('onHand', 0) / (x['total_3mo_forecast'] / 3) 
    if x['total_3mo_forecast'] > 0 else 999,
    axis=1
)

# Priority score
def calc_priority(row):
    score = 0
    # Production need
    if row.get('totalProductionNeeded', 0) > 10000: score += 3
    elif row.get('totalProductionNeeded', 0) > 5000: score += 2  
    elif row.get('totalProductionNeeded', 0) > 0: score += 1
    
    # Low coverage
    if row['coverage_months'] < 1: score += 3
    elif row['coverage_months'] < 2: score += 2
    
    # Packaging issues
    if pd.notna(row.get('Action_Needed_sp')) and 'Order' in str(row.get('Action_Needed_sp')):
        score += 2
    if pd.notna(row.get('Action_Needed_mp')) and 'Order' in str(row.get('Action_Needed_mp')):
        score += 1
        
    return score

master['priority_score'] = master.apply(calc_priority, axis=1)
master['priority_level'] = master['priority_score'].apply(
    lambda x: 'CRITICAL' if x >= 7 else 'HIGH' if x >= 4 else 'MEDIUM' if x >= 2 else 'LOW'
)

# Sort by priority
master = master.sort_values('priority_score', ascending=False)

# ----------------------------------------------------------------------------
# 6. FINAL VALIDATION
# ----------------------------------------------------------------------------
print("\nValidation Summary:")
print(f"  • Total bars: {len(master)}")
print(f"  • Unique bar names: {master['bar_name'].nunique()}")
print(f"  • Columns: {len(master.columns)}")
print(f"  • Missing bar names: {master['bar_name'].isna().sum()}")
print(f"  • Priority distribution:")
if 'priority_level' in master.columns:
    print(f"    - CRITICAL: {(master['priority_level'] == 'CRITICAL').sum()}")
    print(f"    - HIGH: {(master['priority_level'] == 'HIGH').sum()}")
    print(f"    - MEDIUM: {(master['priority_level'] == 'MEDIUM').sum()}")
    print(f"    - LOW: {(master['priority_level'] == 'LOW').sum()}")

# ----------------------------------------------------------------------------
# 7. SAVE OUTPUT
# ----------------------------------------------------------------------------
output_df_1 = master
Helpers.save_output_dataset(context=context, output_name='final_data', data_frame=output_df_1)

print(f"\n✅ Saved consolidated data: {output_df_1.shape}")
print(f"Top priority: {output_df_1.iloc[0]['bar_name'] if len(output_df_1) > 0 else 'N/A'}")