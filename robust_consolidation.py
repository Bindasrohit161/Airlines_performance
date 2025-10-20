# ============================================================================
# ROBUST DATA CONSOLIDATION WITH NAME VERIFICATION & CONFLICT HANDLING
# ============================================================================

from utils.notebookhelpers.helpers import Helpers
import pandas as pd

# Initialize context
context = Helpers.getOrCreateContext(contextId='contextId', localVars=locals())

print("="*80)
print("STARTING DATA CONSOLIDATION WITH VALIDATION")
print("="*80)

# ----------------------------------------------------------------------------
# STEP 1: LOAD ALL DATASETS AND INSPECT
# ----------------------------------------------------------------------------
print("\n1. LOADING DATASETS...")

datasets = {
    'bar_ingredients': Helpers.getEntityData(context, 'bar_calc_Ingredients'),
    'ingredient_forecast': Helpers.getEntityData(context, 'Ingredient Forecast'),
    'multi_pack': Helpers.getEntityData(context, 'multyPackForecast'),
    'production_gap': Helpers.getEntityData(context, 'production_gap'),
    'single_pack': Helpers.getEntityData(context, 'single_packForecast')
}

# Inspect each dataset
for name, df in datasets.items():
    print(f"\n📊 {name}:")
    print(f"   Shape: {df.shape}")
    print(f"   Columns: {list(df.columns)[:5]}..." if len(df.columns) > 5 else f"   Columns: {list(df.columns)}")
    
    # Check for bar name columns
    bar_cols = [col for col in df.columns if 'bar' in col.lower() or 'name' in col.lower()]
    if bar_cols:
        print(f"   Potential bar name columns: {bar_cols}")

# ----------------------------------------------------------------------------
# STEP 2: IDENTIFY AND STANDARDIZE BAR NAME COLUMNS
# ----------------------------------------------------------------------------
print("\n2. STANDARDIZING BAR NAME COLUMNS...")

# Define expected bar name column variations
bar_name_variations = ['bar_name', 'barName', 'Bar_Name', 'product_name', 'productName']

def find_bar_column(df, dataset_name):
    """Find the column that contains bar names"""
    for col in df.columns:
        # Check exact matches
        if col in bar_name_variations:
            return col
        # Check if column contains bar/product names
        if 'bar' in col.lower() and 'name' in col.lower():
            return col
        if col.lower() == 'name' or col.lower() == 'product':
            # Verify it contains bar names by checking sample values
            sample = df[col].dropna().head()
            if any('bar' in str(v).lower() or 'vanilla' in str(v).lower() or 
                   'chocolate' in str(v).lower() for v in sample):
                return col
    
    print(f"   ⚠️ Warning: No bar name column found in {dataset_name}")
    return None

# Standardize bar name columns
for name, df in datasets.items():
    bar_col = find_bar_column(df, name)
    if bar_col and bar_col != 'bar_name':
        datasets[name] = df.rename(columns={bar_col: 'bar_name'})
        print(f"   ✓ Renamed '{bar_col}' to 'bar_name' in {name}")

# ----------------------------------------------------------------------------
# STEP 3: NORMALIZE BAR NAMES FOR CONSISTENT MATCHING
# ----------------------------------------------------------------------------
print("\n3. NORMALIZING BAR NAMES...")

def normalize_bar_name(name):
    """Normalize bar names to ensure consistent matching"""
    if pd.isna(name):
        return name
    
    # Convert to string and strip whitespace
    name = str(name).strip()
    
    # Common name mappings
    name_map = {
        'Protein - Dark Chocolate': 'Dark Chocolate Protein',
        'Protein - Vanilla': 'Sweet Vanilla Protein',
        'Protein Dark Chocolate': 'Dark Chocolate Protein',
        'Protein Vanilla': 'Sweet Vanilla Protein',
        'Almond Butter Crunch': 'Adventurous Almond Butter Crunch',
        'ROC Chocolate Fudge': 'Cosmic Chocolate Fudge',
        'Chocolate Fudge': 'Cosmic Chocolate Fudge',
        'Yo! Bar - Strawberry Bar': 'Yo! Strawberry',
        'Yo! Bar - Strawberry': 'Yo! Strawberry',
        'Yumster Yo! Strawberry': 'Yo! Strawberry',
        'Yo! Bar - Chocolate Brownie': 'Yo! Chocolate Brownie',
        'Yumster Yo! Chocolate Brownie': 'Yo! Chocolate Brownie',
        'Yo! Bar - Cookie Dough': 'Yo! Cookie Dough',
        'Yumster Yo! Cookie Dough': 'Yo! Cookie Dough',
        'Yo! Bar - Inside Out Choco Chip': 'ROC Yo! Inside Out Choco Chip',
        'Yumster Yo! Inside Out Choco Chip': 'ROC Yo! Inside Out Choco Chip',
        'Yo! Bar - Almond Butter Cookie Boogie': 'ROC Yo! Almond Butter Cookie',
        'Yumster Yo! Almond Butter Cookie Boogie': 'ROC Yo! Almond Butter Cookie',
        'Yo! Bar - Berry Bounce': 'ROC Yo! Berry Bounce',
        'Yumster Yo! Berry Bounce': 'ROC Yo! Berry Bounce',
        'Yo! Bar - Lemon Splash': 'Yo! Lemon Splash',
        'Yumster Yo! Lemon Splash': 'Yo! Lemon Splash',
        'SANS - PB&J': 'SANS PB&J',
        'SANS - Peanut Butter Cacao': 'SANS Peanut Butter Cacao',
        'SANS - Coconut Almond Butter': 'SANS Coconut Almond Butter',
        'SANS - Mint Cacao': 'SANS Mint Cacao'
    }
    
    # Apply mapping
    return name_map.get(name, name)

