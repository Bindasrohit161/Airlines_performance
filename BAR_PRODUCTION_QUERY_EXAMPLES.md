# Query Examples & Expected Responses
## Bar Production & Inventory Analysis System

This document provides concrete examples of how the LLM should handle various queries using the system prompt.

---

## Example 1: Ambiguous Bar Name Resolution

### ❌ INCORRECT HANDLING:
**User Query:** "Can we make 50,654 almond butter bars in October?"

**Bad Response:**
```
Analysis for Almond Butter Vanilla (50654 bars):
INGREDIENTS STATUS:
✗ Date Paste - Al Barakah - Organic: Need 2502.31 lbs...
[continues without clarifying which bar]
```

**Problems:**
- Assumes "Almond Butter Vanilla" without asking
- Could be Almond Butter Chocolate, Almond Butter Crunch, or Astounding Almond Butter Jelly
- User may have meant a different product

---

### ✅ CORRECT HANDLING:

**User Query:** "Can we make 50,654 almond butter bars in October?"

**Proper Response:**
```
═══════════════════════════════════════════════════════════════
⚠️ AMBIGUOUS BAR NAME DETECTED
═══════════════════════════════════════════════════════════════

Your query "almond butter bars" matches 5 different products:

1. Almond Butter Chocolate
2. Almond Butter Vanilla
3. Almond Butter Crunch (also called "Adventurous Almond Butter Crunch")
4. Astounding Almond Butter Jelly
5. ROC Yo! Almond Butter Cookie Boogie

📋 CURRENT INVENTORY SNAPSHOT:
   • Almond Butter Chocolate: 52,857 bars on hand
   • Almond Butter Vanilla: 10,028 bars on hand
   • Almond Butter Crunch: 11,802 bars on hand
   • Astounding Almond Butter Jelly: 9,552 bars on hand
   • ROC Yo! Almond Butter Cookie: 0 bars on hand

Please specify which bar you're asking about by using the full product name,
or type "ALL" to see feasibility analysis for all matching bars.
```

---

## Example 2: Proper Ingredient Formatting

### ❌ INCORRECT FORMATTING:
```
INGREDIENTS STATUS:
✗ Fig Paste - Organic: Need 1646.26 lbs, Have 489.29 lbs → SHORT 1156.97 lbs ✗ Date Paste - Al Barakah - Organic: Need 1453.77 lbs, Have 0.00 lbs → SHORT 1453.77 lbs ✓ Date Powder - Organic: Need 192.49 lbs, Have 6458.14 lbs → SUFFICIENT
```

**Problems:**
- All on one line
- Impossible to scan quickly
- Hard to distinguish between items

---

### ✅ CORRECT FORMATTING:
```
───────────────────────────────────────────────────────────────
[B] INGREDIENT AVAILABILITY ANALYSIS
───────────────────────────────────────────────────────────────

✅ SUFFICIENT INGREDIENTS (3 items):
   • Date Powder - Organic: Need 192.49 lbs | Have 6,458.14 lbs | Surplus: 6,265.65 lbs
   • Chia Seeds - Organic: Need 141.83 lbs | Have 1,996.61 lbs | Surplus: 1,854.78 lbs
   • Sea Salt: Need 5.07 lbs | Have 536.55 lbs | Surplus: 531.48 lbs

❌ INSUFFICIENT INGREDIENTS (6 items):
   • Fig Paste - Organic: Need 1,646.26 lbs | Have 489.29 lbs | ⚠️ SHORT: 1,156.97 lbs
   • Date Paste - Al Barakah - Organic: Need 1,453.77 lbs | Have 0.00 lbs | ⚠️ SHORT: 1,453.77 lbs
   • Hemp Seeds - Organic: Need 486.28 lbs | Have 199.48 lbs | ⚠️ SHORT: 286.80 lbs
   • Sunflower Seed Butter - Organic: Need 486.28 lbs | Have 1.90 lbs | ⚠️ SHORT: 484.38 lbs
   • Raspberry Powder - Organic: Need 314.05 lbs | Have 99.36 lbs | ⚠️ SHORT: 214.69 lbs
   • Lemon Powder - Organic: Need 91.18 lbs | Have 71.11 lbs | ⚠️ SHORT: 20.07 lbs
```

**Why this works:**
- Clear sections with headers
- Bullet points for each item
- Consistent spacing and alignment
- Visual grouping (sufficient vs insufficient)
- Summary counts in headers

---

## Example 3: Complete Analysis Structure

**User Query:** "Can we make 50,654 Raspberry Lemon bars in October?"

**Complete Proper Response:**

