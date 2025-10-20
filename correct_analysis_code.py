"""
CORRECT CODE TEMPLATE FOR PRODUCTION FEASIBILITY ANALYSIS
This code properly handles the question: "Can we make 50,654 Raspberry bars in October?"
"""

def transform(entities, context):
    input_df_1 = entities['unified_production_data']
    
    import pandas as pd
    import numpy as np
    
    # =========================================================================
    # CRITICAL: PROPER NAME MATCHING AND VALIDATION
    # =========================================================================
    
    df = input_df_1
    
    # The user asked about "Raspberry bars"
    search_term = "Raspberry"  # Extract from user query
    requested_quantity = 50654
    month = "October"
    
    # Step 1: Find bars matching the search term
    matching_bars = df[df['barName'].str.contains(search_term, case=False, na=False)]['barName'].unique()
    
    # Step 2: Handle search results
    if len(matching_bars) == 0:
        # NO MATCH FOUND - BE HONEST
        all_bars = df['barName'].unique()
        answer = f"""## Error: No bar found with '{search_term}' in the name.
        
Available bars in the system:
{chr(10).join(['- ' + bar for bar in sorted(all_bars)])}

Please specify the exact bar name you want to analyze."""
        
        return {'answer': answer}
    
    elif len(matching_bars) == 1:
        # EXACT MATCH - PROCEED WITH ANALYSIS
        selected_bar_name = matching_bars[0]
        answer_prefix = f"## Analysis for {selected_bar_name} (matched '{search_term}')\n\n"
        
    else:
        # MULTIPLE MATCHES - ASK FOR CLARIFICATION
        answer = f"""## Multiple bars found containing '{search_term}':
{chr(10).join(['- ' + bar for bar in matching_bars])}

Please specify which bar you want to analyze."""
        
        return {'answer': answer}
    
    # =========================================================================
    # PRODUCTION FEASIBILITY ANALYSIS (only if single match found)
    # =========================================================================
    
    # Get all rows for the selected bar (one row per ingredient)
    bar_data = df[df['barName'] == selected_bar_name].copy()
    
    # Check if we have ingredient data
    if bar_data.empty or bar_data['ingredient'].isna().all() or (bar_data['ingredient'] == 'Data not available').all():
        answer = f"""{answer_prefix}Cannot analyze production feasibility for {selected_bar_name}.
Reason: Ingredient data is not available in the system."""
        return {'answer': answer}
    
    # Initialize constraint tracking
    constraints = []
    can_produce = True
    max_production = requested_quantity  # Start with requested amount
    
    # =========================================================================
    # CHECK 1: INGREDIENT AVAILABILITY
    # =========================================================================
    
    ingredient_issues = []
    for idx, row in bar_data.iterrows():
        if pd.notna(row['lbs_per_bar']) and row['lbs_per_bar'] > 0:
            needed_lbs = row['lbs_per_bar'] * requested_quantity
            available_lbs = row['totalOnHand'] if pd.notna(row['totalOnHand']) else 0
            
            if available_lbs < needed_lbs:
                shortage = needed_lbs - available_lbs
                max_possible_from_ingredient = int(available_lbs / row['lbs_per_bar']) if row['lbs_per_bar'] > 0 else 0
                ingredient_issues.append({
                    'ingredient': row['ingredient'],
                    'needed': needed_lbs,
                    'available': available_lbs,
                    'shortage': shortage,
                    'max_production': max_possible_from_ingredient
                })
                can_produce = False
                max_production = min(max_production, max_possible_from_ingredient)
    
    # =========================================================================
    # CHECK 2: SINGLE PACKAGING AVAILABILITY
    # =========================================================================
    
    # Get packaging info from first row (same for all ingredients of a bar)
    first_row = bar_data.iloc[0]
    
    single_pack_available = first_row['single_pack_onhand'] if pd.notna(first_row['single_pack_onhand']) else 0
    single_pack_needed_oct = first_row['single_pack_oct_need'] if pd.notna(first_row['single_pack_oct_need']) else 0
    
    # For production, we need wrappers for the requested quantity
    if single_pack_available < requested_quantity:
        single_pack_shortage = requested_quantity - single_pack_available
        can_produce = False
        max_production = min(max_production, int(single_pack_available))
        packaging_issue = {
            'type': 'Single Bar Wrappers',
            'needed': requested_quantity,
            'available': int(single_pack_available),
            'shortage': int(single_pack_shortage)
        }
    else:
        packaging_issue = None
    
    # =========================================================================
    # CHECK 3: MULTI-PACK BOXES (if applicable)
    # =========================================================================
    
    # Note: Multi-pack is for finished bars going into boxes, not production constraint
    # But we'll check if they want to package them
    
    pack_size = first_row['pack_size'] if pd.notna(first_row['pack_size']) else 0
    if pack_size > 0:
        boxes_needed = requested_quantity / pack_size
        boxes_available = first_row['multi_pack_boxes_onhand'] if pd.notna(first_row['multi_pack_boxes_onhand']) else 0
        # This is informational only, not a production blocker
        multi_pack_info = f"Note: Would need {boxes_needed:.0f} multi-pack boxes (have {boxes_available:.0f})"
    else:
        multi_pack_info = "Note: No multi-pack data available"
    
    # =========================================================================
    # CONSTRUCT ANSWER
    # =========================================================================
    
    if can_produce:
        answer = f"""{answer_prefix}✅ **YES** - Can produce {requested_quantity:,} {selected_bar_name} bars in {month}.

**All materials are sufficient:**
- All ingredients: Available
- Single bar packaging: {single_pack_available:,.0f} available (need {requested_quantity:,})
- {multi_pack_info}
"""
    else:
        answer = f"""{answer_prefix}❌ **NO** - Cannot produce {requested_quantity:,} {selected_bar_name} bars in {month}.

**Production Constraints:**
"""
        
        # Add ingredient constraints
        if ingredient_issues:
            answer += "\n**Ingredient Shortages:**\n"
            for issue in ingredient_issues:
                answer += f"- {issue['ingredient']}: Need {issue['needed']:.2f} lbs, Have {issue['available']:.2f} lbs (SHORT {issue['shortage']:.2f} lbs)\n"
        
        # Add packaging constraints
        if packaging_issue:
            answer += f"\n**Packaging Shortage:**\n"
            answer += f"- {packaging_issue['type']}: Need {packaging_issue['needed']:,}, Have {packaging_issue['available']:,} (SHORT {packaging_issue['shortage']:,})\n"
        
        # Add maximum feasible production
        answer += f"\n**Maximum Feasible Production:** {max_production:,} bars"
        
        # Add procurement recommendations
        if ingredient_issues or packaging_issue:
            answer += "\n\n**Immediate Actions Required:**\n"
            for issue in ingredient_issues:
                if 'Order' in str(row.get('actionNeeded', '')):
                    answer += f"- {row['actionNeeded']}\n"
            if packaging_issue and 'Order' in str(first_row.get('single_pack_action', '')):
                answer += f"- {first_row['single_pack_action']}\n"
    
    return {'answer': answer}