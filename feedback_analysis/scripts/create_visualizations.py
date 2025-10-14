"""
Create comprehensive visualizations for airline feedback analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from wordcloud import WordCloud
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

class FeedbackVisualizer:
    """Create interactive and static visualizations for feedback analysis"""
    
    def __init__(self):
        """Initialize with processed data"""
        self.feedback_df = pd.read_csv('feedback_analysis/data/feedback_processed.csv')
        self.nps_df = pd.read_csv('feedback_analysis/data/nps_scores.csv')
        self.critical_df = pd.read_csv('feedback_analysis/data/critical_issues.csv')
        self.recommendations_df = pd.read_csv('feedback_analysis/data/recommendations.csv')
        
        # Convert timestamp
        self.feedback_df['timestamp'] = pd.to_datetime(self.feedback_df['timestamp'])
        
    def create_sentiment_distribution(self):
        """Create sentiment distribution visualization"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Overall sentiment distribution
        sentiment_counts = self.feedback_df['sentiment_computed'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#e74c3c']
        axes[0].pie(sentiment_counts.values, labels=sentiment_counts.index, 
                   colors=colors, autopct='%1.1f%%', startangle=90)
        axes[0].set_title('Overall Sentiment Distribution', fontsize=14, fontweight='bold')
        
        # Sentiment by airline
        sentiment_airline = pd.crosstab(self.feedback_df['airline'], 
                                       self.feedback_df['sentiment_computed'], 
                                       normalize='index') * 100
        sentiment_airline.plot(kind='bar', stacked=True, ax=axes[1], 
                              color=['#e74c3c', '#f39c12', '#2ecc71'])
        axes[1].set_title('Sentiment Distribution by Airline', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Airline')
        axes[1].set_ylabel('Percentage (%)')
        axes[1].legend(title='Sentiment', loc='upper right')
        axes[1].set_xticklabels(axes[1].get_xticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        plt.savefig('feedback_analysis/visualizations/sentiment_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
    def create_nps_visualization(self):
        """Create NPS score visualization"""
        # Interactive NPS visualization with Plotly
        fig = go.Figure()
        
        # Sort by NPS score
        nps_sorted = self.nps_df.sort_values('nps_score', ascending=True)
        
        # Add bars for NPS scores
        fig.add_trace(go.Bar(
            x=nps_sorted['nps_score'],
            y=nps_sorted['airline'],
            orientation='h',
            marker=dict(
                color=nps_sorted['nps_score'],
                colorscale='RdYlGn',
                cmin=-100,
                cmax=100,
                colorbar=dict(title="NPS Score")
            ),
            text=nps_sorted['nps_score'].round(1),
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>' +
                         'NPS Score: %{x:.1f}<br>' +
                         'Promoters: ' + nps_sorted['promoters_pct'].astype(str) + '%<br>' +
                         'Detractors: ' + nps_sorted['detractors_pct'].astype(str) + '%<br>' +
                         '<extra></extra>'
        ))
        
        fig.update_layout(
            title='Net Promoter Score (NPS) by Airline',
            xaxis_title='NPS Score',
            yaxis_title='Airline',
            height=400,
            showlegend=False,
            xaxis=dict(range=[-50, 50])
        )
        
        # Add reference line at 0
        fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)
        
        # Save interactive plot
        fig.write_html('feedback_analysis/visualizations/nps_interactive.html')
        fig.show()
        
    def create_temporal_analysis(self):
        """Create temporal analysis visualizations"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Average Rating Over Time', 
                          'Feedback Volume by Month',
                          'Sentiment Polarity Trend',
                          'Rating Distribution by Day of Week'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"type": "box"}]]
        )
        
        # Prepare monthly data
        monthly_data = self.feedback_df.groupby(pd.Grouper(key='timestamp', freq='ME')).agg({
            'rating': 'mean',
            'feedback_id': 'count',
            'polarity_score': 'mean'
        }).reset_index()
        
        # 1. Average Rating Over Time
        fig.add_trace(
            go.Scatter(x=monthly_data['timestamp'], 
                      y=monthly_data['rating'],
                      mode='lines+markers',
                      name='Avg Rating',
                      line=dict(color='blue', width=2)),
            row=1, col=1
        )
        
        # 2. Feedback Volume
        fig.add_trace(
            go.Bar(x=monthly_data['timestamp'], 
                  y=monthly_data['feedback_id'],
                  name='Feedback Count',
                  marker_color='lightblue'),
            row=1, col=2
        )
        
        # 3. Sentiment Polarity Trend
        fig.add_trace(
            go.Scatter(x=monthly_data['timestamp'], 
                      y=monthly_data['polarity_score'],
                      mode='lines+markers',
                      name='Polarity',
                      line=dict(color='green', width=2),
                      fill='tozeroy'),
            row=2, col=1
        )
        
        # 4. Rating by Day of Week
        self.feedback_df['day_name'] = pd.to_datetime(self.feedback_df['timestamp']).dt.day_name()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in day_order:
            day_data = self.feedback_df[self.feedback_df['day_name'] == day]['rating']
            fig.add_trace(
                go.Box(y=day_data, name=day[:3]),
                row=2, col=2
            )
        
        fig.update_layout(height=800, showlegend=False, 
                         title_text="Temporal Analysis Dashboard")
        fig.update_xaxes(title_text="Date", row=1, col=1)
        fig.update_xaxes(title_text="Date", row=1, col=2)
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Rating", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=2)
        fig.update_yaxes(title_text="Polarity", row=2, col=1)
        fig.update_yaxes(title_text="Rating", row=2, col=2)
        
        fig.write_html('feedback_analysis/visualizations/temporal_analysis.html')
        fig.show()
        
    def create_issue_heatmap(self):
        """Create heatmap of issues by airline"""
        # Parse issues for each airline
        issue_matrix = []
        airlines = self.feedback_df['airline'].unique()
        all_issues = ['Delay', 'Cancellation', 'Poor Service', 'Lost Baggage', 
                     'Uncomfortable Seats', 'Poor Communication']
        
        for airline in airlines:
            airline_df = self.feedback_df[self.feedback_df['airline'] == airline]
            issue_counts = {issue: 0 for issue in all_issues}
            
            for issues_str in airline_df['issues']:
                if pd.notna(issues_str) and issues_str != 'None':
                    for issue in str(issues_str).split(', '):
                        if issue in issue_counts:
                            issue_counts[issue] += 1
            
            # Normalize by total feedback for airline
            total = len(airline_df)
            issue_pcts = [issue_counts[issue]/total*100 for issue in all_issues]
            issue_matrix.append(issue_pcts)
        
        # Create heatmap
        plt.figure(figsize=(10, 6))
        sns.heatmap(issue_matrix, 
                   xticklabels=all_issues,
                   yticklabels=airlines,
                   annot=True, 
                   fmt='.1f',
                   cmap='YlOrRd',
                   cbar_kws={'label': '% of Feedback'})
        plt.title('Issue Frequency Heatmap by Airline', fontsize=14, fontweight='bold')
        plt.xlabel('Issue Type')
        plt.ylabel('Airline')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig('feedback_analysis/visualizations/issue_heatmap.png', dpi=300, bbox_inches='tight')
        plt.show()
        
    def create_word_cloud(self):
        """Create word cloud from negative feedback"""
        # Get negative feedback text
        negative_feedback = self.feedback_df[
            self.feedback_df['sentiment_computed'] == 'negative']['feedback_text']
        
        # Combine all text
        text = ' '.join(negative_feedback.values)
        
        # Remove common words
        stopwords = {'flight', 'airline', 'with', 'was', 'and', 'the', 'to', 'of', 
                    'on', 'for', 'in', 'my', 'but', 'have', 'from'}
        
        # Create word cloud
        wordcloud = WordCloud(width=800, height=400, 
                             background_color='white',
                             stopwords=stopwords,
                             colormap='Reds').generate(text)
        
        plt.figure(figsize=(15, 8))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('Common Words in Negative Feedback', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig('feedback_analysis/visualizations/negative_wordcloud.png', dpi=300, bbox_inches='tight')
        plt.show()
        
    def create_performance_dashboard(self):
        """Create comprehensive performance dashboard"""
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Average Rating by Airline', 
                          'Critical Issues Count',
                          'Response Rate to Negative Feedback',
                          'Rating Distribution',
                          'Feedback by Category',
                          'Airline Performance Matrix'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "histogram"}],
                   [{"type": "pie"}, {"type": "scatter"}]]
        )
        
        # 1. Average Rating by Airline
        avg_ratings = self.feedback_df.groupby('airline')['rating'].mean().sort_values()
        fig.add_trace(
            go.Bar(x=avg_ratings.index, y=avg_ratings.values,
                  marker_color='lightblue', name='Avg Rating'),
            row=1, col=1
        )
        
        # 2. Critical Issues Count
        if not self.critical_df.empty:
            fig.add_trace(
                go.Bar(x=self.critical_df['airline'], 
                      y=self.critical_df['critical_count'],
                      marker_color='coral', name='Critical Issues'),
                row=1, col=2
            )
        
        # 3. Response Rate
        response_rates = self.feedback_df[self.feedback_df['sentiment_computed'] == 'negative'].groupby('airline')['response_provided'].mean() * 100
        fig.add_trace(
            go.Bar(x=response_rates.index, y=response_rates.values,
                  marker_color='yellow', name='Response Rate %'),
            row=2, col=1
        )
        
        # 4. Rating Distribution
        fig.add_trace(
            go.Histogram(x=self.feedback_df['rating'], 
                        nbinsx=5, 
                        marker_color='purple',
                        name='Rating Dist'),
            row=2, col=2
        )
        
        # 5. Feedback by Category
        category_counts = self.feedback_df['category'].value_counts()
        fig.add_trace(
            go.Pie(labels=category_counts.index, 
                  values=category_counts.values,
                  hole=0.3),
            row=3, col=1
        )
        
        # 6. Performance Matrix (Rating vs Feedback Volume)
        performance_data = self.feedback_df.groupby('airline').agg({
            'rating': 'mean',
            'feedback_id': 'count'
        }).reset_index()
        
        fig.add_trace(
            go.Scatter(x=performance_data['feedback_id'], 
                      y=performance_data['rating'],
                      mode='markers+text',
                      text=performance_data['airline'],
                      textposition='top center',
                      marker=dict(size=15, color=performance_data['rating'], 
                                colorscale='Viridis', showscale=True)),
            row=3, col=2
        )
        
        fig.update_layout(height=1000, showlegend=False,
                         title_text="Airline Feedback Performance Dashboard")
        
        # Update axes labels
        fig.update_xaxes(title_text="Airline", row=1, col=1)
        fig.update_xaxes(title_text="Airline", row=1, col=2)
        fig.update_xaxes(title_text="Airline", row=2, col=1)
        fig.update_xaxes(title_text="Rating", row=2, col=2)
        fig.update_xaxes(title_text="Feedback Count", row=3, col=2)
        
        fig.update_yaxes(title_text="Average Rating", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=2)
        fig.update_yaxes(title_text="Response Rate (%)", row=2, col=1)
        fig.update_yaxes(title_text="Count", row=2, col=2)
        fig.update_yaxes(title_text="Average Rating", row=3, col=2)
        
        fig.write_html('feedback_analysis/visualizations/performance_dashboard.html')
        fig.show()
        
    def create_all_visualizations(self):
        """Generate all visualizations"""
        print("Creating comprehensive visualizations...")
        
        print("1. Creating sentiment distribution charts...")
        self.create_sentiment_distribution()
        
        print("2. Creating NPS visualization...")
        self.create_nps_visualization()
        
        print("3. Creating temporal analysis dashboard...")
        self.create_temporal_analysis()
        
        print("4. Creating issue heatmap...")
        self.create_issue_heatmap()
        
        print("5. Creating word cloud...")
        self.create_word_cloud()
        
        print("6. Creating performance dashboard...")
        self.create_performance_dashboard()
        
        print("\n✓ All visualizations created successfully!")
        print("  Static images saved to: feedback_analysis/visualizations/")
        print("  Interactive dashboards saved to: feedback_analysis/visualizations/")

def main():
    """Main function to create all visualizations"""
    visualizer = FeedbackVisualizer()
    visualizer.create_all_visualizations()

if __name__ == "__main__":
    main()