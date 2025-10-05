import streamlit as st
import os
import json
from datetime import datetime
from typing import Dict, Any

# Import our modules
from database import DatabaseManager, Article
from scraper import WebScraper
from content_generator import ContentGenerator

# Page configuration
st.set_page_config(
    page_title="AI Artikel & SEO Generator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling with neutral colors
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    }

    /* Main Header Styles */
    .main-header {
        text-align: center;
        color: #2d3436;
        margin-bottom: 2rem;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    /* Success Message */
    .success-message {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        color: #155724;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border: 1px solid #b8dabc;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        font-weight: 500;
    }

    /* Error Message */
    .error-message {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        color: #721c24;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border: 1px solid #f1b0b7;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        font-weight: 500;
    }

    /* Article Preview */
    .article-preview {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 2rem;
        border-radius: 16px;
        margin: 1rem 0;
        border-left: 4px solid #6c757d;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .article-preview:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 24px rgba(0,0,0,0.15);
    }

    /* Publish Ready Container */
    .publish-ready {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 2.5rem;
        border-radius: 20px;
        margin: 1rem 0;
        border: 2px solid #6c757d;
        box-shadow: 0 12px 24px rgba(0,0,0,0.1);
        position: relative;
        overflow: hidden;
    }

    .publish-ready::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #6c757d 0%, #adb5bd 50%, #6c757d 100%);
    }

    /* Keyword Tags */
    .keyword-tag {
        display: inline-block;
        background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%);
        color: white;
        padding: 0.4rem 0.8rem;
        margin: 0.3rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 500;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }

    .keyword-tag:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 8px rgba(0,0,0,0.3);
        background: linear-gradient(135deg, #5a6268 0%, #495057 100%);
    }

    /* Sidebar Styles */
    .css-1d391kg {
        background: linear-gradient(180deg, #ffffff 0%, #f8f9fa 100%);
        border-right: 1px solid #dee2e6;
    }

    /* Button Styles */
    .stButton > button {
        background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #5a6268 0%, #495057 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0,0,0,0.2);
    }

    /* Input Field Styles */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #dee2e6;
        padding: 0.75rem;
        background: white;
        transition: border-color 0.3s ease, box-shadow 0.3s ease;
    }

    .stTextInput > div > div > input:focus {
        border-color: #6c757d;
        box-shadow: 0 0 0 3px rgba(108, 117, 125, 0.1);
    }

    /* Metric Cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border: 1px solid #dee2e6;
        padding: 1rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: all 0.3s ease;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0,0,0,0.1);
    }

    /* Expander Styles */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 12px;
        border: 1px solid #dee2e6;
        padding: 1rem;
        font-weight: 600;
        color: #2d3436;
    }

    /* Info Box Styles */
    .streamlit-info {
        background: linear-gradient(135deg, #e2e3e5 0%, #d6d8db 100%);
        border-left: 4px solid #6c757d;
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
    }

    /* Homepage Navigation */
    .nav-container {
        display: flex;
        justify-content: center;
        gap: 2rem;
        margin: 2rem 0;
        flex-wrap: wrap;
    }

    .nav-button {
        background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 12px;
        text-decoration: none;
        font-weight: 600;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        border: none;
        cursor: pointer;
    }

    .nav-button:hover {
        background: linear-gradient(135deg, #5a6268 0%, #495057 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0,0,0,0.2);
    }

    /* Feature Cards */
    .feature-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 2rem;
        border-radius: 16px;
        margin: 1rem 0;
        border: 1px solid #dee2e6;
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(0,0,0,0.15);
    }

    /* Loading Spinner */
    .stSpinner > div {
        border-top-color: #6c757d;
    }

    /* Scrollbar Styles */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: #6c757d;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #5a6268;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'db_manager' not in st.session_state:
        st.session_state.db_manager = DatabaseManager()
    if 'scraper' not in st.session_state:
        st.session_state.scraper = WebScraper()
    if 'content_generator' not in st.session_state:
        st.session_state.content_generator = ContentGenerator()
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None

def check_environment():
    """Check if required environment variables are set"""
    issues = []

    if not os.getenv("GROQ_API_KEY"):
        issues.append("GROQ_API_KEY tidak diatur dalam environment variables")

    if not os.getenv("FIRECRAWL_API_KEY"):
        issues.append("FIRECRAWL_API_KEY tidak diatur dalam environment variables")

    return issues

def display_homepage():
    """Display homepage with README content"""
    st.markdown('<h1 class="main-header">🏠 Selamat Datang di AI Artikel & SEO Generator</h1>', unsafe_allow_html=True)

    # Navigation buttons
    st.markdown('<div class="nav-container">', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🚀 Mulai Generate Artikel", key="start_generating", use_container_width=True):
            st.session_state.current_page = "generator"
            st.rerun()

    with col2:
        if st.button("📚 Lihat Dokumentasi", key="view_docs", use_container_width=True):
            st.session_state.current_page = "docs"
            st.rerun()

    with col3:
        if st.button("📊 Artikel Saya", key="my_articles", use_container_width=True):
            st.session_state.current_page = "articles"
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Try to read README.md content
    try:
        if os.path.exists("README.md"):
            with open("README.md", "r", encoding="utf-8") as f:
                readme_content = f.read()

            st.markdown("---")
            st.markdown("## 📖 Dokumentasi Lengkap")

            # Display README content in a nice format
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.markdown(readme_content)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("📄 File README.md tidak ditemukan. Menampilkan informasi default...")
            display_default_homepage()

    except Exception as e:
        st.warning(f"⚠️ Tidak dapat membaca README.md: {str(e)}")
        display_default_homepage()

def display_default_homepage():
    """Display default homepage content when README is not available"""
    st.markdown("## 🎯 Tentang Aplikasi Ini")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="feature-card">', unsafe_allow_html=True)
        st.markdown("### 🤖 Apa itu AI Artikel & SEO Generator?")
        st.markdown("""
        Aplikasi web-based yang menggunakan teknologi AI untuk mengubah URL apa pun menjadi artikel lengkap yang dioptimasi untuk SEO. Dilengkapi dengan workflow LangGraph yang canggih untuk menghasilkan konten berkualitas tinggi.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="feature-card">', unsafe_allow_html=True)
        st.markdown("### ⚡ Fitur Utama")
        features = [
            "🔍 Web Scraping dengan Firecrawl",
            "🧠 AI Content Generation",
            "📈 SEO Optimization",
            "📊 LangGraph Workflow",
            "💾 Database Storage"
        ]
        for feature in features:
            st.markdown(f"• {feature}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Quick stats
    st.markdown("## 📊 Statistik Cepat")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🔗 URLs Diproses", "0")
    with col2:
        st.metric("📝 Artikel Dihasilkan", "0")
    with col3:
        st.metric("🔤 Kata Kunci", "0")
    with col4:
        st.metric("⏱️ Waktu Simpan", "0 jam")

def display_articles_page():
    """Display all saved articles"""
    st.markdown('<h1 class="main-header">📚 Koleksi Artikel Saya</h1>', unsafe_allow_html=True)

    articles = st.session_state.db_manager.get_all_articles()

    if not articles:
        st.info("📝 Belum ada artikel yang dihasilkan. Mulai generate artikel pertama Anda!")

        if st.button("🚀 Generate Artikel Pertama", use_container_width=True):
            st.session_state.current_page = "generator"
            st.rerun()
    else:
        # Search functionality
        search_term = st.text_input("🔍 Cari artikel...", placeholder="Masukkan kata kunci...")

        if search_term:
            filtered_articles = [article for article in articles
                              if search_term.lower() in article['title'].lower()
                              or search_term.lower() in article['intro'].lower()]
        else:
            filtered_articles = articles

        st.markdown(f"📊 Menampilkan {len(filtered_articles)} dari {len(articles)} artikel")

        # Display articles
        for i, article in enumerate(filtered_articles):
            with st.expander(f"📄 {article['title']}", expanded=(i == 0)):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"**🔗 Sumber:** {article['source_url']}")
                    st.markdown(f"📅 **Dibuat:** {article['created_at']}")
                    st.markdown(f"🔤 **Slug:** `{article['url_slug']}`")
                    st.markdown(f"📝 **Intro:** {article['intro']}")

                    if article.get('word_count', 0) > 0:
                        st.markdown(f"📊 **Statistik:** {article['word_count']} kata, {article.get('reading_time', 0)} menit baca")

                with col2:
                    if st.button(f"👁️ Lihat", key=f"view_{article['id']}"):
                        st.session_state.current_result = {
                            'title': article['title'],
                            'intro': article['intro'],
                            'seo_description': article.get('seo_description', ''),
                            'seo_keywords': article.get('seo_keywords', ''),
                            'url_slug': article['url_slug'],
                            'source_url': article['source_url'],
                            'full_article_content': article.get('full_article_content', ''),
                            'word_count': article.get('word_count', 0),
                            'reading_time': article.get('reading_time', 0)
                        }
                        st.session_state.current_page = "viewer"
                        st.rerun()

                    if st.button(f"🗑️ Hapus", key=f"delete_{article['id']}"):
                        if st.session_state.db_manager.delete_article(article['id']):
                            st.success("✅ Artikel berhasil dihapus!")
                            st.rerun()
                        else:
                            st.error("❌ Gagal menghapus artikel")

def display_article_viewer():
    """Display a single article in view-only mode"""
    if st.session_state.current_result:
        display_publish_ready_article(st.session_state.current_result)

        if st.button("🔙 Kembali ke Koleksi", use_container_width=True):
            st.session_state.current_page = "articles"
            st.rerun()

def display_publish_ready_article(content: Dict[str, Any]):
    """Display the final article in publish-ready format"""
    st.markdown('<div class="publish-ready">', unsafe_allow_html=True)
    st.markdown("### 📝 Artikel Siap Publish")
    st.markdown("---")

    # Article Header
    st.markdown(f"## {content['title']}")

    # Article metadata
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"**URL Slug:** `{content['url_slug']}`")
    with col2:
        if 'word_count' in content:
            st.markdown(f"**Jumlah Kata:** {content['word_count']:,}")
    with col3:
        if 'reading_time' in content:
            st.markdown(f"**Waktu Baca:** {content['reading_time']} menit")

    st.markdown("---")

    # Display introduction
    st.markdown("### Pengenalan")
    st.markdown(content['intro'])

    # ALWAYS display full article content
    st.markdown("### 📖 Artikel Lengkap")
    st.markdown("---")

    if 'full_article_content' in content and content['full_article_content'] and content['full_article_content'].strip():
        # Display the full article with proper formatting
        full_article = content['full_article_content']

        # Format the full article with better readability
        paragraphs = full_article.split('\n\n')
        for paragraph in paragraphs:
            if paragraph.strip():
                # Check if paragraph is a heading
                stripped = paragraph.strip()
                if stripped.startswith('#'):
                    st.markdown(stripped)
                elif len(stripped) < 100 and stripped.endswith(':'):
                    st.markdown(f"#### {stripped}")
                else:
                    st.markdown(stripped)
                    st.markdown("")  # Add spacing between paragraphs
    else:
        # If no full article content, show message
        st.warning("📝 Artikel lengkap sedang dibuat...")
        st.info("💡 **Note**: Artikel lengkap (800-1500 kata) akan muncul di sini setelah proses generasi selesai. Silakan tunggu beberapa saat untuk hasil terbaik.")

    # Display article sections if available
    if 'article_sections' in content and content['article_sections']:
        st.markdown("---")
        st.markdown("### 📑 Struktur Artikel")

        try:
            import json
            sections = json.loads(content['article_sections']) if isinstance(content['article_sections'], str) else content['article_sections']

            if sections and len(sections) > 0:
                for i, section in enumerate(sections, 1):
                    if isinstance(section, dict) and 'heading' in section:
                        st.markdown(f"#### {i}. {section['heading']}")
                        if 'content' in section and section['content']:
                            st.markdown(section['content'])
                            st.markdown("")
        except Exception as e:
            st.info(f"📋 **Bagian Artikel**: {content['article_sections']}")

    # Display conclusion if available
    if 'conclusion' in content and content['conclusion'] and content['conclusion'].strip():
        st.markdown("---")
        st.markdown("### 📌 Kesimpulan")
        st.markdown(content['conclusion'])
    else:
        # Show placeholder for conclusion if not available
        if 'full_article_content' in content and content['full_article_content'] and content['full_article_content'].strip():
            st.markdown("---")
            st.info("📝 **Kesimpulan** akan ditambahkan di sini setelah proses generasi lengkap.")

    # Display call-to-action if available
    if 'call_to_action' in content and content['call_to_action'] and content['call_to_action'].strip():
        st.markdown("---")
        st.info(f"**💡 Call to Action:** {content['call_to_action']}")
    else:
        # Show placeholder for CTA if not available
        if 'full_article_content' in content and content['full_article_content'] and content['full_article_content'].strip():
            st.markdown("---")
            st.info("💡 **Call to Action** akan ditambahkan di sini untuk mendorong engagement pembaca.")

    # Display SEO information in an expandable section
    with st.expander("🔍 Informasi SEO"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Deskripsi SEO:**")
            st.info(content['seo_description'])

        with col2:
            st.markdown("**Kata Kunci SEO:**")
            keywords = content['seo_keywords'].split(',')
            for keyword in keywords:
                keyword = keyword.strip()
                if keyword:
                    st.markdown(f'<span class="keyword-tag">{keyword}</span>', unsafe_allow_html=True)

    # Display source information
    st.markdown("---")
    st.caption(f"📄 *Dihasilkan dari: {content.get('source_url', 'N/A')}*")

    st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main application function"""
    # Initialize session state
    initialize_session_state()

    # Initialize page state if not exists
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "home"

    # Check environment setup
    env_issues = check_environment()
    if env_issues:
        st.error("⚠️ Masalah Konfigurasi:")
        for issue in env_issues:
            st.error(f"• {issue}")
        st.error("Silakan atur environment variables yang diperlukan dan restart aplikasi.")
        return

    # Sidebar with navigation and settings
    with st.sidebar:
        st.header("🧭 Navigasi")

        # Navigation buttons
        if st.button("🏠 Beranda", use_container_width=True):
            st.session_state.current_page = "home"
            st.rerun()

        if st.button("🚀 Generate Artikel", use_container_width=True):
            st.session_state.current_page = "generator"
            st.rerun()

        if st.button("📚 Koleksi Artikel", use_container_width=True):
            st.session_state.current_page = "articles"
            st.rerun()

        if st.button("📖 Dokumentasi", use_container_width=True):
            st.session_state.current_page = "docs"
            st.rerun()

        st.markdown("---")

        # Generator settings (only show on generator page)
        if st.session_state.current_page == "generator":
            st.header("🔧 Pengaturan Generator")
            st.markdown("Masukkan URL untuk menghasilkan konten SEO-optimized.")

            # URL input
            url = st.text_input(
                "🔗 URL Website",
                placeholder="https://example.com/article",
                help="Masukkan URL website yang ingin Anda analisis dan hasilkan kontennya"
            )

            # Generate button
            generate_button = st.button(
                "🚀 Generate Artikel",
                type="primary",
                use_container_width=True,
                disabled=not url
            )

        st.markdown("---")

        # Recent articles
        st.subheader("📚 Artikel Terbaru")
        recent_articles = st.session_state.db_manager.get_all_articles()[:3]

        if recent_articles:
            for article in recent_articles:
                with st.expander(f"**{article['title']}**", expanded=False):
                    st.markdown(f"**URL:** {article['source_url']}")
                    st.markdown(f"**Dibuat:** {article['created_at']}")
                    st.markdown(f"**Slug:** `{article['url_slug']}`")
        else:
            st.info("Belum ada artikel yang dihasilkan.")

        # Stats
        st.markdown("---")
        all_articles = st.session_state.db_manager.get_all_articles()
        total_words = sum(article.get('word_count', 0) for article in all_articles)

        st.metric("📊 Total Artikel", len(all_articles))
        st.metric("📝 Total Kata", f"{total_words:,}")

    # Main content area based on current page
    if st.session_state.current_page == "home":
        display_homepage()

    elif st.session_state.current_page == "generator":
        st.markdown('<h1 class="main-header">🚀 Generate Artikel AI</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; color: #6b7280; margin-bottom: 2rem;">Ubah URL apa pun menjadi konten SEO-optimized dengan AI</p>', unsafe_allow_html=True)

        # Check if we have a URL from sidebar
        if 'url' in locals() and generate_button and url:
            # Validate URL
            if not st.session_state.scraper.validate_url(url):
                st.error("❌ Format URL tidak valid. Silakan masukkan URL yang valid.")
                return

            # Show loading spinner with step-by-step progress
            progress_bar = st.progress(0, text="🔄 Memulai proses...")

            # Step 1: Scrape content
            progress_bar.progress(25, text="📥 Mengambil konten dari URL...")
            scrape_result = st.session_state.scraper.scrape_content(url)

            if not scrape_result['success']:
                st.error(f"❌ Scraping gagal: {scrape_result['error']}")
                progress_bar.empty()
                return

            # Step 2: Generate content
            progress_bar.progress(50, text="🧠 Menganalisis konten dan menghasilkan SEO...")

            # Step 3: Generate full article
            progress_bar.progress(75, text="✍️ Menulis artikel lengkap (800-1500 kata)...")

            content_result = st.session_state.content_generator.generate_content(
                source_url=url,
                scraped_content=scrape_result['content']
            )

            progress_bar.progress(100, text="✅ Proses selesai!")

            # Clear progress bar after a short delay
            import time
            time.sleep(0.5)
            progress_bar.empty()

            if not content_result['success']:
                st.error(f"❌ Pembuatan konten gagal: {content_result['error']}")
                return

                # Step 3: Save to database
                try:
                    # Check if we have full article data
                    content_data = content_result['content']

                    article = Article(
                        source_url=url,
                        title=content_data['title'],
                        intro=content_data['intro'],
                        seo_description=content_data.get('seo_description'),
                        seo_keywords=content_data.get('seo_keywords'),
                        url_slug=content_data['url_slug'],
                        full_article_content=content_data.get('full_article_content'),
                        article_sections=json.dumps(content_data.get('article_sections', [])) if content_data.get('article_sections') else None,
                        conclusion=content_data.get('conclusion'),
                        call_to_action=content_data.get('call_to_action'),
                        word_count=content_data.get('word_count', 0),
                        reading_time=content_data.get('reading_time', 0)
                    )

                    article_id = st.session_state.db_manager.save_article(article)
                    content_data['id'] = article_id

                    # Store result in session state
                    st.session_state.current_result = content_data

                except Exception as e:
                    st.error(f"❌ Penyimpanan database gagal: {str(e)}")
                    return

            # Display success message with more details
            st.success("✅ Artikel lengkap berhasil dihasilkan!")
            st.markdown('<div class="success-message">🎉 Artikel SEO-optimized lengkap (800-1500 kata) telah dibuat dan disimpan ke database.</div>', unsafe_allow_html=True)

            # Show article generation summary
            if content_result['content'].get('word_count', 0) > 0:
                st.info(f"📊 **Artikel Generated**: {content_result['content']['word_count']:,} kata | Estimasi baca: {content_result['content'].get('reading_time', 0)} menit")

            # Check if full article was properly generated
            if not content_result['content'].get('full_article_content') or not content_result['content']['full_article_content'].strip():
                st.warning("⚠️ **Perhatian**: Artikel lengkap belum sepenuhnya tersedia. Anda dapat mencoba generate ulang.")

                if st.button("🔄 Generate Ulang Artikel Lengkap", use_container_width=True):
                    # Re-generate with same URL
                    with st.spinner("🔄 Menghasilkan ulang artikel lengkap..."):
                        new_content_result = st.session_state.content_generator.generate_content(
                            source_url=url,
                            scraped_content=scrape_result['content']
                        )
                        if new_content_result['success']:
                            content_result = new_content_result
                            st.success("✅ Generate ulang berhasil!")
                            st.rerun()
                        else:
                            st.error(f"❌ Generate ulang gagal: {new_content_result['error']}")

            # Display the publish-ready article
            display_publish_ready_article(content_result['content'])

            # Additional information
            with st.expander("📊 Analisis Konten"):
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Panjang Judul", len(content_result['content']['title']))

                with col2:
                    st.metric("Jumlah Kata Intro", len(content_result['content']['intro'].split()))

                with col3:
                    st.metric("Panjang SEO Desc", len(content_result['content']['seo_description']))

                with col4:
                    st.metric("Keywords", len(content_result['content']['seo_keywords'].split(',')))

            # Full article metrics if available
            if 'full_article_content' in content_result['content'] and content_result['content']['full_article_content']:
                with st.expander("📈 Metrik Artikel Lengkap"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        word_count = content_result['content'].get('word_count', 0)
                        st.metric("Total Kata", f"{word_count:,}")

                    with col2:
                        reading_time = content_result['content'].get('reading_time', 0)
                        st.metric("Waktu Baca", f"{reading_time} menit")

                    with col3:
                        sections_count = len(content_result['content'].get('article_sections', []))
                        st.metric("Bagian", sections_count)

        else:
            # Instructions section
            st.markdown("### 🚀 Cara Menggunakan")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("1️⃣ **Masukkan URL**")
                st.markdown("Paste URL dari website atau artikel yang ingin Anda analisis.")

            with col2:
                st.markdown("2️⃣ **Generate Konten**")
                st.markdown("Klik tombol untuk mengambil konten dan menghasilkan artikel SEO-optimized.")

            with col3:
                st.markdown("3️⃣ **Dapatkan Hasil**")
                st.markdown("Terima artikel siap publish dengan metadata dan kata kunci SEO.")

            st.markdown("---")
            st.markdown("### 🎯 Fitur")
            features = [
                "✅ **Web Scraping**: Ekstrak konten bersih dari URL apa pun menggunakan Firecrawl",
                "✅ **AI Content Generation**: Buat artikel unik dan SEO-optimized dengan Groq LLM",
                "✅ **SEO Optimization**: Hasilkan judul, deskripsi, dan kata kunci",
                "✅ **URL Slugs**: Buat URL slug yang friendly untuk mesin pencari",
                "✅ **Database Storage**: Simpan semua konten yang dihasilkan untuk referensi masa depan",
                "✅ **LangGraph Workflow**: Orkestrasi seluruh proses dengan LangGraph"
            ]

            for feature in features:
                st.markdown(feature)

    elif st.session_state.current_page == "articles":
        display_articles_page()

    elif st.session_state.current_page == "viewer":
        display_article_viewer()

    elif st.session_state.current_page == "docs":
        display_homepage()  # Reuse homepage for docs since it shows README

    # Display current result if available and we're not on a specific page
    elif st.session_state.current_result and st.session_state.current_page == "home":
        st.markdown("### 📄 Artikel Terbaru Dihasilkan")
        display_publish_ready_article(st.session_state.current_result)

if __name__ == "__main__":
    main()