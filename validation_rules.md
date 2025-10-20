# Strict Validation Rules for Production Data Analysis

## 1. NAME MATCHING RULES

### ALWAYS Use Fuzzy Matching
```python
# User says: "Raspberry bars"
# DON'T: selected_bar = 'Cosmic Chocolate Fudge'  # WRONG!
# DO: 
matching = df[df['barName'].str.contains('Raspberry', case=False)]
# Returns: 'Raspberry Lemon' - CORRECT!
```

### Common User Input Patterns
| User Says | Search For | Expected Match |
|-----------|------------|----------------|
| "Raspberry bars" | Contains "Raspberry" | Raspberry Lemon |
| "Almond Butter Chocolate" | Exact or contains | Almond Butter Chocolate |
| "Yo bars" | Contains "Yo" | Multiple (list all) |
| "Protein bars" | Contains "Protein" | Dark Chocolate Protein, Sweet Vanilla Protein |
| "ABC bars" | Contains "ABC" | No match (say so!) |

## 2. DATA VALIDATION CHECKLIST

### Before ANY Calculation:
```python
def validate_before_analysis(bar_name, df):
    checks = {
        'bar_exists': bar_name in df['barName'].values,
        'has_ingredients': not df[df['barName']==bar_name]['ingredient'].isna().all(),
        'has_valid_data': not (df[df['barName']==bar_name]['ingredient'] == 'Data not available').all(),
        'has_packaging': not df[df['barName']==bar_name]['single_pack_onhand'].isna().all()
    }
    
    if not checks['bar_exists']:
        return "ERROR: Bar not found"
    if not checks['has_ingredients']:
        return "ERROR: No ingredient data"
    if not checks['has_valid_data']:
        return "ERROR: Ingredient data marked as unavailable"
    if not checks['has_packaging']:
        return "WARNING: Packaging data incomplete"
    
    return "OK"
```

## 3. CALCULATION ACCURACY RULES

### Production Feasibility Formula
```
For each ingredient:
    Required = lbs_per_bar × quantity_requested
    Available = totalOnHand
    Can_Produce = Available >= Required
    
Maximum_Production = MIN(
    All ingredient constraints,
    Single packaging constraint,
    Multi-pack constraint (if applicable)
)
```

### NEVER Do This:
```python
# WRONG: Checking wrong columns
if selected_bar_df['single_pack_onhand'] >= selected_bar_df['single_pack_oct_need']:
    # This compares wrapper inventory with October's need, not production request!

# CORRECT: Check against actual production request
if selected_bar_df['single_pack_onhand'] >= requested_quantity:
    # This checks if we have enough wrappers for production
```

## 4. ERROR MESSAGE TEMPLATES

### Pattern 1: Product Not Found
```
"No bar named '{user_input}' found in the production data.

Did you mean one of these?
- [List closest matches using string similarity]

Or see all available bars:
- [List all 20 bars]"
```

### Pattern 2: Data Not Available
```
"Cannot analyze {bar_name} - marked as 'Data not available' in system.

This typically means:
- Recipe not finalized
- New product not yet in production
- Data import error

Please contact production planning for this product's data."
```

### Pattern 3: Partial Data
```
"Analysis for {bar_name} is incomplete:
✓ Ingredient data available
✗ Packaging data missing
✓ Forecast data available

Can provide partial analysis with available data.
Proceed? (Note: results may be inaccurate)"
```

## 5. HALLUCINATION PREVENTION CHECKLIST

### RED FLAGS - Stop Immediately If:
- [ ] About to say "let's use X as an example" when user asked for Y
- [ ] About to analyze different product than requested
- [ ] About to invent numbers not in data
- [ ] About to skip validation because "assuming data exists"

### GREEN FLAGS - Proceed If:
- [x] Found exact or partial match for user's request
- [x] All data columns have actual values (not <NA>)
- [x] Calculations use real data from dataframe
- [x] Error messages specify what's missing

## 6. TESTING YOUR RESPONSE

### Self-Check Questions:
1. "Did I analyze the EXACT product the user asked about?"
2. "Did I verify the product exists before calculating?"
3. "Are all my numbers traceable to the dataset?"
4. "If I found issues, did I list them specifically?"
5. "Did I avoid making assumptions?"

## 7. CODE STRUCTURE TEMPLATE

```python
def analyze_production(user_query, requested_quantity):
    # 1. PARSE USER INPUT
    search_term = extract_product_name(user_query)
    
    # 2. VALIDATE PRODUCT EXISTS
    matches = find_matching_products(search_term)
    if not matches:
        return error_no_product_found(search_term)
    if len(matches) > 1:
        return error_multiple_matches(matches)
    
    # 3. VALIDATE DATA QUALITY
    product_data = df[df['barName'] == matches[0]]
    validation = validate_data_quality(product_data)
    if validation != "OK":
        return error_data_quality(validation)
    
    # 4. PERFORM CALCULATIONS
    result = calculate_feasibility(product_data, requested_quantity)
    
    # 5. FORMAT RESPONSE
    return format_production_answer(result)
```

## Remember:
**Trust is earned through accuracy. One hallucination destroys credibility.**
**When in doubt, say "I don't have that data" rather than make something up.**