# Apply normalization to all datasets
for name, df in datasets.items():
    if 'bar_name' in df.columns:
        original_unique = df['bar_name'].nunique()
        datasets[name]['bar_name'] = df['bar_name'].apply(normalize_bar_name)
        new_unique = datasets[name]['bar_name'].nunique()
        print(f"   ✓ {name}: {original_unique} → {new_unique} unique bar names")

# ----------------------------------------------------------------------------
# STEP 4: IDENTIFY OVERLAPPING COLUMNS
# ----------------------------------------------------------------------------
print("\n4. CHECKING FOR COLUMN CONFLICTS...")

# Get all column names from each dataset
column_inventory = {}
for name, df in datasets.items():
    column_inventory[name] = set(df.columns)

# Find overlapping columns (excluding bar_name)
all_columns = set()
overlapping = {}

for name, cols in column_inventory.items():
    for col in cols:
        if col != 'bar_name' and col in all_columns:
            if col not in overlapping:
                overlapping[col] = []
            overlapping[col].append(name)
        all_columns.add(col)

if overlapping:
    print("\n   ⚠️ Found overlapping columns:")
    for col, sources in overlapping.items():
        print(f"      '{col}' appears in: {sources}")

# ----------------------------------------------------------------------------
# STEP 5: SMART MERGING WITH CONFLICT RESOLUTION
# ----------------------------------------------------------------------------
print("\n5. MERGING DATASETS WITH CONFLICT RESOLUTION...")

# Start with production_gap as base
master_df = datasets['production_gap'].copy()
print(f"\n   Base dataset: production_gap ({master_df.shape[0]} rows)")

# Define merge strategy for each dataset
merge_configs = {
    'bar_ingredients': {
        'key_cols': ['bar_name'],
        'select_cols': ['bar_name', 'ingredient_name', 'lbs_per_bar', 'ingredient_cost'],
        'suffix': '_ingr'
    },
    'single_pack': {
        'key_cols': ['bar_name'],
        'select_cols': ['bar_name', 'packaging_item', 'Total_OnHand', 'october_Need', 
                       'november_Need', 'december_Need', 'Action_Needed'],
        'suffix': '_single'
    },
    'multi_pack': {
        'key_cols': ['bar_name'],
        'select_cols': ['bar_name', 'packaging_item', 'pack_size', 'Total_OnHand', 
                       'october_Boxes_Need', 'november_Boxes_Need', 'december_Boxes_Need', 
                       'Action_Needed'],
        'suffix': '_multi'
    },
    'ingredient_forecast': {
        'key_cols': ['ingredient'],  # Different key column
        'select_cols': None,  # Use all columns
        'suffix': '_ingr_fcst'
    }
}

# Perform merges
for dataset_name, config in merge_configs.items():
    if dataset_name in datasets and dataset_name != 'production_gap':
        df_to_merge = datasets[dataset_name]
        
        # Check if key column exists
        key_col = config['key_cols'][0]
        if key_col not in df_to_merge.columns:
            if key_col == 'bar_name':
                print(f"   ⚠️ Skipping {dataset_name} - no bar_name column found")
                continue
            elif key_col == 'ingredient' and dataset_name == 'ingredient_forecast':
                # This is ingredient-level data, not bar-level - skip or handle differently
                print(f"   ℹ️ {dataset_name} is ingredient-level data - storing separately")
                continue
        
        # Select specific columns if specified
        if config['select_cols']:
            available_cols = [col for col in config['select_cols'] if col in df_to_merge.columns]
            if available_cols:
                df_to_merge = df_to_merge[available_cols]
            else:
                print(f"   ⚠️ No matching columns found for {dataset_name}")
                continue
        
        # Rename columns to avoid conflicts (except key column)
        rename_dict = {}
        for col in df_to_merge.columns:
            if col != key_col and col in master_df.columns:
                new_name = f"{col}{config['suffix']}"
                rename_dict[col] = new_name
                print(f"      Renaming '{col}' → '{new_name}' to avoid conflict")
        
        if rename_dict:
            df_to_merge = df_to_merge.rename(columns=rename_dict)
        
        # Perform merge
        rows_before = len(master_df)
        master_df = master_df.merge(df_to_merge, on=key_col, how='left')
        rows_after = len(master_df)
        
        print(f"   ✓ Merged {dataset_name}: {rows_before} → {rows_after} rows")