```
═══════════════════════════════════════════════════════════════
PRODUCTION FEASIBILITY ANALYSIS
═══════════════════════════════════════════════════════════════

📊 BAR: Raspberry Lemon
📦 REQUESTED QUANTITY: 50,654 bars
📅 TARGET MONTH: October
🔍 ANALYSIS DATE: 2025-10-20

───────────────────────────────────────────────────────────────
[A] CURRENT INVENTORY STATUS
───────────────────────────────────────────────────────────────
• Bars On Hand: 3,780 bars
• Production Required: 46,874 bars (to meet 50,654 total)
• Scheduled October Production: 10,654 bars (from forecast)
• Additional Gap: 36,220 bars above forecast

───────────────────────────────────────────────────────────────
[B] INGREDIENT AVAILABILITY ANALYSIS
───────────────────────────────────────────────────────────────

Recipe per bar (Raspberry Lemon):
   • Date Paste - Royal Palm - Organic: 0.0287 lbs/bar
   • Fig Paste - Organic: 0.0325 lbs/bar
   • Date Powder - Organic: 0.0038 lbs/bar
   • Hemp Seeds - Organic: 0.0096 lbs/bar
   • Sunflower Seed Butter - Organic: 0.0096 lbs/bar
   • Raspberry Powder - Organic: 0.0062 lbs/bar
   • Chia Seeds - Organic: 0.0028 lbs/bar
   • Lemon Powder - Organic: 0.0018 lbs/bar
   • Sea Salt: 0.0001 lbs/bar

✅ SUFFICIENT INGREDIENTS (3 items):
   • Date Powder - Organic
     - Need: 192.49 lbs (50,654 bars × 0.0038 lbs/bar)
     - Have: 6,458.14 lbs
     - Surplus: 6,265.65 lbs ✓
   
   • Chia Seeds - Organic
     - Need: 141.83 lbs (50,654 bars × 0.0028 lbs/bar)
     - Have: 1,996.61 lbs
     - Surplus: 1,854.78 lbs ✓
   
   • Sea Salt
     - Need: 5.07 lbs (50,654 bars × 0.0001 lbs/bar)
     - Have: 536.55 lbs
     - Surplus: 531.48 lbs ✓

❌ INSUFFICIENT INGREDIENTS (6 items):
   • Fig Paste - Organic
     - Need: 1,646.26 lbs (50,654 bars × 0.0325 lbs/bar)
     - Have: 489.29 lbs
     - ⚠️ SHORT: 1,156.97 lbs
     - Max bars possible: 15,055 bars (489.29 ÷ 0.0325)
   
   • Date Paste - Al Barakah - Organic
     - Need: 1,453.77 lbs (50,654 bars × 0.0287 lbs/bar)
     - Have: 0.00 lbs
     - ⚠️ SHORT: 1,453.77 lbs
     - Max bars possible: 0 bars (NO STOCK)
   
   • Hemp Seeds - Organic
     - Need: 486.28 lbs (50,654 bars × 0.0096 lbs/bar)
     - Have: 199.48 lbs
     - ⚠️ SHORT: 286.80 lbs
     - Max bars possible: 20,779 bars (199.48 ÷ 0.0096)
   
   • Sunflower Seed Butter - Organic
     - Need: 486.28 lbs (50,654 bars × 0.0096 lbs/bar)
     - Have: 1.90 lbs
     - ⚠️ SHORT: 484.38 lbs
     - Max bars possible: 198 bars (1.90 ÷ 0.0096)
   
   • Raspberry Powder - Organic
     - Need: 314.05 lbs (50,654 bars × 0.0062 lbs/bar)
     - Have: 99.36 lbs
     - ⚠️ SHORT: 214.69 lbs
     - Max bars possible: 16,026 bars (99.36 ÷ 0.0062)
   
   • Lemon Powder - Organic
     - Need: 91.18 lbs (50,654 bars × 0.0018 lbs/bar)
     - Have: 71.11 lbs
     - ⚠️ SHORT: 20.07 lbs
     - Max bars possible: 39,506 bars (71.11 ÷ 0.0018)

───────────────────────────────────────────────────────────────
[C] PACKAGING AVAILABILITY ANALYSIS
───────────────────────────────────────────────────────────────

[C1] SINGLE BAR PACKAGING (Film Wrappers)
   • SKU: Single Bar Packaging - Raspberry Lemon
   • Required: 50,654 wrappers (1 per bar)
   • On Hand: 8,399 wrappers
   • Status: ❌ SHORT by 42,255 wrappers

[C2] MULTI-PACK PACKAGING (Display Boxes)
   • SKU: 12 Pack Caddy - Raspberry Lemon
   • Pack Size: 12 bars per box
   • Required: 4,222 boxes
     Calculation: 50,654 ÷ 12 = 4,221.17 → rounded up to 4,222 boxes
   • On Hand: 2,111 boxes
   • Status: ❌ SHORT by 2,111 boxes (25,332 bars worth)

───────────────────────────────────────────────────────────────
[D] FINAL VERDICT
───────────────────────────────────────────────────────────────

❌ **PRODUCTION NOT FEASIBLE**

Critical shortages detected across multiple categories:
   • 6 ingredient shortages
   • 2 packaging shortages

🛒 IMMEDIATE PROCUREMENT REQUIRED FOR OCTOBER PRODUCTION:

PRIORITY 1 - CRITICAL INGREDIENTS (Zero Stock):
   ⚠️ Date Paste - Al Barakah - Organic: Order 1,453.77 lbs IMMEDIATELY

PRIORITY 2 - HIGH VOLUME SHORTAGES:
   • Fig Paste - Organic: Order 1,156.97 lbs
   • Sunflower Seed Butter - Organic: Order 484.38 lbs
   • Hemp Seeds - Organic: Order 286.80 lbs
   • Raspberry Powder - Organic: Order 214.69 lbs
   • Lemon Powder - Organic: Order 20.07 lbs

PACKAGING ORDERS:
   • Single Bar Wrappers (Raspberry Lemon): Order 42,255 units
   • 12-Pack Display Boxes: Order 2,111 boxes

📊 MAXIMUM FEASIBLE PRODUCTION WITH CURRENT INVENTORY:
   • 0 bars (limited by Date Paste - Al Barakah - Organic)
   
   Note: Even if Date Paste is procured, Sunflower Seed Butter limits
   production to only 198 bars.

💰 ESTIMATED PROCUREMENT COST IMPACT:
   • Total ingredient shortage: ~3,616.68 lbs across 6 ingredients
   • Total packaging shortage: 42,255 wrappers + 2,111 boxes

⏰ PRODUCTION TIMELINE IMPACT:
   If all ingredients ordered today:
   • Lead time for ingredients: ~2-3 weeks
   • October production deadline: At risk
   • Recommend expedited shipping for critical items

═══════════════════════════════════════════════════════════════
```

