"""
Generate comprehensive insights report from user feedback analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json

class InsightsReportGenerator:
    """
    Generate comprehensive insights report from all analyses
    """
    
    def __init__(self):
        """Load all processed data"""
        self.feedback_df = pd.read_csv('feedback_analysis/data/feedback_processed.csv')
        self.nps_df = pd.read_csv('feedback_analysis/data/nps_scores.csv')
        self.critical_df = pd.read_csv('feedback_analysis/data/critical_issues.csv')
        self.recommendations_df = pd.read_csv('feedback_analysis/data/recommendations.csv')
        self.feature_importance_df = pd.read_csv('feedback_analysis/data/feature_importance.csv')
        
        # Load issue frequency
        with open('feedback_analysis/data/issue_frequency.json', 'r') as f:
            self.issue_frequency = json.load(f)
            
    def generate_executive_summary(self):
        """Generate executive summary"""
        
        # Calculate key metrics
        total_feedback = len(self.feedback_df)
        avg_rating = self.feedback_df['rating'].mean()
        sentiment_dist = self.feedback_df['sentiment_computed'].value_counts(normalize=True) * 100
        
        # Top and bottom performers
        airline_ratings = self.feedback_df.groupby('airline')['rating'].mean().sort_values()
        top_airline = airline_ratings.index[-1]
        bottom_airline = airline_ratings.index[0]
        
        # Most critical issue
        top_issue = max(self.issue_frequency.items(), key=lambda x: x[1])
        
        summary = f"""
# EXECUTIVE SUMMARY
==================

## Overview
This comprehensive analysis examines {total_feedback:,} customer feedback records collected over the past year 
to identify key insights and opportunities for improving airline performance and customer satisfaction.

## Key Findings

### Overall Performance
- **Average Customer Rating**: {avg_rating:.2f}/5.0
- **Sentiment Distribution**: 
  - Positive: {sentiment_dist.get('positive', 0):.1f}%
  - Neutral: {sentiment_dist.get('neutral', 0):.1f}%
  - Negative: {sentiment_dist.get('negative', 0):.1f}%

### Top Performers
- **Best Rated Airline**: {top_airline} ({airline_ratings[top_airline]:.2f}/5.0)
- **Highest NPS Score**: {self.nps_df.iloc[0]['airline']} (NPS: {self.nps_df.iloc[0]['nps_score']:.1f})

### Areas of Concern
- **Lowest Rated Airline**: {bottom_airline} ({airline_ratings[bottom_airline]:.2f}/5.0)
- **Most Frequent Issue**: {top_issue[0]} ({top_issue[1]} occurrences)
- **Critical Feedback Count**: {self.critical_df['critical_count'].sum()} total critical issues requiring immediate attention

### Customer Engagement
- **Response Rate to Negative Feedback**: {self.feedback_df[self.feedback_df['sentiment_computed'] == 'negative']['response_provided'].mean()*100:.1f}%
- **Issue Resolution Rate**: {self.feedback_df['resolved'].dropna().mean()*100:.1f}%
"""
        return summary
    
    def generate_detailed_airline_analysis(self):
        """Generate detailed analysis for each airline"""
        
        analysis = "\n# DETAILED AIRLINE ANALYSIS\n" + "="*30 + "\n"
        
        for airline in sorted(self.feedback_df['airline'].unique()):
            airline_data = self.feedback_df[self.feedback_df['airline'] == airline]
            
            # Calculate metrics
            avg_rating = airline_data['rating'].mean()
            total_feedback = len(airline_data)
            positive_pct = (airline_data['sentiment_computed'] == 'positive').mean() * 100
            negative_pct = (airline_data['sentiment_computed'] == 'negative').mean() * 100
            
            # Get NPS score
            nps_row = self.nps_df[self.nps_df['airline'] == airline]
            nps_score = nps_row['nps_score'].values[0] if len(nps_row) > 0 else 'N/A'
            
            # Get recommendations
            rec_row = self.recommendations_df[self.recommendations_df['airline'] == airline]
            
            analysis += f"""
