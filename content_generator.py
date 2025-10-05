import os
import json
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.schema import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict

load_dotenv()

class ContentState(TypedDict):
    """State for the content generation workflow"""
    messages: Annotated[list, add_messages]
    source_url: str
    scraped_content: str
    generated_content: Optional[Dict[str, Any]]
    full_article: Optional[Dict[str, Any]]
    error: Optional[str]

class ContentGenerator:
    """Content generator using LangGraph workflow with Groq LLM"""

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set")

        # Initialize Groq LLM with llama-3.3-70b-versatile
        self.llm = ChatGroq(
            api_key=self.groq_api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=2000
        )

        # Create the workflow graph
        self.workflow = self._create_workflow()
        self.app = self.workflow.compile()

    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow for content generation"""
        workflow = StateGraph(ContentState)

        # Add nodes
        workflow.add_node("validate_content", self._validate_content_node)
        workflow.add_node("generate_content", self._generate_content_node)
        workflow.add_node("create_slug", self._create_slug_node)
        workflow.add_node("generate_full_article", self._generate_full_article_node)

        # Add edges
        workflow.add_edge(START, "validate_content")
        workflow.add_edge("validate_content", "generate_content")
        workflow.add_edge("generate_content", "create_slug")
        workflow.add_edge("create_slug", "generate_full_article")
        workflow.add_edge("generate_full_article", END)

        return workflow

    def _validate_content_node(self, state: ContentState) -> ContentState:
        """Validate scraped content and prepare for generation"""
        try:
            content = state.get("scraped_content", "")
            if not content or len(content.strip()) < 100:
                return {
                    **state,
                    "error": "Insufficient content scraped from the URL. Please try a different URL."
                }

            # Clean content for better LLM processing
            content = content.strip()
            if len(content) > 8000:  # Truncate if too long
                content = content[:8000] + "..."

            return {
                **state,
                "scraped_content": content,
                "messages": [SystemMessage(content="Content validation successful")]
            }

        except Exception as e:
            return {
                **state,
                "error": f"Content validation failed: {str(e)}"
            }

    def _generate_content_node(self, state: ContentState) -> ContentState:
        """Generate SEO-optimized content using Groq LLM"""
        try:
            prompt = self._create_content_prompt(state["scraped_content"])

            messages = [
                SystemMessage(content="Anda adalah ahli pembuat konten SEO. Buat konten berkualitas tinggi yang dioptimasi berdasarkan materi sumber yang disediakan."),
                HumanMessage(content=prompt)
            ]

            response = self.llm.invoke(messages)

            # Parse the JSON response
            try:
                generated_content = json.loads(response.content)
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON from the response
                json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
                if json_match:
                    generated_content = json.loads(json_match.group())
                else:
                    raise ValueError("Failed to parse JSON response from LLM")

            # Validate required fields
            required_fields = ["title", "intro", "seo_description", "seo_keywords"]
            for field in required_fields:
                if field not in generated_content:
                    generated_content[field] = ""

            # Apply character limits
            generated_content["title"] = generated_content["title"][:65]
            generated_content["seo_description"] = generated_content["seo_description"][:150]

            # Ensure intro is approximately 50 words
            intro_words = generated_content["intro"].split()
            if len(intro_words) > 50:
                generated_content["intro"] = " ".join(intro_words[:50])

            return {
                **state,
                "generated_content": generated_content,
                "messages": [SystemMessage(content="Content generation successful")]
            }

        except Exception as e:
            return {
                **state,
                "error": f"Content generation failed: {str(e)}"
            }

    def _create_slug_node(self, state: ContentState) -> ContentState:
        """Create URL slug from the generated title"""
        try:
            title = state["generated_content"]["title"]

            # Create URL-friendly slug
            slug = title.lower()
            slug = re.sub(r'[^\w\s-]', '', slug)  # Remove special characters
            slug = re.sub(r'[-\s]+', '-', slug)  # Replace spaces and multiple hyphens with single hyphen
            slug = slug.strip('-')  # Remove leading/trailing hyphens
            slug = slug[:38]  # Limit to 38 characters

            state["generated_content"]["url_slug"] = slug

            return {
                **state,
                "messages": [SystemMessage(content="Slug creation successful")]
            }

        except Exception as e:
            return {
                **state,
                "error": f"Slug creation failed: {str(e)}"
            }

    def _generate_full_article_node(self, state: ContentState) -> ContentState:
        """Generate a complete article based on previously generated content"""
        try:
            # Extract SEO components from previous step
            title = state["generated_content"]["title"]
            intro = state["generated_content"]["intro"]
            seo_description = state["generated_content"]["seo_description"]
            seo_keywords = state["generated_content"]["seo_keywords"]
            url_slug = state["generated_content"]["url_slug"]
            scraped_content = state["scraped_content"]

            # Create prompt for full article generation
            full_article_prompt = self._create_full_article_prompt(
                title, intro, scraped_content, seo_keywords
            )

            # Initialize a new LLM with higher token limit for article generation
            article_llm = ChatGroq(
                api_key=self.groq_api_key,
                model="llama-3.3-70b-versatile",
                temperature=0.7,
                max_tokens=4000  # Increased token limit for longer article
            )

            messages = [
                SystemMessage(content="Anda adalah penulis konten ahli yang membuat artikel menarik dan terstruktur dengan baik yang dioptimasi untuk pembaca dan mesin pencari."),
                HumanMessage(content=full_article_prompt)
            ]

            response = article_llm.invoke(messages)

            # Parse the JSON response
            try:
                # Clean the response content
                cleaned_content = response.content.strip()
                # Remove any control characters
                cleaned_content = ''.join(char for char in cleaned_content if ord(char) >= 32 or char in '\n\r\t')

                full_article_content = json.loads(cleaned_content)
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON from the response
                try:
                    json_match = re.search(r'\{.*\}', cleaned_content, re.DOTALL)
                    if json_match:
                        json_str = json_match.group()
                        # Clean JSON string
                        json_str = ''.join(char for char in json_str if ord(char) >= 32 or char in '\n\r\t')
                        full_article_content = json.loads(json_str)
                    else:
                        raise ValueError("No JSON found in response")
                except:
                    # Fallback: create a structured article from plain text
                    full_article_content = {
                        "full_article": response.content,
                        "article_sections": [],
                        "conclusion": "",
                        "call_to_action": ""
                    }

            # Create the complete article structure
            full_article = {
                "title": title,
                "intro": intro,
                "seo_description": seo_description,
                "seo_keywords": seo_keywords,
                "url_slug": url_slug,
                "full_article_content": full_article_content.get("full_article", ""),
                "article_sections": full_article_content.get("article_sections", []),
                "conclusion": full_article_content.get("conclusion", ""),
                "call_to_action": full_article_content.get("call_to_action", ""),
                "source_url": state["source_url"],
                "estimated_reading_time": self._estimate_reading_time(full_article_content.get("full_article", "")),
                "word_count": self._count_words(full_article_content.get("full_article", ""))
            }

            return {
                **state,
                "full_article": full_article,
                "messages": [SystemMessage(content="Full article generation successful")]
            }

        except Exception as e:
            return {
                **state,
                "error": f"Full article generation failed: {str(e)}"
            }

    def _create_full_article_prompt(self, title: str, intro: str, scraped_content: str, seo_keywords: str) -> str:
        """Create the prompt for full article generation"""
        return f"""
        Berdasarkan judul, pengenalan, dan konten sumber di bawah ini, tulis artikel lengkap dan menarik yang siap untuk dipublikasikan.

        **Judul:** {title}
        **Pengenalan:** {intro}
        **Kata Kunci SEO:** {seo_keywords}

        **Konten Sumber untuk Referensi:**
        ---
        {scraped_content[:3000]}  # Batasi 3000 karakter pertama untuk konteks
        ---

        Mohon tulis artikel komprehensif dalam format JSON dengan struktur berikut:

        {{
            "full_article": "Teks artikel lengkap termasuk pengenalan, paragraf badan, dan kesimpulan. Artikel harus 800-1500 kata, terstruktur dengan baik dengan heading yang tepat dan konten yang menarik.",
            "article_sections": [
                {{
                    "heading": "Heading bagian",
                    "content": "Konten bagian (2-3 paragraf)"
                }},
                {{
                    "heading": "Heading bagian lain",
                    "content": "Konten bagian"
                }}
            ],
            "conclusion": "Paragraf kesimpulan yang kuat yang merangkum poin-poin penting dan memberikan penutup",
            "call_to_action": "Kalimat atau paragraf call-to-action yang mendorong engagement pembaca"
        }}

        **Panduan:**
        1. Kembangkan di luar pengenalan untuk membuat artikel lengkap dan bernilai
        2. Sertakan 3-5 bagian yang dikembangkan dengan baik dengan heading yang jelas
        3. Tulis dengan nada yang menarik dan profesional yang sesuai untuk topik
        4. Integrasikan kata kunci SEO secara alami di seluruh konten
        5. Pastikan transisi yang halus antar bagian
        6. Sediakan wawasan berharga dan informasi yang dapat ditindaklanjuti
        7. Sertakan kesimpulan yang kuat dan call-to-action
        8. Panjang artikel total: 800-1500 kata
        9. Buat artikel unik dan lebih bernilai daripada konten sumber

        Kembalikan HANYA objek JSON, tidak ada yang lain.
        """

    def _estimate_reading_time(self, content: str) -> int:
        """Estimate reading time in minutes (average 200 words per minute)"""
        word_count = self._count_words(content)
        reading_time = round(word_count / 200)
        return max(1, reading_time)

    def _count_words(self, content: str) -> int:
        """Count words in content"""
        if not content:
            return 0
        return len(content.split())

    def _create_content_prompt(self, scraped_content: str) -> str:
        """Create the prompt for content generation"""
        return f"""
        Berdasarkan konten yang di-scrape berikut, buat konten artikel yang dioptimasi untuk SEO.

        Konten yang akan dianalisis:
        ---
        {scraped_content}
        ---

        Mohon buat konten berikut dalam format JSON:

        {{
            "title": "Judul yang menarik (maksimal 65 karakter) yang mencakup esensi konten",
            "intro": "Paragraf pembuka yang menarik (sekitar 50 kata) yang memikat pembaca",
            "seo_description": "Meta deskripsi yang dioptimasi untuk mesin pencari (maksimal 150 karakter)",
            "seo_keywords": "Daftar 20 kata kunci SEO yang relevan, dipisahkan dengan koma"
        }}

        Panduan:
        1. Judul harus menarik, relevan, dan di bawah 65 karakter
        2. Pengenalan harus menarik dan sekitar 50 kata
        3. Deskripsi SEO harus merangkum konten dan di bawah 150 karakter
        4. Kata kunci harus relevan dan mencakup istilah primer dan sekunder
        5. Semua konten harus unik dan bukan hanya menyalin dari sumber
        6. Fokus pada membuat konten bernilai tambah yang meningkatkan dari aslinya

        Kembalikan HANYA objek JSON, tidak ada yang lain.
        """

    def generate_content(self, source_url: str, scraped_content: str) -> Dict[str, Any]:
        """
        Generate content from scraped URL content

        Args:
            source_url: Original URL that was scraped
            scraped_content: Content extracted from the URL

        Returns:
            Dictionary containing generated content or error information
        """
        try:
            initial_state = {
                "messages": [],
                "source_url": source_url,
                "scraped_content": scraped_content,
                "generated_content": None,
                "error": None
            }

            result = self.app.invoke(initial_state)

            if result.get("error"):
                return {
                    "success": False,
                    "error": result["error"],
                    "content": None
                }

            # Return the full article if available, otherwise return basic content
            if "full_article" in result and result["full_article"]:
                return {
                    "success": True,
                    "error": None,
                    "content": result["full_article"]
                }
            else:
                return {
                    "success": True,
                    "error": None,
                    "content": result["generated_content"]
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Workflow execution failed: {str(e)}",
                "content": None
            }