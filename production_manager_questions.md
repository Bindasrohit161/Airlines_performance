# 5 Business-Driven Production Manager Questions

## Question 1: Production Feasibility Assessment
**"Can we fulfill the October production requirement of 10,654 bars for Raspberry Lemon, and what specific materials do I need to order immediately to make this happen?"**

*Expected Analysis:*
- Check all 9 ingredients for Raspberry Lemon
- Identify Fig Paste shortage (need 346.26 lbs, only have 489.29 lbs on hand)
- Identify Date Paste - Al Barakah shortage (need 305.77 lbs, have 0)
- Identify Sunflower Seed Butter shortage (need 102.28 lbs, have 1.9 lbs)
- Check single bar packaging (need 10,654, only have 8,399 - SHORT 2,255 wrappers)
- Conclusion: Maximum production = 8,399 bars (limited by packaging)
- Immediate actions: Order 2,255 wrappers + 305.77 lbs Date Paste + 100.38 lbs Sunflower Seed Butter

## Question 2: Multi-Product Ingredient Optimization
**"We're running low on Almond Butter (0 lbs on hand) and Date Paste - Al Barakah (0 lbs). Which bars will be affected this month and what's the total quantity we need to order to maintain production?"**

*Expected Analysis:*
- Identify all bars using these ingredients
- Almond Butter needed by: Lemon Cashew, ROC Yo! Berry Bounce, Yo! Strawberry
- October need: 31.92 lbs total across all products
- Date Paste - Al Barakah needed by: Almond Butter Chocolate, Almond Butter Vanilla, Blueberry Vanilla, Dark Chocolate Protein, Lemon Cashew, Raspberry Lemon, Yo! Cookie Dough
- October need: 305.77 lbs total
- Priority ordering: Both ingredients show "Order by October" - IMMEDIATE ACTION REQUIRED

## Question 3: Packaging Bottleneck Analysis
**"Which of our high-volume bars (>50,000 units forecast) are at risk of packaging shortages in the next 3 months, and should we prioritize single wrappers or multi-pack boxes?"**

*Expected Analysis:*
- High-volume bars: Yo! Cookie Dough (112,000 forecast), Yo! Chocolate Brownie (81,642 forecast), Almond Butter Chocolate (54,967 forecast)
- Yo! Chocolate Brownie: Sufficient single packs (95,478 available), but no multi-pack data
- Yo! Cookie Dough: Sufficient single packs (150,102 available), no multi-pack data  
- Almond Butter Chocolate: All packaging sufficient
- Priority: Single wrappers more critical as they're required for ALL production

## Question 4: Critical Path Production Planning
**"If I can only produce 3 bar varieties in November due to equipment maintenance, which products should I prioritize based on inventory coverage and customer demand?"**

*Expected Analysis:*
- Calculate inventory coverage: onHand ÷ (monthly average forecast)
- Identify critical bars with <1 month coverage
- Consider November production needs (novemberNeed column)
- Top priorities:
  1. Yo! Chocolate Brownie: 27,214 bars needed, 0.8 months coverage
  2. Raspberry Lemon: 8,966 bars needed, 0.3 months coverage  
  3. Almond Butter Vanilla: 4,963 bars needed, 0.4 months coverage
- These have highest combination of low coverage + high demand

## Question 5: Supply Chain Risk Mitigation
**"What ingredients or packaging materials have lead time risks (requiring December orders) that could disrupt our Q1 2025 production if we don't plan ahead?"**

*Expected Analysis:*
- Scan for "Order by December" items
- December-critical ingredients:
  - Hemp Seeds (134.32 lbs for Raspberry Lemon)
  - Date Paste - Royal Palm (160.07 lbs for Vanilla Pecan)
  - Organic Pecans (91.28 lbs for Vanilla Pecan)
  - Chia Seeds (7.67 lbs for Vanilla Pecan)
  - Cinnamon Powder (0.55 lbs for Vanilla Pecan)
- December-critical packaging:
  - Raspberry Lemon: 788 multi-pack boxes needed
- Risk assessment: Vanilla Pecan has 5 different December dependencies - highest risk
- Recommendation: Place orders by mid-November to ensure Q1 readiness

---

## How These Questions Test the System

1. **Question 1** tests understanding of multi-constraint production limits
2. **Question 2** tests ingredient aggregation across multiple products
3. **Question 3** tests filtering and prioritization based on volume thresholds
4. **Question 4** tests calculated metrics (coverage) combined with business logic
5. **Question 5** tests forward-looking risk identification and planning

Each question requires the LLM to:
- Navigate the one-to-many data structure
- Aggregate data appropriately
- Apply business logic and constraints
- Provide specific, actionable recommendations with quantities