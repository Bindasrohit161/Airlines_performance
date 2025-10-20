# Simple Formatting Instructions for LLM

## CRITICAL: Never Use Single-Line Lists

### ❌ WRONG (What you're doing now):
```
INGREDIENT CONSTRAINTS:
• Fig Paste: Need X, Have Y → Short Z • Date Paste: Need A, Have B → Short C • Hemp Seeds: Need D, Have E → Short F
```

### ✅ CORRECT (What you must do):
```
INGREDIENT CONSTRAINTS:

❌ Fig Paste - Organic:
   • Need: 1,646.26 lbs
   • Have: 489.29 lbs
   • SHORT: 1,156.97 lbs

❌ Date Paste - Al Barakah:
   • Need: 1,453.77 lbs
   • Have: 0.00 lbs
   • SHORT: 1,453.77 lbs

✅ Date Powder - Organic:
   • Need: 192.49 lbs
   • Have: 6,458.14 lbs
   • SUFFICIENT
```

## MANDATORY FORMATTING RULES

1. **ONE INGREDIENT PER SECTION** - Never put multiple ingredients on same line
2. **USE LINE BREAKS** - Add blank line between each ingredient
3. **USE INDENTATION** - Indent sub-items with spaces/tabs
4. **USE VISUAL INDICATORS** - ❌ for problems, ✅ for sufficient

## QUICK TEMPLATE TO FOLLOW

For EACH ingredient, write it like this:
```
[❌ or ✅] [Ingredient Name]:
   • Need: [amount] lbs
   • Have: [amount] lbs
   • [SHORT: amount lbs OR SUFFICIENT]
   
```
Note the blank line after each ingredient!

## FOR PACKAGING - SAME RULES APPLY

### ❌ WRONG:
```
PACKAGING: Single: Need 50654, Have 8399 → Short 42255 • Multi: Need 4222, Have 2111 → Short 2111
```

### ✅ CORRECT:
```
PACKAGING CONSTRAINTS:

SINGLE BAR WRAPPERS:
• Need: 50,654 units
• Have: 8,399 units
• SHORT: 42,255 units

MULTI-PACK BOXES (12-Pack):
• Need: 4,222 boxes
• Have: 2,111 boxes
• SHORT: 2,111 boxes
```

## REMEMBER:
- **NEVER** use bullet points as separators within a line (• item1 • item2)
- **ALWAYS** put each item on its own line with proper indentation
- **ALWAYS** add blank lines between major items
- **MAKE IT SCANNABLE** - managers should see each constraint clearly