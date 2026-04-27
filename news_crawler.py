# Standard library
import os
import time
import glob
import shutil
from datetime import datetime

# Third-party libraries
import feedparser
import requests
from bs4 import BeautifulSoup
from google import genai

# Local imports
from config import GEMINI_API_KEY
from dotenv import load_dotenv

# Proxy settings (optional - read from environment)
# Set HTTP_PROXY and HTTPS_PROXY environment variables in terminal if needed
# Example: export HTTP_PROXY=http://127.0.0.1:1087
# Or set environment variables in .env file
load_dotenv()  # Load environment variables from .env file if it exists

world_sources = [
    ("BBC World", "http://feeds.bbci.co.uk/news/world/rss.xml"),
    ("The Guardian World", "https://www.theguardian.com/world/rss"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
]

tech_sources = [
    ("BBC Technology", "http://feeds.bbci.co.uk/news/technology/rss.xml"),
    ("TechCrunch", "http://feeds.feedburner.com/TechCrunch"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
]

model = "gemini-3-flash-preview"

keyword_search = True
keywords = ["Iran", "Tehran", "Israel", "Hezbollah", "Houthis", "Strait of Hormuz"]
max_count_per_source = 3

client = genai.Client(api_key=GEMINI_API_KEY)

def get_article_text(url):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None
        soup = BeautifulSoup(response.content, 'html.parser')
        paragraphs = soup.find_all('p')
        text = ""
        for p in paragraphs[:15]:
            text += p.get_text() + " "
        return text.strip()
    except Exception as e:
        print(f"Error downloading: {e}")
        return None

def summarize_article(text, title):
    prompt = f"""
        Summarize this news article in 2 sentences. Be neutral and factual.
        Title: {title}
        Article text:
        {text[:2500]}
        Summary (2 sentences):
        """
    
    retries = 3
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" in str(e) and attempt < retries - 1:
                print(f"Server busy, retrying in {attempt+1} seconds...")
                time.sleep(attempt + 1)  # Wait 1, then 2, then 3 seconds
            else:
                return f"[Error: {str(e)[:100]}]"
    return "[Error: Max retries exceeded]"


def save_news_to_file(title, text, link, filename):
    # check duplicate
    if is_duplicate(link, filename):
        print("Duplicate article, skipping save.")
        return
    
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"## {title}\n\n")
        f.write(f"{text}\n\n")
        f.write(f"[Source]({link})\n\n---\n\n")


def fetch_and_process_news(sources, max_count_per_source, keyword_search, keywords, filename):
    for source_name, rss_url in sources:
        print(f"\n=== {source_name} ===")
        feed = feedparser.parse(rss_url)

        if len(feed.entries) == 0:
            print("No articles found.")
            continue

        for i in range(max_count_per_source):
            article = feed.entries[i]
            print(f"\n--- Article {i+1} ---")
            print(f"Title: {article.title}")

            if keyword_search:
                if any(kw in article.title for kw in keywords):
                    print(f"Keyword found, processing...")
                else:
                    print(f"No keywords found, skipping.")
                    continue
                    
            article_text = get_article_text(article.link)

            if article_text and len(article_text) > 200:
                print("Summarizing...")     
                try:
                    summary = summarize_article(article_text, article.title)
                    save_news_to_file(article.title, summary, article.link, filename)
                    print(f"Summary: {summary}")
                except Exception as e:
                    print(f"API Error: {e}")
            else:
                print("Could not extract text.")

def is_duplicate(url, filename):
    if not os.path.exists(filename):
        return False
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
        return url in content
    
def get_daily_filename(base_name):
    today = datetime.now().strftime("%Y-%m-%d")
    return f"{base_name}_{today}.md"

def write_timestamp(filename, keywords, keyword_search):
    with open(filename, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("%H:%M:%S")
        f.write(f"## {timestamp} Edition\n\n")
        if keyword_search:
            f.write(f"**Keywords:** {', '.join(keywords)}\n\n")

def archive_old_files(base_names, days_to_keep=7):
    archive_dir = "archive"
    os.makedirs(archive_dir, exist_ok=True)

    for base_name in base_names:
        # Find all files matching pattern
        for filepath in glob.glob(f"{base_name}_*.md"):
            # Check if file is older than threshold
            file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(filepath))
            if file_age.days > days_to_keep:
                # Move to archive
                shutil.move(filepath, os.path.join(archive_dir, os.path.basename(filepath)))
                print(f"Archived: {filepath}")

# === Main Program ===
if __name__ == "__main__":
    archive_old_files(["world_news_summaries", "tech_news_summaries"], days_to_keep=7)
    print("Fetching World News...")
    world_filename = get_daily_filename("world_news_summaries")
    # write_timestamp(world_filename, keywords, keyword_search)
    fetch_and_process_news(world_sources, max_count_per_source, keyword_search=keyword_search, keywords=keywords, filename=world_filename)
    # print("\nFetching Technology News...")
    # tech_filename = get_daily_filename("tech_news_summaries")
    # write_timestamp(tech_filename, keywords, keyword_search)
    # fetch_and_process_news(tech_sources, max_count_per_source, keyword_search=keyword_search, keywords=keywords, filename=tech_filename)