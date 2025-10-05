# AI Article & SEO Generator

A powerful web-based tool that transforms any URL into SEO-optimized content using AI. Built with Streamlit, LangGraph, Firecrawl, and Groq's Llama 3.3 70B model.

## Features

- **Web Scraping**: Automatically extracts clean content from any URL using Firecrawl
- **AI Content Generation**: Creates unique, SEO-optimized articles using Groq's Llama 3.3 70B model
- **LangGraph Workflow**: Orchestrates the entire content generation process
- **SEO Optimization**: Generates titles, meta descriptions, and keywords
- **URL Slug Generation**: Creates search-engine-friendly URL slugs
- **Database Storage**: Saves all generated content in SQLite database
- **Publish-Ready Output**: Displays articles ready for publication

## Technology Stack

- **Frontend**: Streamlit
- **AI/ML**: LangGraph, LangChain, Groq API (llama-3.3-70b-versatile)
- **Web Scraping**: Firecrawl
- **Database**: SQLite
- **Language**: Python 3.11

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd WebsiteBlogContentCreatorAI
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` file and add your API keys:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   FIRECRAWL_API_KEY=your_firecrawl_api_key_here
   ```

5. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## API Keys Setup

### Groq API Key
1. Go to [Groq Console](https://console.groq.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key to your `.env` file

### Firecrawl API Key
1. Go to [Firecrawl](https://www.firecrawl.dev/)
2. Sign up for an account
3. Get your API key from the dashboard
4. Copy the key to your `.env` file

## Usage

1. **Launch the application**: Run `streamlit run app.py` in your terminal
2. **Enter URL**: Paste the URL of any website or article in the sidebar
3. **Generate Content**: Click the "Generate Article" button
4. **View Results**: See your SEO-optimized article with title, intro, SEO metadata, and keywords
5. **Access History**: View previously generated articles in the sidebar

## Generated Content

For each URL, the application generates:

- **Title** (max 65 characters): Engaging, SEO-optimized title
- **Introduction** (~50 words): Compelling introductory paragraph
- **SEO Description** (max 150 characters): Meta description for search engines
- **SEO Keywords** (20 keywords): Relevant keywords for SEO optimization
- **URL Slug** (max 38 characters): Search-engine-friendly URL slug

## Database Schema

The application uses SQLite with the following table structure:

```sql
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    title TEXT NOT NULL,
    intro TEXT NOT NULL,
    seo_description TEXT,
    seo_keywords TEXT,
    url_slug TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Project Structure

```
WebsiteBlogContentCreatorAI/
├── app.py              # Main Streamlit application
├── database.py         # Database operations and models
├── scraper.py          # Web scraping with Firecrawl
├── content_generator.py # LangGraph workflow and content generation
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
├── README.md          # This file
└── articles.db        # SQLite database (created automatically)
```

## Troubleshooting

### Common Issues

1. **Environment Variables Not Found**:
   - Ensure you've created a `.env` file with the required API keys
   - Restart the application after updating environment variables

2. **Invalid URL Format**:
   - Ensure URLs start with `http://` or `https://`
   - Check for typos in the URL

3. **Content Scraping Failed**:
   - Some websites may block scraping attempts
   - Try a different URL or check if the site is accessible

4. **Content Generation Errors**:
   - Check your Groq API key is valid and has sufficient credits
   - Ensure the scraped content is substantial enough for analysis

### Logging

The application provides error messages directly in the UI. For detailed debugging, check the terminal where Streamlit is running.

## Development

### Adding New Features

1. **New Content Types**: Modify `content_generator.py` to add new content fields
2. **Database Changes**: Update `database.py` to modify the schema
3. **UI Enhancements**: Edit `app.py` to improve the interface
4. **Scraping Options**: Modify `scraper.py` to add new scraping capabilities

### Testing

Run the test script to verify functionality:
```bash
python test_app.py
```

## License

This project is for educational and demonstration purposes. Please respect the terms of service of the APIs used.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify API keys are correctly set
3. Ensure all dependencies are installed
4. Check internet connectivity for API access