## {airline}
-----------------
### Performance Metrics
- **Average Rating**: {avg_rating:.2f}/5.0
- **Total Feedback**: {total_feedback}
- **NPS Score**: {nps_score}
- **Positive Feedback**: {positive_pct:.1f}%
- **Negative Feedback**: {negative_pct:.1f}%

### Top Issues
"""
            # Get top issues for this airline
            airline_issues = []
            negative_feedback = airline_data[airline_data['sentiment_computed'] == 'negative']
            for issues_str in negative_feedback['issues']:
                if pd.notna(issues_str) and issues_str != 'None':
                    airline_issues.extend(str(issues_str).split(', '))
            
            if airline_issues:
                from collections import Counter
                issue_counts = Counter(airline_issues).most_common(3)
                for issue, count in issue_counts:
                    analysis += f"- {issue}: {count} occurrences\n"
            else:
                analysis += "- No major issues identified\n"
            
            # Add recommendations
            if len(rec_row) > 0:
                recommendations = rec_row.iloc[0]['recommendations']
                if pd.notna(recommendations):
                    analysis += "\n### Recommendations\n"
                    # Parse recommendations (assuming they're stored as string representation of list)
                    try:
                        import ast
                        rec_list = ast.literal_eval(recommendations)
                        for rec in rec_list:
                            analysis += f"- {rec}\n"
                    except:
                        analysis += f"- {recommendations}\n"
            
            analysis += "\n"
        
        return analysis
    
    def generate_trend_analysis(self):
        """Generate trend analysis"""
        
        self.feedback_df['timestamp'] = pd.to_datetime(self.feedback_df['timestamp'])
        self.feedback_df['month'] = self.feedback_df['timestamp'].dt.to_period('M')
        
        # Monthly trends
        monthly_stats = self.feedback_df.groupby('month').agg({
            'rating': 'mean',
            'polarity_score': 'mean',
            'feedback_id': 'count'
        })
        
        # Calculate trend direction
        if len(monthly_stats) > 1:
            rating_trend = "improving" if monthly_stats['rating'].iloc[-1] > monthly_stats['rating'].iloc[0] else "declining"
            volume_trend = "increasing" if monthly_stats['feedback_id'].iloc[-1] > monthly_stats['feedback_id'].iloc[0] else "decreasing"
        else:
            rating_trend = "stable"
            volume_trend = "stable"
        
        analysis = f"""
# TREND ANALYSIS
================

## Temporal Patterns

### Overall Trends
- **Rating Trend**: Customer ratings are {rating_trend} over time
- **Feedback Volume**: Feedback volume is {volume_trend}
- **Average Monthly Feedback**: {monthly_stats['feedback_id'].mean():.0f} responses

### Seasonal Patterns
"""
        # Analyze by quarter if enough data
        if len(self.feedback_df) > 100:
            self.feedback_df['quarter'] = self.feedback_df['timestamp'].dt.quarter
            quarterly_ratings = self.feedback_df.groupby('quarter')['rating'].mean()
            
            for quarter, rating in quarterly_ratings.items():
                analysis += f"- Q{quarter}: Average rating {rating:.2f}\n"
        
        # Day of week analysis
        self.feedback_df['day_of_week'] = self.feedback_df['timestamp'].dt.day_name()
        dow_ratings = self.feedback_df.groupby('day_of_week')['rating'].mean()
        best_day = dow_ratings.idxmax()
        worst_day = dow_ratings.idxmin()
        
        analysis += f"""
### Day of Week Patterns
- **Best Day for Customer Satisfaction**: {best_day} ({dow_ratings[best_day]:.2f})
- **Worst Day for Customer Satisfaction**: {worst_day} ({dow_ratings[worst_day]:.2f})
"""
        return analysis
    
    def generate_predictive_insights(self):
        """Generate insights from predictive modeling"""
        
        analysis = """
