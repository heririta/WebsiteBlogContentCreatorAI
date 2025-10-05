import os
from typing import Optional, Dict, Any
from firecrawl import FirecrawlApp
from dotenv import load_dotenv

load_dotenv()

class WebScraper:
    """Web scraper using Firecrawl API for content extraction"""

    def __init__(self):
        self.api_key = os.getenv("FIRECRAWL_API_KEY")
        if not self.api_key:
            raise ValueError("FIRECRAWL_API_KEY environment variable is not set")

        self.app = FirecrawlApp(api_key=self.api_key)

    def scrape_content(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Scrape content from a URL using Firecrawl

        Args:
            url: The URL to scrape

        Returns:
            Dictionary containing scraped content or None if failed
        """
        try:
            # Try advanced parameters first
            try:
                result = self.app.scrape_url(
                    url=url,
                    params={
                        "formats": ["markdown"],  # Get markdown format for better LLM processing
                        "includeTags": ["main", "article", "div.content", "div.post"],  # Focus on main content
                        "excludeTags": ["nav", "header", "footer", "aside", "script", "style"]  # Exclude navigation, footers, etc.
                    }
                )
            except Exception as param_error:
                # Fallback to simple scraping if parameters aren't supported
                print(f"Advanced parameters not supported, trying simple scraping: {str(param_error)}")
                result = self.app.scrape_url(url=url)

            if result and 'markdown' in result:
                # Clean and process the scraped content
                content = self.clean_content(result['markdown'])

                return {
                    'url': url,
                    'content': content,
                    'success': True,
                    'error': None
                }
            else:
                return {
                    'url': url,
                    'content': None,
                    'success': False,
                    'error': 'No content returned from Firecrawl'
                }

        except Exception as e:
            return {
                'url': url,
                'content': None,
                'success': False,
                'error': f"Unexpected error during scrape URL: {str(e)}"
            }

    def validate_url(self, url: str) -> bool:
        """
        Validate if the URL is properly formatted

        Args:
            url: URL to validate

        Returns:
            True if URL is valid, False otherwise
        """
        import re
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return url_pattern.match(url) is not None

    def clean_content(self, content: str) -> str:
        """
        Clean and preprocess the scraped content

        Args:
            content: Raw scraped content

        Returns:
            Cleaned content
        """
        if not content:
            return ""

        # Remove excessive whitespace
        content = ' '.join(content.split())

        # Remove markdown artifacts that might interfere with LLM processing
        lines = content.split('\n')
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            # Skip empty lines and lines that are just markdown symbols
            if line and not line.replace('#', '').replace('*', '').replace('-', '').replace('>', '').strip() == '':
                cleaned_lines.append(line)

        return '\n'.join(cleaned_lines)