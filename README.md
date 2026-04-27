# News Digest Generator
Automatically fetches world and technology news from RSS feeds (BBC, Guardian, Al Jazeera, TechCrunch, Ars Technica), summarizes articles using Google Gemini AI, and saves readable digests to markdown files.

## Features
- Parses RSS feeds from 6+ news sources
- Summarizes articles using LLM
- Optional keyword filtering
- Separate digests for World and Technology news
- Automatically saves digest to markdown files
- Auto archive old files

## Setup
1. `pip install -r requirements.txt`
2. Add your Gemini API key to `config.py`
3. Run `news_crawler.py`

## Example Output
Refer to `tech_news_summaries_2026-04-27.md` and `world_news_summaries_2026-04-27.md` for output.