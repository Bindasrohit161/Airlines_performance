# Bar Production System - Data Integration Schema

This document defines how the 4 separate datasets connect to enable comprehensive production feasibility analysis.

---

## 📊 DATA ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────┐
│                    CENTRAL ENTITY: BAR                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                 ┌────────────┼────────────┐
                 │            │            │
                 ▼            ▼            ▼
        ┌────────────┐ ┌────────────┐ ┌────────────┐
        │  RECIPE    │ │ PRODUCTION │ │ PACKAGING  │
        │   DATA     │ │    DATA    │ │    DATA    │
        └────────────┘ └────────────┘ └────────────┘
                 │            │            │
                 └────────────┼────────────┘
                              ▼
                    ┌──────────────────┐
                    │   INGREDIENT     │
                    │   INVENTORY      │
                    │  (Shared Pool)   │
                    └──────────────────┘
```

---

## 🔗 DATA RELATIONSHIPS

### 1️⃣ RECIPE DATA (Ingredient Requirements per Bar)

**Purpose:** Defines what goes INTO each bar  
**Granularity:** Ingredient-level  
**Key Field:** `bar_name`

**Structure:**
```
bar_name                    | lbs_per_bar
----------------------------|------------
Raspberry Lemon            | 0.0287      (Date Paste - Royal Palm - Organic)
Raspberry Lemon            | 0.0325      (Fig Paste - Organic)
Raspberry Lemon            | 0.0038      (Date Powder - Organic)
Raspberry Lemon            | 0.0096      (Hemp Seeds - Organic)
Raspberry Lemon            | 0.0096      (Sunflower Seed Butter - Organic)
Raspberry Lemon            | 0.0062      (Raspberry Powder - Organic)
Raspberry Lemon            | 0.0028      (Chia Seeds - Organic)
Raspberry Lemon            | 0.0018      (Lemon Powder - Organic)
Raspberry Lemon            | 0.0001      (Sea Salt)
```

**Note:** This data is currently **MISSING ingredient names** in your dataset!  
You must enhance it to include:
```
bar_name        | ingredient_name                       | lbs_per_bar
----------------|---------------------------------------|------------
Raspberry Lemon | Date Paste - Royal Palm - Organic    | 0.0287
Raspberry Lemon | Fig Paste - Organic                   | 0.0325
```

**Current Workaround:** Match by position/order to ingredient data

---

### 2️⃣ PRODUCTION DATA (Forecast & Inventory)

**Purpose:** How many bars exist and are needed  
**Granularity:** Bar-level, month-level  
**Key Field:** `barName`

**Structure:**
```
barName         | onHand | forecastOct | forecastNov | forecastDec | octoberNeed | novemberNeed | decemberNeed | totalProductionNeeded
----------------|--------|-------------|-------------|-------------|-------------|--------------|--------------|----------------------
Raspberry Lemon | 3780   | 14434       | 8966        | 15151       | 10654       | 8966         | 15151        | 34771
```

**Interpretation:**
- `onHand`: Current finished goods inventory
- `forecastXXX`: Expected demand for that month
- `XXXNeed`: Production required to meet demand
  - Formula: `monthNeed = MAX(0, monthForecast - onHand - previousMonthSurplus)`

**Connection to Recipe Data:**
```sql
For bar "Raspberry Lemon" needing 10,654 bars in October:
  
  Ingredient Requirements = 
    SELECT ingredient_name, 
           (10654 * lbs_per_bar) AS total_lbs_needed
    FROM recipe_data
    WHERE bar_name = 'Raspberry Lemon'
