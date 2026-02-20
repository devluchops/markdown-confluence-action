"""Markdown to HTML conversion with GitHub Flavored Markdown support."""

from markdown import markdown
from mdx_gfm import GithubFlavoredMarkdownExtension


def convert_markdown(content: str) -> str:
    """
    Convert markdown content to Confluence-compatible HTML.

    Uses GitHub Flavored Markdown extensions to support:
    - Tables
    - Fenced code blocks
    - Strikethrough
    - Autolinks
    - Task lists

    Args:
        content: Raw markdown content

    Returns:
        HTML string ready for Confluence editor
    """
    return markdown(content, extensions=[GithubFlavoredMarkdownExtension()])