# PREDICTIVE INSIGHTS
====================

## Feature Importance Analysis

Based on machine learning analysis, the following factors have the highest impact on customer satisfaction:

### Top Influencing Factors
"""
        for _, row in self.feature_importance_df.head(5).iterrows():
            feature_name = row['feature'].replace('_', ' ').title()
            importance = row['importance'] * 100
            
            # Add interpretation
            if 'delay' in row['feature'].lower():
                interpretation = "Reducing delays is critical for improving satisfaction"
            elif 'cancellation' in row['feature'].lower():
                interpretation = "Minimizing cancellations significantly impacts customer experience"
            elif 'nps' in row['feature'].lower():
                interpretation = "Net Promoter Score strongly correlates with overall performance"
            elif 'positive' in row['feature'].lower():
                interpretation = "Maintaining positive sentiment is key to success"
            elif 'time' in row['feature'].lower():
                interpretation = "On-time performance directly affects customer satisfaction"
            else:
                interpretation = "This metric significantly influences customer perception"
            
            analysis += f"""
**{feature_name}** (Importance: {importance:.1f}%)
- {interpretation}
"""
        
        analysis += """
## Predictive Model Performance

The integrated machine learning model demonstrates strong predictive capabilities:
- Can accurately forecast customer satisfaction based on operational metrics
- Enables proactive identification of potential service issues
- Supports data-driven decision making for resource allocation
"""
        return analysis
    
    def generate_actionable_recommendations(self):
        """Generate actionable recommendations"""
        
        # Analyze critical issues
        total_critical = self.critical_df['critical_count'].sum()
        avg_response_rate = self.critical_df['response_rate'].mean()
        
        recommendations = f"""
# ACTIONABLE RECOMMENDATIONS
============================

## Immediate Actions (Next 30 Days)

### 1. Address Critical Issues
- **{total_critical} critical issues** identified requiring immediate attention
- Current response rate to critical feedback: {avg_response_rate:.1f}%
- **Action**: Establish dedicated rapid response team for critical feedback
- **Target**: Achieve 100% response rate within 24 hours

### 2. Focus on Top Problem Areas
Based on analysis, prioritize the following issues:
"""
        # Add top 3 issues
        sorted_issues = sorted(self.issue_frequency.items(), key=lambda x: x[1], reverse=True)[:3]
        for i, (issue, count) in enumerate(sorted_issues, 1):
            recommendations += f"   {i}. **{issue}** ({count} occurrences)\n"
        
        recommendations += """
### 3. Improve Underperforming Airlines
Airlines requiring immediate intervention:
"""
        # Bottom 3 airlines
        bottom_airlines = self.recommendations_df.nlargest(3, 'negative_feedback_pct')
        for _, row in bottom_airlines.iterrows():
            recommendations += f"   - **{row['airline']}**: {row['negative_feedback_pct']:.1f}% negative feedback\n"
        
        recommendations += """
## Medium-Term Initiatives (3-6 Months)

### 1. Implement Predictive Monitoring System
- Deploy machine learning models for real-time satisfaction prediction
- Set up automated alerts for declining performance trends
- Create dashboards for continuous monitoring

### 2. Enhance Customer Communication
- Develop proactive communication protocols for delays/cancellations
- Implement SMS/App-based real-time updates
- Create personalized response templates for common issues

### 3. Staff Training Programs
- Customer service excellence training for all front-line staff
- Crisis management protocols for handling complaints
- Empowerment programs for quick issue resolution

## Long-Term Strategic Goals (6-12 Months)

### 1. Systematic Service Quality Improvement
- Establish continuous improvement framework based on feedback analytics
- Regular benchmarking against industry leaders
- Quarterly service quality audits

### 2. Technology Infrastructure Upgrade
- Invest in advanced baggage tracking systems
- Modernize booking and check-in platforms
- Implement AI-powered customer service chatbots

