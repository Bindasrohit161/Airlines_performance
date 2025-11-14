# Optimized version of week-level precision and recall calculation

# Calculate week-level results
print("\n📅 Calculating week-level precision and recall for each customer...")

# OPTIMIZATION 1: Pre-compute actual items by user (one pass through DataFrame)
# Group by customer_id once instead of filtering for each user
actual_items_by_user = (
    test_with_names.groupby('customer_id')[PRODUCT_NAME_FIELD]
    .apply(set)
    .to_dict()
)

# OPTIMIZATION 2: Pre-compute recommendations by user (one pass through all_metrics)
# Build dictionary mapping user_id -> union of all recommendations
recommendations_by_user = {}
for m in all_metrics:
    user_id = m['user_id']
    if user_id not in recommendations_by_user:
        recommendations_by_user[user_id] = set()
    recommendations_by_user[user_id].update(m['recommendations'])

# OPTIMIZATION 3: Process only users that exist in both actual_items and recommendations
# This avoids unnecessary iterations and lookups
valid_users = set(actual_items_by_user.keys()) & set(recommendations_by_user.keys()) & set(test_customers)

week_level_results = []
for user_id in valid_users:
    # O(1) dictionary lookups instead of O(n) filtering
    actual_items_week = actual_items_by_user[user_id]
    recommended_items_week = recommendations_by_user[user_id]
    
    # Skip if empty (shouldn't happen due to valid_users filter, but keeping for safety)
    if len(actual_items_week) == 0 or len(recommended_items_week) == 0:
        continue

    hits_week = len(recommended_items_week & actual_items_week)
    precision_week = hits_week / len(recommended_items_week)
    recall_week = hits_week / len(actual_items_week)

    # Get customer segment for week-level results
    customer_segment = segments.get(user_id, {}).get('segment', 'Unknown')
    
    week_level_results.append({
        'user_id': user_id,
        'customer_segment': customer_segment,
        'precision_week': precision_week,
        'recall_week': recall_week,
        'hits_week': hits_week,
        'recommended_count_week': len(recommended_items_week),
        'actual_count_week': len(actual_items_week)
    })