```

---

### 3️⃣ INGREDIENT INVENTORY (Shared Warehouse Stock)

**Purpose:** Raw material availability across ALL bars  
**Granularity:** Ingredient-level (aggregated across all bars)  
**Key Field:** `ingredient`

**Structure:**
```
ingredient                        | totalOnHand | october_Need | november_Need | december_Need | totalNeed3m | october_Gap | november_Gap | december_Gap | actionNeeded
----------------------------------|-------------|--------------|---------------|---------------|-------------|-------------|--------------|--------------|---------------------------
Fig Paste - Organic              | 489.29      | 346.26       | 291.40        | 492.41        | 1130.06     | 143.04      | -148.36      | -640.77      | Order 148.36 lbs by Nov
Raspberry Powder - Organic       | 99.36       | 66.05        | 55.59         | 93.94         | 215.58      | 33.31       | -22.28       | -116.22      | Order 22.28 lbs by Nov
```

**Critical Understanding:**
- `october_Need`: Total lbs needed across **ALL BARS** using this ingredient in October
- NOT just for one bar!
  
**Example Calculation:**
```
Fig Paste - Organic October Need (346.26 lbs) comes from:
  = Raspberry Lemon (10,654 bars × 0.0325 lbs/bar)
  + [Other bars using Fig Paste] × [their lbs/bar]
  = 346.26 lbs total
```

**When analyzing a SINGLE bar:**
```python
# For "Can we make 50,654 Raspberry Lemon bars?"

fig_paste_need_for_this_bar = 50654 × 0.0325 = 1,646.26 lbs
fig_paste_warehouse_stock = 489.29 lbs (from ingredient inventory)
fig_paste_gap = 489.29 - 1646.26 = -1,156.97 lbs (SHORT)

# Note: Ignore the monthly columns when analyzing ad-hoc quantities
# Those columns show aggregate demand across all scheduled production
```

---

### 4️⃣ PACKAGING INVENTORY

**Purpose:** Materials to wrap and box finished bars  
**Granularity:** Bar-level, packaging-type-level  
**Key Fields:** `bar_name`, `packaging_item`

#### A. Single Bar Packaging (Film Wrappers)
```
bar_name        | packaging_item                               | Total_OnHand | october_Need | november_Need | december_Need | Total_Need_3mo | Action_Needed
----------------|----------------------------------------------|--------------|--------------|---------------|---------------|----------------|------------------
Raspberry Lemon | Single Bar Packaging - Raspberry Lemon       | 8399         | 10654        | 8966          | 15151         | 34771          | Order 2,255 units by Oct
```

**Relationship:** 1 wrapper per 1 bar (1:1 ratio)

#### B. Multi-Pack Packaging (Display Boxes)
```
bar_name        | packaging_item                        | pack_size | Total_OnHand | october_Boxes_Need | november_Boxes_Need | december_Boxes_Need | Action_Needed
----------------|---------------------------------------|-----------|--------------|--------------------|--------------------|---------------------|------------------
Raspberry Lemon | 12 Pack Caddy - Raspberry Lemon       | 12        | 2111         | 888                | 748                | 1263                | Order 788 boxes by Dec
```

**Relationship:** 1 box contains multiple bars (defined by `pack_size`)

**Calculation:**
```python
boxes_needed = CEILING(bars_to_produce / pack_size)

# Example:
bars = 10654
pack_size = 12
boxes = CEILING(10654 / 12) = CEILING(887.83) = 888 boxes
```

---

## 🔄 COMPLETE DATA FLOW EXAMPLE

### Query: "Can we make 50,654 Raspberry Lemon bars in October?"

#### Step 1: Identify Bar (with disambiguation)
```
Search: "Raspberry Lemon"
Exact Match Found: ✅ "Raspberry Lemon" (only one result)
Proceed with analysis.
```

#### Step 2: Check Current Production Status
```sql
SELECT onHand, octoberNeed, forecastOctober
FROM production_data  
WHERE barName = 'Raspberry Lemon'

Result:
  onHand: 3,780 bars
  forecastOctober: 14,434 bars
  octoberNeed: 10,654 bars (already scheduled)

Analysis:
  User requests: 50,654 bars
  Current stock: 3,780 bars
  Additional production needed: 46,874 bars
  
  ⚠️ This is 36,220 bars ABOVE the forecasted October need!
