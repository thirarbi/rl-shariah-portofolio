# =================================================
# USE CASE OF ALTERNATIVE DATA OF GOOGLE NEWS
# AND GOOGLE SATTELITE IMAGERY FOR DETECTING
# HISTORICAL PALM OIL PRICE MOVEMENTS
# =================================================

import os
from datetime import datetime
from gnews import GNews

# ==========================================
# CONFIGURATION VARIABLES
# ==========================================
# PARAMS:
# List of sectors/topics to retrieve.
# Options usually include: WORLD, NATION, BUSINESS, TECHNOLOGY, 
# ENTERTAINMENT, SPORTS, SCIENCE, HEALTH
# Time range for the news.
# '1h' (1 hour), '12h' (12 hours), '1d' (1 day), '7d' (1 week)
# Maximum number of articles per sector
# The name of the output Markdown file
# Country and Language settings (Optional)


SECTORS = ['TECHNOLOGY', 'BUSINESS', 'SCIENCE']
TIME_RANGE = '24h'
MAX_RESULTS = 5
OUTPUT_FILENAME = f"News_Report_{datetime.now().strftime('%Y-%m-%d')}.md"

COUNTRY = 'US'
LANGUAGE = 'en'


def fetch_news_to_md():
    print(f"Initializing News Fetcher...")
    print(f"Target Sectors: {SECTORS}")
    print(f"Time Range: {TIME_RANGE}")
    print("-" * 30)

    # Initialize the GNews client
    google_news = GNews(
        language=LANGUAGE, 
        country=COUNTRY, 
        period=TIME_RANGE, 
        max_results=MAX_RESULTS
    )

    # Prepare the Markdown content
    md_content = f"# 📰 Daily News Report\n"
    md_content += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    md_content += f"**Filters:** Past {TIME_RANGE} | Country: {COUNTRY}\n\n"
    md_content += "---\n\n"

    try:
        for sector in SECTORS:
            print(f"Fetching news for: {sector}...")
            
            # Fetch news by topic
            news_items = google_news.get_news_by_topic(sector)
            
            # Add Section Header to Markdown
            md_content += f"## 🔹 {sector.capitalize()}\n\n"

            if not news_items:
                md_content += "_No news found for this sector in the given time range._\n\n"
                continue

            # Process individual articles
            for item in news_items:
                title = item.get('title', 'No Title')
                link = item.get('url', '#')
                publisher = item.get('publisher', {}).get('title', 'Unknown Source')
                published_date = item.get('published date', 'Unknown Date')

                # Format as a list item in Markdown
                md_content += f"### {title}\n"
                md_content += f"- **Source:** {publisher}\n"
                md_content += f"- **Date:** {published_date}\n"
                md_content += f"- [Read Article]({link})\n\n"
            
            md_content += "---\n\n"

        # Write content to file
        with open(OUTPUT_FILENAME, 'w', encoding='utf-8') as f:
            f.write(md_content)

        print("-" * 30)
        print(f"✅ Success! News saved to: {os.path.abspath(OUTPUT_FILENAME)}")

    except Exception as e:
        print(f"❌ An error occurred: {e}")

if __name__ == "__main__":
    fetch_news_to_md()