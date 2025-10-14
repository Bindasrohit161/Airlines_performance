"""
Advanced Sentiment Analysis Pipeline for Airline User Feedback
"""

import pandas as pd
import numpy as np
from textblob import TextBlob
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

class FeedbackAnalyzer:
    """
    Comprehensive feedback analysis class for airline feedback
    """
    
    def __init__(self, feedback_data_path):
        """Initialize the analyzer with feedback data"""
        self.df = pd.read_csv(feedback_data_path)
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        self.processed_df = None
        
    def enhance_sentiment_analysis(self):
        """
        Perform advanced sentiment analysis using TextBlob and custom rules
        """
        print("Performing enhanced sentiment analysis...")
        
        sentiments = []
        polarities = []
        subjectivities = []
        
        for text in self.df['feedback_text']:
            # TextBlob analysis
            blob = TextBlob(str(text))
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Custom adjustments based on keywords
            text_lower = str(text).lower()
            
            # Negative keywords boost
            negative_keywords = ['terrible', 'worst', 'awful', 'horrible', 'nightmare', 
                               'unacceptable', 'disgrace', 'never again']
            for keyword in negative_keywords:
                if keyword in text_lower:
                    polarity -= 0.2
                    
            # Positive keywords boost
            positive_keywords = ['excellent', 'amazing', 'outstanding', 'fantastic', 
                               'wonderful', 'perfect', 'best']
            for keyword in positive_keywords:
                if keyword in text_lower:
                    polarity += 0.2
            
            # Ensure polarity is within [-1, 1]
            polarity = max(-1, min(1, polarity))
            
            # Determine sentiment category
            if polarity < -0.1:
                sentiment = 'negative'
            elif polarity > 0.1:
                sentiment = 'positive'
            else:
                sentiment = 'neutral'
            
            sentiments.append(sentiment)
            polarities.append(polarity)
            subjectivities.append(subjectivity)
        
        # Add to dataframe
        self.df['sentiment_computed'] = sentiments
        self.df['polarity_score'] = polarities
        self.df['subjectivity_score'] = subjectivities
        
        # Calculate sentiment confidence
        self.df['sentiment_confidence'] = self.df['polarity_score'].abs()
        
        return self.df
    
    def extract_key_topics(self, n_topics=5):
        """
        Extract key topics from feedback using LDA
        """
        print(f"Extracting {n_topics} key topics from feedback...")
        
        # Prepare text data
        texts = self.df['feedback_text'].fillna('').values
        
        # TF-IDF Vectorization
        vectorizer = TfidfVectorizer(max_features=100, stop_words='english', 
                                    ngram_range=(1, 2))
        doc_term_matrix = vectorizer.fit_transform(texts)
        
        # LDA for topic modeling
        lda = LatentDirichletAllocation(n_components=n_topics, random_state=42)
        lda.fit(doc_term_matrix)
        
        # Get feature names
        feature_names = vectorizer.get_feature_names_out()
        
        # Extract top words for each topic
        topics = []
        for topic_idx, topic in enumerate(lda.components_):
            top_indices = topic.argsort()[-10:][::-1]
            top_words = [feature_names[i] for i in top_indices]
            topics.append({
                'topic_id': topic_idx,
                'words': top_words[:5],
                'theme': self._interpret_topic(top_words)
            })
        
        return topics
    
    def _interpret_topic(self, words):
        """
        Interpret topic based on top words
        """
        words_str = ' '.join(words).lower()
        
        if any(word in words_str for word in ['delay', 'late', 'time', 'hours']):
            return 'Punctuality Issues'
        elif any(word in words_str for word in ['service', 'staff', 'crew', 'professional']):
            return 'Customer Service'
        elif any(word in words_str for word in ['comfortable', 'seats', 'clean', 'aircraft']):
            return 'Comfort & Cleanliness'
        elif any(word in words_str for word in ['baggage', 'luggage', 'lost']):
            return 'Baggage Handling'
        elif any(word in words_str for word in ['value', 'money', 'price']):
            return 'Value for Money'
        else:
            return 'General Experience'
    
    def analyze_temporal_patterns(self):
        """
        Analyze temporal patterns in feedback
        """
        print("Analyzing temporal patterns...")
        
        # Add temporal features
        self.df['month'] = self.df['timestamp'].dt.month
        self.df['day_of_week'] = self.df['timestamp'].dt.dayofweek
        self.df['quarter'] = self.df['timestamp'].dt.quarter
        
        # Monthly sentiment trends
        monthly_sentiment = self.df.groupby([
            pd.Grouper(key='timestamp', freq='ME'), 'airline'
        ])['polarity_score'].mean().reset_index()
        
        # Weekly patterns
        weekly_patterns = self.df.groupby('day_of_week')['rating'].mean()
        
        # Quarterly trends
        quarterly_trends = self.df.groupby(['quarter', 'airline']).agg({
            'rating': 'mean',
            'feedback_id': 'count',
            'polarity_score': 'mean'
        }).reset_index()
        
        return {
            'monthly_sentiment': monthly_sentiment,
            'weekly_patterns': weekly_patterns,
            'quarterly_trends': quarterly_trends
        }
    
    def identify_critical_issues(self):
        """
        Identify critical issues that need immediate attention
        """
        print("Identifying critical issues...")
        
        # Filter negative feedback with low ratings
        critical = self.df[(self.df['rating'] <= 2) & 
                          (self.df['sentiment_computed'] == 'negative')]
        
        # Analyze critical issues
        critical_issues = []
        
        for airline in critical['airline'].unique():
            airline_critical = critical[critical['airline'] == airline]
            
            # Count issues
            issues_list = []
            for issues_str in airline_critical['issues']:
                if issues_str != 'None':
                    issues_list.extend(issues_str.split(', '))
            
            issue_counts = Counter(issues_list)
            
            critical_issues.append({
                'airline': airline,
                'critical_count': len(airline_critical),
                'avg_rating': airline_critical['rating'].mean(),
                'top_issues': dict(issue_counts.most_common(3)),
                'response_rate': airline_critical['response_provided'].mean() * 100,
                'resolution_rate': airline_critical['resolved'].mean() * 100 
                                 if airline_critical['resolved'].notna().any() else 0
            })
        
        return pd.DataFrame(critical_issues).sort_values('critical_count', ascending=False)
    
    def calculate_nps_score(self):
        """
        Calculate Net Promoter Score for each airline
        """
        print("Calculating NPS scores...")
        
        nps_data = []
        
        for airline in self.df['airline'].unique():
            airline_df = self.df[self.df['airline'] == airline]
            
            # NPS categories based on rating
            promoters = len(airline_df[airline_df['rating'] >= 4])
            passives = len(airline_df[airline_df['rating'] == 3])
            detractors = len(airline_df[airline_df['rating'] <= 2])
            
            total = len(airline_df)
            
            # Calculate NPS
            nps = ((promoters - detractors) / total) * 100 if total > 0 else 0
            
            nps_data.append({
                'airline': airline,
                'nps_score': round(nps, 1),
                'promoters_pct': round((promoters/total)*100, 1),
                'passives_pct': round((passives/total)*100, 1),
                'detractors_pct': round((detractors/total)*100, 1),
                'total_feedback': total
            })
        
        return pd.DataFrame(nps_data).sort_values('nps_score', ascending=False)
    
    def generate_recommendations(self):
        """
        Generate actionable recommendations based on analysis
        """
        print("Generating recommendations...")
        
        recommendations = []
        
        # Analyze by airline
        for airline in self.df['airline'].unique():
            airline_df = self.df[self.df['airline'] == airline]
            
            # Calculate metrics
            avg_rating = airline_df['rating'].mean()
            negative_pct = (airline_df['sentiment_computed'] == 'negative').mean() * 100
            
            # Count top issues
            issues_list = []
            for issues_str in airline_df[airline_df['sentiment_computed'] == 'negative']['issues']:
                if issues_str != 'None':
                    issues_list.extend(issues_str.split(', '))
            
            if issues_list:
                top_issue = Counter(issues_list).most_common(1)[0][0]
            else:
                top_issue = 'None'
            
            # Generate specific recommendations
            airline_recs = []
            
            if 'Delay' in top_issue or 'Cancellation' in top_issue:
                airline_recs.append("Improve operational efficiency and schedule reliability")
                airline_recs.append("Enhance communication during disruptions")
            
            if 'Poor Service' in top_issue:
                airline_recs.append("Implement additional customer service training")
                airline_recs.append("Establish service quality monitoring system")
            
            if 'Lost Baggage' in top_issue:
                airline_recs.append("Upgrade baggage tracking systems")
                airline_recs.append("Improve baggage handling procedures")
            
            if negative_pct > 30:
                airline_recs.append("Conduct comprehensive service quality audit")
                airline_recs.append("Implement customer feedback response team")
            
            if avg_rating < 3:
                airline_recs.append("Urgent management intervention required")
                airline_recs.append("Consider customer retention programs")
            
            recommendations.append({
                'airline': airline,
                'avg_rating': round(avg_rating, 2),
                'negative_feedback_pct': round(negative_pct, 1),
                'primary_issue': top_issue,
                'recommendations': airline_recs[:3]  # Top 3 recommendations
            })
        
        return pd.DataFrame(recommendations).sort_values('avg_rating')
    
    def run_complete_analysis(self):
        """
        Run the complete analysis pipeline
        """
        print("\n" + "="*60)
        print("STARTING COMPREHENSIVE FEEDBACK ANALYSIS")
        print("="*60 + "\n")
        
        # 1. Enhance sentiment analysis
        self.enhance_sentiment_analysis()
        print("✓ Sentiment analysis completed\n")
        
        # 2. Extract key topics
        topics = self.extract_key_topics()
        print("✓ Topic extraction completed\n")
        
        # 3. Analyze temporal patterns
        temporal_patterns = self.analyze_temporal_patterns()
        print("✓ Temporal pattern analysis completed\n")
        
        # 4. Identify critical issues
        critical_issues = self.identify_critical_issues()
        print("✓ Critical issues identified\n")
        
        # 5. Calculate NPS scores
        nps_scores = self.calculate_nps_score()
        print("✓ NPS scores calculated\n")
        
        # 6. Generate recommendations
        recommendations = self.generate_recommendations()
        print("✓ Recommendations generated\n")
        
        # Compile results
        results = {
            'enhanced_feedback': self.df,
            'topics': topics,
            'temporal_patterns': temporal_patterns,
            'critical_issues': critical_issues,
            'nps_scores': nps_scores,
            'recommendations': recommendations
        }
        
        # Save processed data
        self.df.to_csv('feedback_analysis/data/feedback_processed.csv', index=False)
        critical_issues.to_csv('feedback_analysis/data/critical_issues.csv', index=False)
        nps_scores.to_csv('feedback_analysis/data/nps_scores.csv', index=False)
        recommendations.to_csv('feedback_analysis/data/recommendations.csv', index=False)
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE - Results saved to feedback_analysis/data/")
        print("="*60)
        
        return results

