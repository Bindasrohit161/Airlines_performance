# Optimized version of final recommendations dataframe creation

# Create final recommendations dataframe for all customers from last date
print("\n📊 Creating final recommendations dataframe for all customers...")

# Get the last date from test period
last_evaluation_date = test_end_date

# OPTIMIZATION 1: Pre-filter train_data once (date filter applied once, not per user)
# Filter to only rows before last_evaluation_date, then group by customer_id
train_data_filtered = train_data[train_data['delivery_date'] < last_evaluation_date]
train_data_by_user = {user_id: user_df for user_id, user_df in train_data_filtered.groupby('customer_id')}

# Get all customers from all segments
all_customers = list(train_user_data.keys())

print(f"📊 Generating recommendations for {len(all_customers)} customers from {last_evaluation_date.strftime('%Y-%m-%d')}")

# OPTIMIZATION 2: Use list comprehension with pre-filtered data
# Only process customers that have training data
final_recommendations_data = []

for user_id in all_customers:
    # O(1) dictionary lookup instead of O(n) filtering
    user_train_orders = train_data_by_user.get(user_id)
    
    # Skip if no training data
    if user_train_orders is None or len(user_train_orders) == 0:
        continue
    
    # Generate recommendations for the last date
    recommendations = system.get_realistic_high_recall_recommendations(
        user_id, user_train_orders, last_evaluation_date, use_dynamic_k=True
    )
    
    # Skip if no recommendations
    if not recommendations:
        continue
    
    # Get customer segment (lookup once per user)
    customer_segment = segments.get(user_id, {}).get('segment', 'Unknown')
    
    # OPTIMIZATION 3: Use list comprehension for building recommendations
    # More efficient than appending in a loop
    user_recommendations = [
        {
            'sku_name': rec['product_name'],
            'sku_code': rec['sku_code'],
            'show_recommendation': True,
            'recommendation_type': 'Balanced_Market_Basket_Collaborative_Filtering',
            'recommendation_score': rec['score'],
            'recommendation_date': last_evaluation_date,
            'predicted_quantity': rec['predicted_quantity'],
            'customer_id': user_id,
            'category': rec['category'],
            'algo_type': 'Balanced_Market_Basket_Collaboarative_Filtering'
        }
        for rec in recommendations
    ]
    final_recommendations_data.extend(user_recommendations)

# Create the final dataframe
final_recommendations_df = pd.DataFrame(final_recommendations_data)

print(f"✅ Created final recommendations dataframe with {len(final_recommendations_df):,} recommendations")
if len(all_customers) > 0:
    print(f"📊 Recommendations per customer: {len(final_recommendations_df) / len(all_customers):.1f} average")
