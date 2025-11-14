# Optimized version of generate recommendations for ALL users

# Generate recommendations for ALL users in customer order history for last date
print("\n🚀 Generating recommendations for ALL users in customer order history...")

def generate_recommendations_for_all_users(customer_orders_df, catalogue_df, system, last_evaluation_date, segments):
    """
    Generate recommendations for ALL users in the customer order history for the last evaluation date.
    This includes users who may not have been in the test set.
    """
    print(f"📊 Processing ALL users from customer order history...")
    
    # OPTIMIZATION 1: Pre-filter by date once (instead of filtering for each user)
    customer_orders_filtered = customer_orders_df[
        customer_orders_df['delivery_date'] < last_evaluation_date
    ]
    
    # OPTIMIZATION 2: Pre-group by customer_id once (instead of filtering for each user)
    # Create dictionary mapping user_id -> filtered DataFrame
    customer_orders_by_user = {
        user_id: user_df 
        for user_id, user_df in customer_orders_filtered.groupby('customer_id')
    }
    
    # Get all unique customers from the entire customer orders dataset
    all_customers_in_history = customer_orders_df['customer_id'].unique()
    print(f"📊 Total unique customers in order history: {len(all_customers_in_history):,}")
    
    # Create recommendations dataframe for all users
    all_users_recommendations_data = []
    
    # Process each customer
    for i, user_id in enumerate(all_customers_in_history):
        if i % 1000 == 0:  # Progress update every 1000 customers
            print(f"   Progress: {i}/{len(all_customers_in_history)} customers processed...")
        
        # OPTIMIZATION 3: O(1) dictionary lookup instead of O(n) DataFrame filtering
        user_train_orders = customer_orders_by_user.get(user_id)
        
        # Skip users with no training data (new users)
        if user_train_orders is None or len(user_train_orders) == 0:
            continue
        
        # Generate recommendations for the last date
        try:
            recommendations = system.get_realistic_high_recall_recommendations(
                user_id, user_train_orders, last_evaluation_date, use_dynamic_k=True
            )
            
            # Skip if no recommendations
            if not recommendations:
                continue
            
            # Get customer segment (if available) - lookup once per user
            customer_segment = segments.get(user_id, {}).get('segment', 'Unknown')
            
            # OPTIMIZATION 4: Use list comprehension + extend instead of append in loop
            user_recommendations = [
                {
                    'customer_id': user_id,
                    'sku_code': rec['sku_code'],
                    'sku_name': rec['product_name'],
                    'category': rec['category'],
                    'recommendation_score': rec['score'],
                    'predicted_quantity': rec['predicted_quantity'],
                    'recommendation_type': 'Balanced_Market_Basket_Collaborative_Filtering',
                    'recommendation_date': last_evaluation_date,
                    'customer_segment': customer_segment,
                    'dynamic_k': rec.get('dynamic_k', 10),
                    'base_frequency': rec.get('base_frequency', 0),
                    'recency_weight': rec.get('recency_weight', 1.0),
                    'temporal_weight': rec.get('temporal_weight', 1.0),
                    'cycle_weight': rec.get('cycle_weight', 1.0),
                    'algo_type': 'Balanced_Market_Basket_Collaboarative_Filtering',
                    'show_recommendation': True
                }
                for rec in recommendations
            ]
            all_users_recommendations_data.extend(user_recommendations)
                
        except Exception as e:
            print(f"⚠️ Error generating recommendations for user {user_id}: {e}")
            continue
    
    # Create the final dataframe
    all_users_recommendations_df = pd.DataFrame(all_users_recommendations_data)
    
    print(f"✅ Generated recommendations for {len(all_users_recommendations_df):,} total recommendations")
    if len(all_users_recommendations_df) > 0:
        unique_customers = all_users_recommendations_df['customer_id'].nunique()
        print(f"📊 Unique customers with recommendations: {unique_customers:,}")
        print(f"📊 Average recommendations per customer: {len(all_users_recommendations_df) / unique_customers:.1f}")
    
    return all_users_recommendations_df