```

#### Step 3: Calculate Ingredient Requirements
```sql
-- Get recipe
SELECT ingredient_name, lbs_per_bar
FROM recipe_data
WHERE bar_name = 'Raspberry Lemon'

-- Calculate needs
FOR EACH ingredient:
  total_lbs_needed = 50,654 bars × lbs_per_bar
  
-- Check availability
FOR EACH ingredient:
  SELECT totalOnHand
  FROM ingredient_inventory
  WHERE ingredient = ingredient_name
  
  gap = totalOnHand - total_lbs_needed
  
  IF gap < 0:
    STATUS = ❌ SHORT
  ELSE:
    STATUS = ✅ SUFFICIENT
```

**Results:**
```
Fig Paste - Organic:
  Need: 50,654 × 0.0325 = 1,646.26 lbs
  Have: 489.29 lbs
  Gap: -1,156.97 lbs ❌

Date Paste - Al Barakah - Organic:
  Need: 50,654 × 0.0287 = 1,453.77 lbs
  Have: 0.00 lbs  
  Gap: -1,453.77 lbs ❌

[... continue for all 9 ingredients ...]
```

#### Step 4: Check Packaging Availability
```sql
-- Single pack
SELECT Total_OnHand
FROM single_pack_packaging
WHERE bar_name = 'Raspberry Lemon'

wrappers_needed = 50,654 × 1 = 50,654
wrappers_available = 8,399
gap = -42,255 ❌

-- Multi pack
SELECT Total_OnHand, pack_size
FROM multi_pack_packaging  
WHERE bar_name = 'Raspberry Lemon'

boxes_needed = CEILING(50,654 / 12) = 4,222
boxes_available = 2,111
gap = -2,111 ❌
```

#### Step 5: Determine Maximum Feasible Production
```python
max_possible_bars = []

FOR EACH ingredient:
  if lbs_per_bar > 0:
    max_from_ingredient = totalOnHand / lbs_per_bar
    max_possible_bars.append(max_from_ingredient)

overall_max = MIN(max_possible_bars)
limiting_ingredient = ingredient_with_min_value
```

**Result:**
```
Date Paste - Al Barakah - Organic:
  0.00 lbs available / 0.0287 lbs per bar = 0 bars possible
  
LIMITING FACTOR: Date Paste - Al Barakah - Organic
MAXIMUM FEASIBLE: 0 bars
```

#### Step 6: Generate Final Report
Use the structured format from the system prompt to present:
- ✅ Clear bar identification
- ✅ Grouped ingredients (sufficient/insufficient)
- ✅ Both packaging types analyzed
- ✅ Maximum feasible calculation
- ✅ Actionable procurement list

---

## 🚨 DATA QUALITY ISSUES TO ADDRESS

### Issue 1: Recipe Data Missing Ingredient Names
**Current:**
```
bar_name             | lbs_per_bar
---------------------|------------
Raspberry Lemon     | 0.0287
Raspberry Lemon     | 0.0325
```

**Should Be:**
```
bar_name             | ingredient_name                    | lbs_per_bar
---------------------|------------------------------------|-----------
Raspberry Lemon     | Date Paste - Royal Palm - Organic | 0.0287
Raspberry Lemon     | Fig Paste - Organic                | 0.0325
```

**Current Workaround:**  
Manually map ingredients by position based on ingredient inventory "need" calculations

---

### Issue 2: Bar Name Inconsistencies
**Variations Found:**
- "Adventurous Almond Butter Crunch" (production data)
- "Almond Butter Crunch" (packaging data)

**Solution:**  
Create canonical name mapping table or use fuzzy matching

---

### Issue 3: Packaging SKU Gaps
**Problem:**  
Some bars show `<NA>` for packaging (e.g., Maca Chocolate)

**Impact:**  
Cannot complete feasibility analysis

**Solution:**  
Flag as data gap and request procurement team to configure SKUs

---

## 📋 UNIFIED DATA MODEL (RECOMMENDED)

For optimal LLM performance, consolidate into a single master table:

```sql
CREATE VIEW bar_production_master AS
SELECT 
  -- Bar identity
  p.barName AS bar_name,
  
  -- Production status
  p.onHand AS current_inventory,
  p.forecastOctober,
  p.forecastNovember, 
  p.forecastDecember,
  p.octoberNeed,
  p.novemberNeed,
  p.decemberNeed,
  p.totalProductionNeeded,
  
  -- Recipe (JSON or joined)
  r.ingredients AS recipe_json,
  -- Example: [{"ingredient": "Fig Paste", "lbs_per_bar": 0.0325}, ...]
  
  -- Packaging
  sp.packaging_item AS single_pack_sku,
  sp.Total_OnHand AS single_pack_inventory,
  mp.packaging_item AS multi_pack_sku,
  mp.pack_size AS multi_pack_size,
  mp.Total_OnHand AS multi_pack_inventory

