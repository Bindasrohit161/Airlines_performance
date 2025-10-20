# Consolidated Production and Inventory Data Structure

## Master Data Schema

The consolidated structure integrates:
1. **Bar Production Requirements** (ingredients per bar)
2. **Production Gap Analysis** (monthly forecasts and needs)
3. **Ingredient Inventory Status** (current stock and ordering needs)
4. **Packaging Inventory** (single and multi-pack availability)

## Example: Raspberry Lemon Bar - Complete Data Profile

```json
{
  "bar_id": "raspberry_lemon",
  "bar_name": "Raspberry Lemon",
  
  "production_metrics": {
    "current_inventory": {
      "finished_bars_on_hand": 3780,
      "status": "below_forecast_needs"
    },
    
    "forecast_demand": {
      "october_2024": 14434,
      "november_2024": 8966,
      "december_2024": 15151,
      "total_3month_demand": 38551
    },
    
    "production_requirements": {
      "october_need": 10654,
      "november_need": 8966,
      "december_need": 15151,
      "total_production_needed": 34771,
      "production_priority": "HIGH",
      "gap_analysis": "Immediate production needed - October shortfall of 10,654 bars"
    }
  },
  
  "ingredient_requirements": {
    "recipe_per_bar": [
      {"ingredient": "Date Paste - Royal Palm - Organic", "lbs_per_bar": 0.0325, "primary": true},
      {"ingredient": "Almond Butter - Organic", "lbs_per_bar": 0.0287, "primary": true},
      {"ingredient": "Raspberry Powder - Organic", "lbs_per_bar": 0.0038},
      {"ingredient": "Chia Seeds - Organic", "lbs_per_bar": 0.0096},
      {"ingredient": "Hemp Seeds - Organic", "lbs_per_bar": 0.0096},
      {"ingredient": "Fig Paste - Organic", "lbs_per_bar": 0.0062},
      {"ingredient": "Lemon Powder - Organic", "lbs_per_bar": 0.0028},
      {"ingredient": "Sea Salt", "lbs_per_bar": 0.0018},
      {"ingredient": "Vanilla (Ground) - Organic", "lbs_per_bar": 0.0001}
    ],
    
    "total_ingredient_weight_per_bar": 0.0951,
    
    "monthly_ingredient_needs": {
      "october": {
        "Date Paste - Royal Palm - Organic": 346.26,
        "Almond Butter - Organic": 305.77,
        "Raspberry Powder - Organic": 40.48,
        "Chia Seeds - Organic": 102.28,
        "Hemp Seeds - Organic": 102.28,
        "Fig Paste - Organic": 66.05,
        "Lemon Powder - Organic": 29.83,
        "Sea Salt": 19.18,
        "Vanilla (Ground) - Organic": 1.07
      },
      "november": {
        "Date Paste - Royal Palm - Organic": 291.40,
        "Almond Butter - Organic": 257.29,
        "Raspberry Powder - Organic": 34.07,
        "Chia Seeds - Organic": 86.07,
        "Hemp Seeds - Organic": 86.07,
        "Fig Paste - Organic": 55.59,
        "Lemon Powder - Organic": 25.10,
        "Sea Salt": 16.14,
        "Vanilla (Ground) - Organic": 0.90
      },
      "december": {
        "Date Paste - Royal Palm - Organic": 492.41,
        "Almond Butter - Organic": 434.83,
        "Raspberry Powder - Organic": 57.57,
        "Chia Seeds - Organic": 145.45,
        "Hemp Seeds - Organic": 145.45,
        "Fig Paste - Organic": 93.94,
        "Lemon Powder - Organic": 42.42,
        "Sea Salt": 27.27,
        "Vanilla (Ground) - Organic": 1.52
      }
    }
  },
  
  "ingredient_inventory_status": {
    "critical_ingredients": [
      {
        "ingredient": "Fig Paste - Organic",
        "on_hand_lbs": 489.29,
        "total_3mo_need": 215.58,
        "status": "CRITICAL",
        "october_gap": 143.04,
        "november_gap": -148.36,
        "december_gap": -640.77,
        "action": "Order 148.36 lbs by November",
        "risk_level": "HIGH - Will stockout in November"
      },
      {
        "ingredient": "Hemp Seeds - Organic",
        "on_hand_lbs": 199.48,
        "total_3mo_need": 333.80,
        "status": "WARNING",
        "october_gap": 97.20,
        "november_gap": 11.13,
        "december_gap": -134.32,
        "action": "Order 134.32 lbs by December",
        "risk_level": "MEDIUM - December stockout risk"
      },
      {
        "ingredient": "Raspberry Powder - Organic",
        "on_hand_lbs": 99.36,
        "total_3mo_need": 132.12,
        "status": "WARNING",
        "october_gap": 33.31,
        "november_gap": -22.28,
        "december_gap": -116.22,
        "action": "Order 22.28 lbs by November",
        "risk_level": "HIGH - November stockout"
      }
    ],
    
    "sufficient_ingredients": [
      {"ingredient": "Date Paste - Royal Palm - Organic", "on_hand_lbs": 14513.84, "coverage_months": ">3"},
      {"ingredient": "Almond Butter - Organic", "on_hand_lbs": 7560, "coverage_months": ">3"},
      {"ingredient": "Chia Seeds - Organic", "on_hand_lbs": 1996.61, "coverage_months": ">3"},
      {"ingredient": "Lemon Powder - Organic", "on_hand_lbs": 71.11, "coverage_months": ">3"},
      {"ingredient": "Sea Salt", "on_hand_lbs": 536.55, "coverage_months": ">3"},
      {"ingredient": "Vanilla (Ground) - Organic", "on_hand_lbs": 127.95, "coverage_months": ">3"}
    ]
  },
  
  "packaging_status": {
    "single_bar_packaging": {
      "item": "Single Bar Packaging - Raspberry Lemon",
      "on_hand_units": 8399,
      "total_3mo_need": 34771,
      "status": "CRITICAL",
      "october_gap": -2255,
      "november_gap": -11221,
      "december_gap": -26372,
      "action": "Order 2,255 units immediately for October",
      "risk_assessment": "IMMEDIATE ACTION REQUIRED - Cannot meet October production"
    },
    
    "multi_pack_packaging": {
      "item": "12 Pack Caddy - Raspberry Lemon",
      "pack_size": 12,
      "on_hand_boxes": 2111,
      "monthly_box_needs": {
        "october": 888,
        "november": 748,
        "december": 1263
      },
      "total_3mo_boxes_need": 2899,
      "status": "CRITICAL",
      "october_gap": 1223,
      "november_gap": 475,
      "december_gap": -788,
      "action": "Order 788 boxes by December",
      "bars_equivalent": "Each box holds 12 bars"
    }
  },
  
  "production_constraints": {
    "bottlenecks": [
      {
        "type": "packaging",
        "component": "Single Bar Packaging",
        "impact": "Cannot produce October requirement without immediate packaging order",
        "severity": "CRITICAL"
      },
      {
        "type": "ingredient",
        "component": "Fig Paste - Organic",
        "impact": "November production at risk",
        "severity": "HIGH"
      },
      {
        "type": "ingredient",
        "component": "Raspberry Powder - Organic",
        "impact": "November production at risk",
        "severity": "HIGH"
      }
    ],
    
    "maximum_production_capacity": {
      "october": 8399,  // Limited by single bar packaging
      "november": 0,    // Blocked by ingredient shortage
      "december": 0,    // Blocked by multiple shortages
      "note": "Production limited by most constraining factor"
    }
  },
  
  "supply_chain_actions": {
    "immediate_orders": [
      {
        "priority": 1,
        "item": "Single Bar Packaging - Raspberry Lemon",
        "quantity": "2,255 units minimum",
        "deadline": "Before October production",
        "impact": "Blocks all October production"
      }
    ],
    
    "november_orders": [
      {
        "priority": 2,
        "item": "Fig Paste - Organic",
        "quantity": "148.36 lbs",
        "deadline": "Early November",
        "impact": "Blocks November production"
      },
      {
        "priority": 2,
        "item": "Raspberry Powder - Organic",
        "quantity": "22.28 lbs",
        "deadline": "Early November",
        "impact": "Blocks November production"
      },
      {
        "priority": 3,
        "item": "Single Bar Packaging - Raspberry Lemon",
        "quantity": "11,221 units",
        "deadline": "Before November production",
        "impact": "Blocks November production"
      }
    ],
    
    "december_orders": [
      {
        "priority": 4,
        "item": "Hemp Seeds - Organic",
        "quantity": "134.32 lbs",
        "deadline": "Early December"
      },
      {
        "priority": 4,
        "item": "12 Pack Caddy boxes",
        "quantity": "788 boxes",
        "deadline": "Mid December"
      }
    ]
  },
  
  "financial_metrics": {
    "inventory_value": {
      "finished_goods": 3780,
      "ingredient_allocation": "Calculated based on recipe percentages",
      "packaging_allocation": "Single + multi-pack inventory"
    },
    
    "production_cost_factors": {
      "ingredient_cost_per_bar": "Sum of (ingredient_lbs × ingredient_price)",
      "packaging_cost_per_bar": "Single wrap + allocated caddy cost",
      "total_variable_cost": "Ingredients + Packaging per bar"
    }
  },
  
  "decision_support": {
    "production_feasibility": {
      "october": "BLOCKED - Need immediate packaging order",
      "november": "AT RISK - Multiple ingredient shortages",
      "december": "AT RISK - Cumulative shortages"
    },
    
    "recommendations": [
      "1. URGENT: Order single bar packaging immediately (2,255+ units)",
      "2. Place November ingredient orders now (Fig Paste, Raspberry Powder)",
      "3. Consider increasing safety stock for critical ingredients",
      "4. Review forecast accuracy - 34,771 bars needed vs 3,780 on hand",
      "5. Evaluate alternative suppliers for critical components"
    ],
    
    "risk_score": "HIGH - Multiple supply chain bottlenecks threatening production"
  }
}
```