# ----------------------------------------------------------------------------
# STEP 6: ADD CALCULATED FIELDS
# ----------------------------------------------------------------------------
print("\n6. ADDING CALCULATED FIELDS...")

# Total 3-month forecast
if all(col in master_df.columns for col in ['forecastOctober', 'forecastNovember', 'forecastDecember']):
    master_df['total_3mo_forecast'] = (
        master_df['forecastOctober'].fillna(0) + 
        master_df['forecastNovember'].fillna(0) + 
        master_df['forecastDecember'].fillna(0)
    )
    print("   ✓ Added total_3mo_forecast")

# Inventory coverage
if 'onHand' in master_df.columns and 'total_3mo_forecast' in master_df.columns:
    master_df['inventory_coverage_months'] = master_df.apply(
        lambda x: x['onHand'] / (x['total_3mo_forecast'] / 3) 
        if x['total_3mo_forecast'] > 0 else float('inf'), 
        axis=1
    )
    print("   ✓ Added inventory_coverage_months")

# Priority score
if 'totalProductionNeeded' in master_df.columns:
    def calculate_priority(row):
        score = 0
        
        # Production need
        if row.get('totalProductionNeeded', 0) > 10000:
            score += 3
        elif row.get('totalProductionNeeded', 0) > 5000:
            score += 2
        elif row.get('totalProductionNeeded', 0) > 0:
            score += 1
        
        # Inventory coverage
        coverage = row.get('inventory_coverage_months', float('inf'))
        if coverage < 1:
            score += 3
        elif coverage < 2:
            score += 2
        elif coverage < 3:
            score += 1
        
        # Check for packaging constraints
        if 'Action_Needed_single' in row and pd.notna(row['Action_Needed_single']):
            if 'Order' in str(row['Action_Needed_single']):
                score += 2
        
        if 'Action_Needed_multi' in row and pd.notna(row['Action_Needed_multi']):
            if 'Order' in str(row['Action_Needed_multi']):
                score += 2
        
        return score

    master_df['priority_score'] = master_df.apply(calculate_priority, axis=1)
    master_df['priority_level'] = master_df['priority_score'].apply(
        lambda x: 'CRITICAL' if x >= 7 else 'HIGH' if x >= 4 else 'MEDIUM' if x >= 2 else 'LOW'
    )
    print("   ✓ Added priority scoring")

# Sort by priority
master_df = master_df.sort_values('priority_score', ascending=False, na_position='last')

# ----------------------------------------------------------------------------
# STEP 7: VALIDATION & SUMMARY
# ----------------------------------------------------------------------------
print("\n7. VALIDATION RESULTS:")
print("="*80)

# Check for missing bar names
missing_bars = master_df['bar_name'].isna().sum()
if missing_bars > 0:
    print(f"   ⚠️ Warning: {missing_bars} rows with missing bar names")

# Display final structure
print(f"\n✅ CONSOLIDATION COMPLETE!")
print(f"   • Total rows: {len(master_df)}")
print(f"   • Total columns: {len(master_df.columns)}")
print(f"   • Bar names: {master_df['bar_name'].nunique()} unique products")

# Show column groups
print(f"\n   Column Groups:")
base_cols = [col for col in master_df.columns if not any(suffix in col for suffix in ['_ingr', '_single', '_multi', '_fcst'])]
print(f"   • Base columns: {len(base_cols)}")
print(f"   • Ingredient columns: {len([col for col in master_df.columns if '_ingr' in col])}")
print(f"   • Single pack columns: {len([col for col in master_df.columns if '_single' in col])}")
print(f"   • Multi pack columns: {len([col for col in master_df.columns if '_multi' in col])}")

# Display top priority items
if 'priority_level' in master_df.columns:
    print(f"\n   Priority Distribution:")
    print(f"   • CRITICAL: {(master_df['priority_level'] == 'CRITICAL').sum()}")
    print(f"   • HIGH: {(master_df['priority_level'] == 'HIGH').sum()}")
    print(f"   • MEDIUM: {(master_df['priority_level'] == 'MEDIUM').sum()}")
    print(f"   • LOW: {(master_df['priority_level'] == 'LOW').sum()}")

# Top 3 priorities
print(f"\n   Top 3 Priority Bars:")
for idx, row in master_df.head(3).iterrows():
    print(f"   {idx+1}. {row['bar_name']}: {row.get('priority_level', 'N/A')} (Score: {row.get('priority_score', 0)})")

# ----------------------------------------------------------------------------
# STEP 8: SAVE OUTPUT
# ----------------------------------------------------------------------------
print("\n8. SAVING OUTPUT...")

output_df_1 = master_df
Helpers.save_output_dataset(
    context=context, 
    output_name='final_data', 
    data_frame=output_df_1
)

print(f"✅ Data saved as 'final_data'")
print(f"   Shape: {output_df_1.shape[0]} rows × {output_df_1.shape[1]} columns")
print("\n" + "="*80)
print("PROCESS COMPLETE!")
print("="*80)