FROM production_data p
LEFT JOIN recipe_data r ON p.barName = r.bar_name
LEFT JOIN single_pack_packaging sp ON p.barName = sp.bar_name  
LEFT JOIN multi_pack_packaging mp ON p.barName = mp.bar_name;
```

Then ingredient checking becomes a simple join:
```sql
SELECT i.ingredient, i.totalOnHand, (r.lbs_per_bar * @bars_needed) AS required
FROM recipe_data r
JOIN ingredient_inventory i ON r.ingredient_name = i.ingredient
WHERE r.bar_name = @bar_name;
```

---

## 🎯 IMPLEMENTATION CHECKLIST

For robust LLM integration:

- [ ] **Enhance recipe data** to include ingredient names (not just weights)
- [ ] **Standardize bar names** across all datasets
- [ ] **Fill packaging SKU gaps** (eliminate `<NA>` values)
- [ ] **Create master view/table** joining all 4 datasets
- [ ] **Add calculated fields:**
  - [ ] Total weight per bar (sum of all ingredients)
  - [ ] Maximum feasible production per ingredient
  - [ ] Days of inventory remaining
- [ ] **Implement fuzzy name matching** for user queries
- [ ] **Add data validation rules:**
  - [ ] Every bar must have recipe data
  - [ ] Every bar must have packaging SKU
  - [ ] Ingredient totals must reconcile with individual bar needs
- [ ] **Create lookup tables:**
  - [ ] Bar name aliases/variations
  - [ ] Ingredient substitutions
  - [ ] Supplier lead times
- [ ] **Set up automated alerts:**
  - [ ] Ingredient below reorder point
  - [ ] Packaging below production needs
  - [ ] Production forecast vs actual variance

---

## 💡 USAGE TIPS FOR LLM

When answering production queries:

1. **Always start with bar name disambiguation**  
   Don't assume—confirm the exact product

2. **Show your work**  
   Display calculations: `50,654 bars × 0.0325 lbs/bar = 1,646.26 lbs`

3. **Use hierarchical data lookup:**
   ```
   Bar → Recipe → Ingredients → Warehouse Stock
   Bar → Production → Forecast → Gap
   Bar → Packaging → SKU → Inventory
   ```

4. **Cross-reference ingredient data carefully:**
   - Recipe data gives lbs/bar for ONE bar
   - Ingredient inventory shows aggregate need across ALL bars
   - Calculate specifically for the requested quantity

5. **Handle edge cases gracefully:**
   - Missing data → Flag it clearly
   - Ambiguous input → Ask for clarification
   - Impossible requests → Explain why with data

6. **Format consistently:**
   - Use the templates from BAR_PRODUCTION_SYSTEM_PROMPT.md
   - Every response should be scannable in 5 seconds

---

**Remember:** The goal is actionable intelligence—production managers need to make fast, accurate decisions. Poor formatting wastes their time and increases error risk.