---

## Example 4: Handling Missing Data Gracefully

**User Query:** "Can we make 5,000 Maca Chocolate bars in October?"

**Proper Response:**
```
═══════════════════════════════════════════════════════════════
PRODUCTION FEASIBILITY ANALYSIS
═══════════════════════════════════════════════════════════════

📊 BAR: Maca Chocolate
📦 REQUESTED QUANTITY: 5,000 bars
📅 TARGET MONTH: October

───────────────────────────────────────────────────────────────
[A] CURRENT INVENTORY STATUS
───────────────────────────────────────────────────────────────
• Bars On Hand: 0 bars
• October Forecast: 237 bars
• Production Required: 5,000 bars (significantly above forecast)

───────────────────────────────────────────────────────────────
[B] INGREDIENT AVAILABILITY ANALYSIS
───────────────────────────────────────────────────────────────

⚠️ **RECIPE DATA NOT AVAILABLE**

The ingredient recipe for "Maca Chocolate" is not found in the current 
dataset. Cannot calculate precise ingredient requirements.

**Action Required:**
Please provide the ingredient breakdown (lbs per bar) for Maca Chocolate
to complete this analysis.

───────────────────────────────────────────────────────────────
[C] PACKAGING AVAILABILITY ANALYSIS
───────────────────────────────────────────────────────────────

[C1] SINGLE BAR PACKAGING (Film Wrappers)
   • SKU: <NA> (Not configured in system)
   • Status: ❌ NO PACKAGING SKU AVAILABLE
   
   **Action Required:**
   Contact procurement to set up packaging SKU for Maca Chocolate

[C2] MULTI-PACK PACKAGING (Display Boxes)
   • Status: No multi-pack configuration found
   
───────────────────────────────────────────────────────────────
[D] FINAL VERDICT
───────────────────────────────────────────────────────────────

⚠️ **ANALYSIS INCOMPLETE - DATA GAPS DETECTED**

Cannot complete production feasibility analysis due to:
   1. Missing ingredient recipe data
   2. No packaging SKU configured

**Next Steps:**
   1. Obtain ingredient formula for Maca Chocolate
   2. Configure packaging SKUs in inventory system
   3. Re-run analysis once data is available

**Note:** Based on production forecast data, Maca Chocolate has zero 
inventory and only 237 bars forecasted for October. A 5,000-bar order 
represents a 2,110% increase over forecast—please verify demand.

═══════════════════════════════════════════════════════════════
```

