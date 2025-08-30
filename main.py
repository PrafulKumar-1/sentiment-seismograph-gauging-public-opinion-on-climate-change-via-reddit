import praw
import psaw
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

# Download required NLTK data (only needs to be done once)
try:
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

# Reddit API credentials (replace with your own - keep secret!)
# These are placeholders - the script will run with synthetic data if these are not valid
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"
USER_AGENT = "ClimateChangeSentimentAnalysis"

# Subreddits to analyze
SUBREDDITS = ['climatechange', 'environment', 'science', 'technology', 'politics']

# Time period for analysis (days)
DAYS_TO_ANALYZE = 30

def fetch_reddit_data(subreddits, days):
    """Fetches Reddit comments from specified subreddits for a given time period.
    Returns a Pandas DataFrame with comment text and timestamp.
    If API keys are invalid, generates synthetic data.
    """
    try:
        reddit = praw.Reddit(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            user_agent=USER_AGENT,
        )
        api = psaw.PushshiftAPI(reddit)

        start_epoch = int((datetime.now() - pd.Timedelta(days=days)).timestamp())

        comments = []
        for subreddit in subreddits:
            gen = api.search_comments(after=start_epoch, subreddit=subreddit, limit=100)
            for comment in gen:
                comments.append({
                    'subreddit': subreddit,
                    'text': comment.body,
                    'timestamp': datetime.fromtimestamp(comment.created_utc)
                })

        df = pd.DataFrame(comments)
        if df.empty:
            print("No data fetched from Reddit. Generating synthetic data.")
            return generate_synthetic_data()
        return df

    except Exception as e:
        print(f"Error fetching data from Reddit: {e}. Generating synthetic data.")
        return generate_synthetic_data()

def generate_synthetic_data():
    """Generates synthetic Reddit comment data for testing purposes."""
    data = {
        'subreddit': ['climatechange', 'environment', 'climatechange', 'environment'],
        'text': [
            "I'm very concerned about climate change.",
            "Protecting the environment is crucial.",
            "Climate change is a hoax!",
            "We need more renewable energy."
        ],
        'timestamp': [
            datetime.now() - pd.Timedelta(days=1),
            datetime.now() - pd.Timedelta(days=2),
            datetime.now() - pd.Timedelta(days=3),
            datetime.now() - pd.Timedelta(days=4)
        ]
    }
    return pd.DataFrame(data)

def analyze_sentiment(df):
    """Analyzes the sentiment of Reddit comments using VADER.
    Adds sentiment scores to the DataFrame.
    """
    analyzer = SentimentIntensityAnalyzer()
    df['sentiment_scores'] = df['text'].apply(analyzer.polarity_scores)
    df['sentiment'] = df['sentiment_scores'].apply(lambda x: x['compound'])
    return df

def plot_sentiment_trends(df):
    """Plots the sentiment trends over time."""
    df['date'] = df['timestamp'].dt.date
    daily_sentiment = df.groupby('date')['sentiment'].mean()

    plt.figure(figsize=(12, 6))
    plt.plot(daily_sentiment.index, daily_sentiment.values)
    plt.xlabel("Date")
    plt.ylabel("Average Sentiment Score")
    plt.title("Sentiment Trend on Climate Change (Reddit)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def main():
    """Main function to orchestrate data fetching, sentiment analysis, and plotting."""
    df = fetch_reddit_data(SUBREDDITS, DAYS_TO_ANALYZE)
    df = analyze_sentiment(df)
    plot_sentiment_trends(df)

if __name__ == "__main__":
    main()