## Data Relationships and Query Capabilities

### 1. Cross-Reference Capabilities
- **Bar → Ingredients**: Recipe and monthly needs calculation
- **Ingredients → Bars**: Which bars use each ingredient
- **Inventory → Production**: Constraint identification
- **Forecast → Supply Chain**: Order timing and quantities

### 2. Key Metrics for LLM Queries
- **Production Feasibility**: Can we meet forecast with current inventory?
- **Bottleneck Analysis**: What's limiting production?
- **Order Priorities**: What needs ordering first?
- **Cost Analysis**: Total cost to meet forecast
- **Risk Assessment**: Supply chain vulnerability points

### 3. Query Examples This Structure Supports

1. **"What's blocking Raspberry Lemon production?"**
   - Answer: Single bar packaging (immediate), Fig Paste and Raspberry Powder (November)

2. **"How many bars can we actually produce this month?"**
   - Answer: Maximum 8,399 bars limited by packaging availability

3. **"What's the total ingredient cost for October production?"**
   - Answer: Calculate from ingredient_requirements × october_need × ingredient_prices

4. **"Which ingredients are shared between bars?"**
   - Answer: Cross-reference all bar recipes for common ingredients

5. **"What's our supply chain risk for Q4?"**
   - Answer: Aggregate all critical and warning status items across all bars

## Implementation Benefits

1. **Single Source of Truth**: All data connected in one structure
2. **Constraint Visibility**: Immediately see what limits production
3. **Action Prioritization**: Clear ordering priorities with deadlines
4. **Risk Management**: Identify bottlenecks before they impact production
5. **Cost Optimization**: Understand total costs and optimize ordering
6. **Forecast Accuracy**: Compare actual capacity to forecast demand

## Data Update Frequency

- **Daily**: Inventory levels (on-hand quantities)
- **Weekly**: Production completion and forecast adjustments
- **Monthly**: Forecast updates and supplier lead times
- **Real-time**: Order placements and receipts

This structure enables comprehensive analysis while maintaining clarity for both human users and LLM processing.