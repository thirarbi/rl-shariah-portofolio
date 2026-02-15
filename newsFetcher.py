import os
import requests
import feedparser
from gnews import GNews
from newspaper import Article, Config
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================

# 1. GOOGLE NEWS SECTORS
# Available: WORLD, NATION, BUSINESS, TECHNOLOGY, ENTERTAINMENT, SPORTS, SCIENCE, HEALTH
GNEWS_SECTORS = ['SCIENCE', 'TECHNOLOGY']

# 2. CUSTOM RSS FEEDS (The "Open Source" approach)
# Add any RSS feed URL here to fetch news from that specific source.
RSS_FEEDS = {
    'BBC World': 'http://feeds.bbci.co.uk/news/world/rss.xml',
    'NYT Technology': 'https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml',
    # 'CNN Top Stories': 'http://rss.cnn.com/rss/cnn_topstories.rss',
}

# 3. SETTINGS
TIME_RANGE = '24h'       # For Google News
MAX_RESULTS_PER_SRC = 3  # Limit articles per source to keep scraping fast
SCRAPE_FULL_TEXT = True  # Set to False if you only want links (much faster)
OUTPUT_FILENAME = f"Deep_Dive_News_{datetime.now().strftime('%Y-%m-%d')}.md"

# ==========================================
# 🔧 CORE FUNCTIONS
# ==========================================

def fetch_full_content(url):
    """
    Uses newspaper3k to download and parse the article text.
    Returns a dictionary with summary, text, and top image.
    """
    if not SCRAPE_FULL_TEXT:
        return {'summary': 'Scraping disabled.', 'text': ''}

    user_agent = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36'
    config = Config()
    config.browser_user_agent = user_agent
    config.request_timeout = 10

    try:
        article = Article(url, config=config)
        article.download()
        article.parse()
        article.nlp() # Generates keywords and summary
        return {
            'summary': article.summary,
            'text': article.text,
            'image': article.top_image
        }
    except Exception as e:
        return {'summary': f"Could not scrape content: {str(e)}", 'text': '', 'image': ''}

def get_google_news():
    """Fetches news from Google News (GNews library)"""
    articles = []
    google_news = GNews(period=TIME_RANGE, max_results=MAX_RESULTS_PER_SRC, exclude_websites=['yahoo.com'])
    
    for sector in GNEWS_SECTORS:
        print(f"📡 Fetching Google News: {sector}...")
        results = google_news.get_news_by_topic(sector)
        for item in results:
            articles.append({
                'source': f"GNews - {sector}",
                'title': item.get('title'),
                'url': item.get('url'),
                'date': item.get('published date'),
                'publisher': item.get('publisher', {}).get('title')
            })
    return articles

def get_hacker_news():
    """Fetches top stories from HackerNews (Open API)"""
    print(f"📡 Fetching HackerNews...")
    articles = []
    try:
        # Get top 50 IDs
        response = requests.get('https://hacker-news.firebaseio.com/v0/topstories.json')
        ids = response.json()[:MAX_RESULTS_PER_SRC]
        
        for id in ids:
            item_resp = requests.get(f'https://hacker-news.firebaseio.com/v0/item/{id}.json')
            item = item_resp.json()
            if 'url' in item: # Some HN posts are just comments
                articles.append({
                    'source': 'HackerNews',
                    'title': item.get('title'),
                    'url': item.get('url'),
                    'date': datetime.fromtimestamp(item.get('time')).strftime('%Y-%m-%d %H:%M'),
                    'publisher': 'YCombinator'
                })
    except Exception as e:
        print(f"❌ Error fetching HN: {e}")
    return articles

def get_rss_news():
    """Fetches news from the generic RSS list defined in config"""
    articles = []
    for name, url in RSS_FEEDS.items():
        print(f"📡 Fetching RSS: {name}...")
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:MAX_RESULTS_PER_SRC]:
                articles.append({
                    'source': f"RSS - {name}",
                    'title': entry.title,
                    'url': entry.link,
                    'date': getattr(entry, 'published', 'Unknown Date'),
                    'publisher': name
                })
        except Exception as e:
            print(f"❌ Error fetching {name}: {e}")
    return articles

def process_article(article):
    """Helper for threading: scrapes content for a single article object"""
    print(f"   📝 Scraping: {article['title'][:30]}...")
    content = fetch_full_content(article['url'])
    article.update(content)
    return article

# ==========================================
# 🚀 MAIN EXECUTION
# ==========================================

def main():
    print(f"--- STARTING NEWS AGGREGATOR ---")
    
    all_articles = []
    
    # 1. Gather all links from different sources
    all_articles.extend(get_google_news())
    all_articles.extend(get_rss_news())
    all_articles.extend(get_hacker_news())
    
    print(f"\n🔗 Found {len(all_articles)} total articles. extracting full content (this may take a moment)...")

    # 2. Scrape content in parallel (faster than one by one)
    # We use ThreadPoolExecutor to visit multiple websites at once
    final_articles = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = executor.map(process_article, all_articles)
        final_articles = list(results)

    # 3. Generate Markdown
    print(f"\n💾 Generating Markdown File: {OUTPUT_FILENAME}...")
    
    md_output = f"# 🌍 Deep Dive Daily News\n"
    md_output += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    md_output += f"_Retrieved from Google News, HackerNews, and Custom RSS Feeds._\n\n"
    md_output += "---\n\n"

    # Group by Source for cleaner reading
    current_source = ""
    # Sort by source to group them in the output
    final_articles.sort(key=lambda x: x['source'])

    for article in final_articles:
        if article['source'] != current_source:
            current_source = article['source']
            md_output += f"## 🚩 {current_source}\n\n"
        
        md_output += f"### [{article['title']}]({article['url']})\n"
        md_output += f"**Date:** {article['date']} | **Publisher:** {article['publisher']}\n\n"
        
        if article.get('image'):
            md_output += f"![Header Image]({article['image']})\n\n"
        
        # Display Summary block
        if article.get('summary'):
            md_output += f"> **Summary:**\n> {article['summary'].replace(chr(10), chr(10)+'> ')}\n\n"
        
        # Expandable full text section (Markdown details tag)
        if article.get('text'):
            clean_text = article['text'].replace('\n', '\n\n')
            md_output += "<details>\n<summary><b>Click to read full extracted text</b></summary>\n\n"
            md_output += f"{clean_text}\n"
            md_output += "\n</details>\n\n"
        
        md_output += "---\n"

    with open(OUTPUT_FILENAME, "w", encoding="utf-8") as f:
        f.write(md_output)

    print(f"✅ Done! Open '{OUTPUT_FILENAME}' to see your news.")

if __name__ == "__main__":
    main()