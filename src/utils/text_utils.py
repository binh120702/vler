"""
Text utility functions for the Vietnamese Legal Entity Recognition system.
"""

import re
from typing import List, Tuple, Optional


class TextUtils:
    """Utility class for text processing operations."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean text by removing extra whitespace and normalizing."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        return text
    
    @staticmethod
    def tokenize_text(text: str) -> List[str]:
        """Simple tokenization for Vietnamese text."""
        # Split by whitespace and punctuation
        tokens = re.findall(r'\S+', text)
        return tokens
    
    @staticmethod
    def find_entity_positions(text: str, entity: str) -> List[Tuple[int, int]]:
        """Find all positions of an entity in text."""
        positions = []
        entity_lower = entity.lower()
        text_lower = text.lower()
        
        start = 0
        while True:
            pos = text_lower.find(entity_lower, start)
            if pos == -1:
                break
            positions.append((pos, pos + len(entity)))
            start = pos + 1
        
        return positions
    
    @staticmethod
    def extract_sentences(text: str) -> List[str]:
        """Extract sentences from text."""
        # Simple sentence splitting for Vietnamese
        sentences = re.split(r'[.!?]\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    @staticmethod
    def normalize_vietnamese_text(text: str) -> str:
        """Normalize Vietnamese text."""
        # Remove diacritics normalization if needed
        # This is a placeholder - implement based on your needs
        return text
    
    @staticmethod
    def check_entity_overlap(entity1: Tuple[int, int], entity2: Tuple[int, int]) -> bool:
        """Check if two entities overlap."""
        start1, end1 = entity1
        start2, end2 = entity2
        
        return not (end1 <= start2 or end2 <= start1)
    
    @staticmethod
    def get_entity_text(text: str, start: int, end: int) -> str:
        """Get text for an entity given start and end positions."""
        return text[start:end]
    
    @staticmethod
    def validate_entity_positions(text: str, entities: List[Tuple[int, int, str]]) -> List[Tuple[int, int, str]]:
        """Validate entity positions and remove invalid ones."""
        valid_entities = []
        text_length = len(text)
        
        for start, end, entity_type in entities:
            if 0 <= start < end <= text_length:
                valid_entities.append((start, end, entity_type))
            else:
                print(f"Invalid entity position: {start}-{end} for type {entity_type}")
        
        return valid_entities
    
    @staticmethod
    def merge_overlapping_entities(entities: List[Tuple[int, int, str]]) -> List[Tuple[int, int, str]]:
        """Merge overlapping entities of the same type."""
        if not entities:
            return entities
        
        # Sort by start position
        sorted_entities = sorted(entities, key=lambda x: x[0])
        merged = [sorted_entities[0]]
        
        for current in sorted_entities[1:]:
            last = merged[-1]
            
            # If entities overlap and are same type, merge them
            if (TextUtils.check_entity_overlap((last[0], last[1]), (current[0], current[1])) and
                last[2] == current[2]):
                # Merge by taking the union of positions
                new_start = min(last[0], current[0])
                new_end = max(last[1], current[1])
                merged[-1] = (new_start, new_end, last[2])
            else:
                merged.append(current)
        
        return merged
    
    @staticmethod
    def extract_context(text: str, entity_start: int, entity_end: int, 
                       context_window: int = 50) -> str:
        """Extract context around an entity."""
        context_start = max(0, entity_start - context_window)
        context_end = min(len(text), entity_end + context_window)
        return text[context_start:context_end]
    
    @staticmethod
    def find_keywords_in_text(text: str, keywords: List[str]) -> List[Tuple[int, int, str]]:
        """Find keywords in text and return their positions."""
        positions = []
        text_lower = text.lower()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            start = 0
            while True:
                pos = text_lower.find(keyword_lower, start)
                if pos == -1:
                    break
                positions.append((pos, pos + len(keyword), keyword))
                start = pos + 1
        
        return positions
