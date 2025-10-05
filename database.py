import sqlite3
import os
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel

class Article(BaseModel):
    """Article model for structured data handling"""
    source_url: str
    title: str
    intro: str
    seo_description: Optional[str] = None
    seo_keywords: Optional[str] = None
    url_slug: str
    full_article_content: Optional[str] = None
    article_sections: Optional[str] = None  # JSON string
    conclusion: Optional[str] = None
    call_to_action: Optional[str] = None
    word_count: Optional[int] = 0
    reading_time: Optional[int] = 0
    id: Optional[int] = None
    created_at: Optional[datetime] = None

class DatabaseManager:
    """SQLite database manager for articles"""

    def __init__(self, db_path: str = "articles.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialize the database with the articles table"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_url TEXT NOT NULL,
                    title TEXT NOT NULL,
                    intro TEXT NOT NULL,
                    seo_description TEXT,
                    seo_keywords TEXT,
                    url_slug TEXT NOT NULL,
                    full_article_content TEXT,
                    article_sections TEXT,
                    conclusion TEXT,
                    call_to_action TEXT,
                    word_count INTEGER DEFAULT 0,
                    reading_time INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Add new columns if they don't exist (for backward compatibility)
            cursor.execute("PRAGMA table_info(articles)")
            columns = [row[1] for row in cursor.fetchall()]

            new_columns = [
                ("full_article_content", "TEXT"),
                ("article_sections", "TEXT"),
                ("conclusion", "TEXT"),
                ("call_to_action", "TEXT"),
                ("word_count", "INTEGER DEFAULT 0"),
                ("reading_time", "INTEGER DEFAULT 0")
            ]

            for column_name, column_type in new_columns:
                if column_name not in columns:
                    cursor.execute(f"ALTER TABLE articles ADD COLUMN {column_name} {column_type}")

            conn.commit()

    def save_article(self, article: Article) -> int:
        """Save an article to the database and return the ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO articles (source_url, title, intro, seo_description, seo_keywords, url_slug,
                                   full_article_content, article_sections, conclusion, call_to_action,
                                   word_count, reading_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                article.source_url,
                article.title,
                article.intro,
                article.seo_description,
                article.seo_keywords,
                article.url_slug,
                article.full_article_content,
                article.article_sections,
                article.conclusion,
                article.call_to_action,
                article.word_count,
                article.reading_time
            ))
            conn.commit()
            return cursor.lastrowid

    def get_article(self, article_id: int) -> Optional[Dict[str, Any]]:
        """Get an article by ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM articles WHERE id = ?', (article_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_articles(self) -> list[Dict[str, Any]]:
        """Get all articles from the database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM articles ORDER BY created_at DESC')
            return [dict(row) for row in cursor.fetchall()]

    def search_articles(self, query: str) -> list[Dict[str, Any]]:
        """Search articles by title or content"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM articles
                WHERE title LIKE ? OR intro LIKE ? OR seo_description LIKE ?
                ORDER BY created_at DESC
            ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
            return [dict(row) for row in cursor.fetchall()]

    def delete_article(self, article_id: int) -> bool:
        """Delete an article by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM articles WHERE id = ?', (article_id,))
            conn.commit()
            return cursor.rowcount > 0