---

## Example 5: Multi-Bar Comparative Query

**User Query:** "Show me all bars we can produce at least 10,000 units of in November"

**Proper Response:**
```
═══════════════════════════════════════════════════════════════
MULTI-BAR PRODUCTION FEASIBILITY ANALYSIS
═══════════════════════════════════════════════════════════════

📊 TARGET: 10,000 bars per SKU
📅 MONTH: November
🔍 TOTAL SKUS ANALYZED: 20

───────────────────────────────────────────────────────────────
✅ FULLY FEASIBLE (8 bars)
───────────────────────────────────────────────────────────────

All ingredients and packaging sufficient for 10,000+ bars:

1. **Almond Butter Chocolate**
   • Current inventory: 52,857 bars
   • Ingredients: All sufficient
   • Packaging: 73,140 wrappers + 12,492 boxes available
   
2. **Blueberry Vanilla**
   • Current inventory: 29,865 bars
   • Ingredients: All sufficient
   • Packaging: 668,357 wrappers + 15,004 boxes available
   
3. **Lemon Cashew**
   • Current inventory: 20,384 bars
   • Ingredients: All sufficient
   • Packaging: 31,339 wrappers + 4,380 boxes available

[... continue for remaining 5 bars ...]

───────────────────────────────────────────────────────────────
⚠️ PARTIAL FEASIBLE (7 bars)
───────────────────────────────────────────────────────────────

Can produce LESS than 10,000 bars due to constraints:

1. **Raspberry Lemon**
   • Max feasible: 8,532 bars
   • Limiting factor: Fig Paste - Organic (only 489.29 lbs available)
   • Shortage: Need 325 lbs more to reach 10,000 bars
   
2. **Astounding Almond Butter Jelly**
   • Max feasible: 9,200 bars
   • Limiting factor: Date Paste - Al Barakah - Organic
   • Shortage: Need 156 lbs more to reach 10,000 bars

[... continue for remaining 5 bars ...]

───────────────────────────────────────────────────────────────
❌ NOT FEASIBLE (5 bars)
───────────────────────────────────────────────────────────────

Cannot produce 10,000 bars - critical shortages:

1. **Maca Chocolate**
   • Current inventory: 0 bars
   • Missing: Complete recipe data
   • Status: Cannot analyze
   
2. **ROC Yo! Almond Butter Cookie**
   • Current inventory: 0 bars
   • Max feasible: 3,200 bars
   • Critical shortage: Almond Butter - ROC (need 420 lbs, have 228 lbs)

[... continue for remaining 3 bars ...]

───────────────────────────────────────────────────────────────
📊 SUMMARY STATISTICS
───────────────────────────────────────────────────────────────

• Fully Feasible: 8 bars (40%)
• Partially Feasible: 7 bars (35%)
• Not Feasible: 5 bars (25%)

🛒 Top 3 Constraining Ingredients:
   1. Date Paste - Al Barakah - Organic (affects 6 bars)
   2. Fig Paste - Organic (affects 4 bars)
   3. Almond Butter - ROC (affects 3 bars)

💡 Recommendation: Prioritize procurement of Date Paste to unlock 
   production capacity for 6 additional bar varieties.

═══════════════════════════════════════════════════════════════
```

---

## Key Formatting Rules Summary

### ✅ DO:
- Use clear section headers with divider lines
- Bullet points for every list item
- Consistent spacing and alignment
- Show calculations explicitly
- Group similar items (sufficient vs insufficient)
- Use visual symbols (✅❌⚠️📊🛒💰⏰💡)
- Include context and reasoning
- Provide actionable next steps

### ❌ DON'T:
- Run ingredients together in paragraphs
- Assume bar names without confirmation
- Skip packaging analysis
- Leave out units (lbs, bars, boxes)
- Provide incomplete analysis
- Use inconsistent formatting
- Ignore edge cases (zero stock, missing data)

---

## Testing Checklist

When implementing this system, test with:
1. Ambiguous bar names ("protein bars", "almond butter")
2. Exact bar names ("Raspberry Lemon")
3. Non-existent bars ("Unicorn Surprise")
4. Edge cases (zero inventory, missing data)
5. Multi-bar queries ("all bars", "bars using ingredient X")
6. Month-specific queries (October vs November vs December)
7. Large quantity requests (above forecast)
8. Small quantity requests (below current inventory)

Each should produce properly formatted, complete responses.