def main():
    """
    Main function to run the analysis
    """
    # Initialize analyzer
    analyzer = FeedbackAnalyzer('feedback_analysis/data/user_feedback.csv')
    
    # Run complete analysis
    results = analyzer.run_complete_analysis()
    
    # Print summary
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)
    
    print("\n📊 KEY TOPICS IDENTIFIED:")
    for topic in results['topics']:
        print(f"  • {topic['theme']}: {', '.join(topic['words'][:3])}")
    
    print("\n⭐ NPS SCORES BY AIRLINE:")
    for _, row in results['nps_scores'].head(5).iterrows():
        print(f"  • {row['airline']}: {row['nps_score']} (P:{row['promoters_pct']}% | D:{row['detractors_pct']}%)")
    
    print("\n⚠️ TOP CRITICAL ISSUES:")
    for _, row in results['critical_issues'].head(3).iterrows():
        print(f"  • {row['airline']}: {row['critical_count']} critical feedbacks")
        print(f"    - Response rate: {row['response_rate']:.1f}%")
    
    print("\n💡 KEY RECOMMENDATIONS:")
    for _, row in results['recommendations'].head(3).iterrows():
        print(f"\n  {row['airline']} (Rating: {row['avg_rating']}):")
        for rec in row['recommendations']:
            print(f"    → {rec}")

if __name__ == "__main__":
    main()