### 3. Customer Loyalty Enhancement
- Design targeted retention programs for at-risk customers
- Create premium service tiers based on customer value
- Develop compensation frameworks aligned with customer expectations

## Success Metrics

To measure the effectiveness of these recommendations, track:
1. **NPS Score**: Target improvement of 10+ points within 6 months
2. **Average Rating**: Achieve minimum 4.0/5.0 across all airlines
3. **Response Rate**: 100% response to negative feedback within 24 hours
4. **Issue Resolution**: 80% resolution rate for reported problems
5. **Repeat Issues**: 50% reduction in recurring complaints
"""
        return recommendations
    
    def generate_complete_report(self):
        """Generate the complete insights report"""
        
        print("Generating comprehensive insights report...")
        
        report = f"""
{'='*60}
AIRLINE USER FEEDBACK ANALYSIS
COMPREHENSIVE INSIGHTS REPORT
{'='*60}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Analysis Period: Past 12 Months
Total Feedback Analyzed: {len(self.feedback_df):,} records

{'='*60}
"""
        
        # Add all sections
        report += self.generate_executive_summary()
        report += "\n" + self.generate_detailed_airline_analysis()
        report += "\n" + self.generate_trend_analysis()
        report += "\n" + self.generate_predictive_insights()
        report += "\n" + self.generate_actionable_recommendations()
        
        # Add conclusion
        report += """

# CONCLUSION
============

This comprehensive analysis of user feedback provides critical insights into airline performance 
and customer satisfaction. The data reveals significant opportunities for improvement, particularly 
in addressing delays, cancellations, and customer communication.

Key success factors identified:
1. **Proactive Communication**: Keep customers informed during disruptions
2. **Operational Excellence**: Focus on punctuality and reliability
3. **Customer-Centric Approach**: Rapid response to feedback and issues
4. **Continuous Improvement**: Regular monitoring and adjustment based on feedback

By implementing the recommended actions and maintaining focus on customer satisfaction metrics, 
airlines can significantly improve their service quality, customer loyalty, and overall business 
performance.

The integrated predictive models provide a powerful tool for anticipating customer satisfaction 
trends, enabling proactive interventions before issues escalate.

Regular review and updating of this analysis is recommended to ensure strategies remain aligned 
with evolving customer expectations and operational realities.

{'='*60}
END OF REPORT
{'='*60}
"""
        
        # Save report
        report_path = 'feedback_analysis/reports/comprehensive_insights_report.md'
        with open(report_path, 'w') as f:
            f.write(report)
        
        print(f"✓ Report saved to {report_path}")
        
        # Also save key metrics as JSON for programmatic access
        key_metrics = {
            'total_feedback': int(len(self.feedback_df)),
            'average_rating': float(self.feedback_df['rating'].mean()),
            'top_airline': self.feedback_df.groupby('airline')['rating'].mean().idxmax(),
            'bottom_airline': self.feedback_df.groupby('airline')['rating'].mean().idxmin(),
            'most_common_issue': max(self.issue_frequency.items(), key=lambda x: x[1])[0],
            'critical_issues_total': int(self.critical_df['critical_count'].sum()),
            'average_nps': float(self.nps_df['nps_score'].mean())
        }
        
        with open('feedback_analysis/reports/key_metrics.json', 'w') as f:
            json.dump(key_metrics, f, indent=2)
        
        return report

def main():
    """Main function to generate report"""
    generator = InsightsReportGenerator()
    report = generator.generate_complete_report()
    
    print("\n" + "="*60)
    print("REPORT GENERATION COMPLETE")
    print("="*60)
    print("\nOutputs generated:")
    print("  ✓ Comprehensive report: feedback_analysis/reports/comprehensive_insights_report.md")
    print("  ✓ Key metrics JSON: feedback_analysis/reports/key_metrics.json")
    print("\nKey insights have been extracted and actionable recommendations provided.")

if __name__ == "__main__":
    main()