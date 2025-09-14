"""
Entity extraction modules for Vietnamese legal documents.
"""

from .llm_extractor import LLMExtractor
from .base_extractor import BaseExtractor

__all__ = ['LLMExtractor', 'BaseExtractor']
