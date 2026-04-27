# News Digest Generator
Automatically fetches world and technology news from RSS feeds (BBC, Guardian, Al Jazeera, TechCrunch, Ars Technica), summarizes articles using Google Gemini AI, and saves readable digests to markdown files.

## Features
- Parses RSS feeds from 6+ news sources
- Summarizes articles using LLM
- Optional keyword filtering
- Separate digests for World and Technology news
- Automatically saves digest to markdown files
- Auto archive old files

## Requirements
- Python 3.8+
- Packages listed in `requirements.txt` (feedparser, beautifulsoup4, requests, google-genai, python-dotenv)
- Google Gemini API key (free tier available)

## Setup
1. `pip install -r requirements.txt`
2. Get an API key, for example, go to [Google AI Studio](https://aistudio.google.com/) and create a new key
3. Create a file called `config.py` in the project root 
4. Add your API key to `config.py`:
GEMINI_API_KEY = "your-api-key-here"
5. Set up proxy in .env or terminal
6. Run `news_crawler.py`

## Configuration
1. `model` - model chosen to request
2. `keyword_search` - True means search by keywords, False ignore keywords
3. `keywords` - list of keywords to match
4. `max_count_per_source` - max count of articles per searching source

## Example Output
Refer to `tech_news_summaries_2026-04-27.md` and `world_news_summaries_2026-04-27.md` for output.