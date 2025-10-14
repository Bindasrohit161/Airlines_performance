"""
Script to generate realistic user feedback data for airline performance analysis
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import json

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_user_feedback(num_samples=1000):
    """
    Generate realistic user feedback data for airlines
    """
    
    # Airlines from the performance data
    airlines = ['Jetstar', 'Virgin Australia', 'Qantas', 'Rex', 'Tigerair', 
                'Alliance Airlines', 'Regional Express', 'QantasLink']
    
    # Routes
    routes = [
        'Adelaide-Brisbane', 'Adelaide-Melbourne', 'Adelaide-Sydney',
        'Brisbane-Melbourne', 'Brisbane-Sydney', 'Melbourne-Sydney',
        'Perth-Sydney', 'Perth-Melbourne', 'Gold Coast-Sydney',
        'Cairns-Sydney', 'Darwin-Sydney', 'Hobart-Melbourne'
    ]
    
    # Feedback templates for different scenarios
    positive_templates = [
        "Excellent service on {airline}! Flight was on time and staff were very professional.",
        "Great experience flying {airline} from {route}. Smooth journey and comfortable seats.",
        "Very satisfied with {airline}. Punctual departure and arrival, friendly crew.",
        "{airline} exceeded my expectations. Clean aircraft and efficient boarding process.",
        "Wonderful flight with {airline}. Everything went perfectly, will fly again!",
        "Impressed with {airline}'s service. On-time performance and helpful staff.",
        "Smooth flight on {airline}. No delays and excellent customer service.",
        "{airline} provided great value for money. Comfortable and punctual journey."
    ]
    
    neutral_templates = [
        "Average experience with {airline}. Flight was okay but nothing special.",
        "{airline} was fine. Some minor delays but overall acceptable service.",
        "Standard flight with {airline} on {route}. Met basic expectations.",
        "Flight with {airline} was adequate. Room for improvement in some areas.",
        "{airline} service was okay. Had a small delay but staff handled it well.",
        "Decent flight with {airline}. Some turbulence but that's not their fault.",
        "Regular experience with {airline}. Nothing to complain about, nothing exceptional."
    ]
    
    negative_templates = [
        "Disappointed with {airline}. Flight was delayed by {delay} hours with no proper explanation.",
        "Poor experience on {airline}. Long delays and unhelpful staff on {route}.",
        "Very frustrated with {airline}. Flight cancelled last minute, ruined my plans.",
        "{airline} needs to improve. Constant delays and poor communication.",
        "Bad experience with {airline}. {delay} hour delay and lost my luggage.",
        "Will avoid {airline} in future. Terrible customer service and multiple delays.",
        "Worst flight experience with {airline}. Delayed, uncomfortable, and unprofessional.",
        "{airline} was a nightmare. Flight delayed {delay} hours and no compensation offered.",
        "Extremely dissatisfied with {airline}. Poor handling of delays and cancellations."
    ]
    
    # Categories for feedback
    categories = ['Punctuality', 'Customer Service', 'Comfort', 'Value for Money', 
                  'Baggage Handling', 'Boarding Process', 'In-flight Service', 'Communication']
    
    # Generate feedback data
    feedback_data = []
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    for i in range(num_samples):
        # Random selections
        airline = random.choice(airlines)
        route = random.choice(routes)
        category = random.choice(categories)
        
        # Generate timestamp
        days_ago = random.randint(0, 365)
        feedback_date = end_date - timedelta(days=days_ago)
        
        # Determine sentiment and generate appropriate feedback
        sentiment_prob = random.random()
        
        if sentiment_prob < 0.25:  # 25% negative
            sentiment = 'negative'
            rating = random.randint(1, 2)
            delay = random.randint(1, 6)
            template = random.choice(negative_templates)
            feedback_text = template.format(airline=airline, route=route, delay=delay)
            
        elif sentiment_prob < 0.60:  # 35% neutral
            sentiment = 'neutral'
            rating = 3
            template = random.choice(neutral_templates)
            feedback_text = template.format(airline=airline, route=route)
            
        else:  # 40% positive
            sentiment = 'positive'
            rating = random.randint(4, 5)
            template = random.choice(positive_templates)
            feedback_text = template.format(airline=airline, route=route)
        
        # Add specific issues for negative feedback
        issues = []
        if sentiment == 'negative':
            possible_issues = ['Delay', 'Cancellation', 'Poor Service', 'Lost Baggage', 
                             'Uncomfortable Seats', 'Poor Communication']
            num_issues = random.randint(1, 3)
            issues = random.sample(possible_issues, num_issues)
        
        # Generate metadata
        feedback_entry = {
            'feedback_id': f'FB{i+1:05d}',
            'timestamp': feedback_date.strftime('%Y-%m-%d %H:%M:%S'),
            'airline': airline,
            'route': route,
            'category': category,
            'rating': rating,
            'sentiment': sentiment,
            'feedback_text': feedback_text,
            'issues': ', '.join(issues) if issues else 'None',
            'verified_passenger': random.choice([True, True, True, False]),  # 75% verified
            'flight_class': random.choice(['Economy', 'Economy', 'Economy', 'Premium Economy', 'Business']),
            'trip_type': random.choice(['Business', 'Leisure', 'Leisure']),
            'response_provided': random.choice([True, False]) if sentiment == 'negative' else False,
            'resolved': random.choice([True, False]) if sentiment == 'negative' else None
        }
        
        feedback_data.append(feedback_entry)
    
    # Create DataFrame
    df = pd.DataFrame(feedback_data)
    
    # Sort by timestamp
    df = df.sort_values('timestamp', ascending=False)
    
    return df

def generate_additional_metrics(df):
    """
    Generate additional metrics and aggregations
    """
    # Calculate monthly aggregations
    df['month'] = pd.to_datetime(df['timestamp']).dt.to_period('M')
    
    monthly_stats = df.groupby(['airline', 'month']).agg({
        'rating': ['mean', 'count'],
        'sentiment': lambda x: (x == 'positive').sum() / len(x) * 100
    }).round(2)
    
    # Calculate issue frequency
    issue_freq = {}
    for issues_str in df['issues']:
        if issues_str != 'None':
            for issue in issues_str.split(', '):
                issue_freq[issue] = issue_freq.get(issue, 0) + 1
    
    return monthly_stats, issue_freq

def main():
    """
    Main function to generate and save feedback data
    """
    print("Generating user feedback data...")
    
    # Generate main feedback dataset
    feedback_df = generate_user_feedback(num_samples=2000)
    
    # Save to CSV
    output_path = 'feedback_analysis/data/user_feedback.csv'
    feedback_df.to_csv(output_path, index=False)
    print(f"Saved {len(feedback_df)} feedback records to {output_path}")
    
    # Generate and save summary statistics
    monthly_stats, issue_freq = generate_additional_metrics(feedback_df)
    
    # Save issue frequency
    with open('feedback_analysis/data/issue_frequency.json', 'w') as f:
        json.dump(issue_freq, f, indent=2)
    
    # Display summary
    print("\n=== Feedback Data Summary ===")
    print(f"Total feedback records: {len(feedback_df)}")
    print(f"Date range: {feedback_df['timestamp'].min()} to {feedback_df['timestamp'].max()}")
    print(f"\nSentiment Distribution:")
    print(feedback_df['sentiment'].value_counts())
    print(f"\nAverage Rating by Airline:")
    print(feedback_df.groupby('airline')['rating'].mean().round(2).sort_values(ascending=False))
    print(f"\nTop Issues:")
    for issue, count in sorted(issue_freq.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  - {issue}: {count} occurrences")

if __name__ == "__main__":
    main()