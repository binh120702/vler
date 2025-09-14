"""
Base extractor class for entity extraction.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import json


class BaseExtractor(ABC):
    """Abstract base class for entity extractors."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    @abstractmethod
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract entities from text.
        
        Args:
            text: Input text to extract entities from
            
        Returns:
            Dictionary mapping entity types to lists of entities
        """
        pass
    
    @abstractmethod
    def extract_entities_advanced(self, text: str) -> Dict[str, List[tuple]]:
        """
        Extract entities with position information.
        
        Args:
            text: Input text to extract entities from
            
        Returns:
            Dictionary mapping entity types to lists of (start, end, type, text) tuples
        """
        pass
    
    def convert_to_jsonl_format(self, entities: Dict[str, List[str]], text: str) -> Dict[str, Any]:
        """
        Convert extracted entities to JSONL format.
        
        Args:
            entities: Dictionary of entities by type
            text: Original text
            
        Returns:
            Dictionary with 'text' and 'label' keys
        """
        import re
        
        result = {
            'text': text,
            'label': []
        }
        
        for label_type, entity_list in entities.items():
            dup_check = []
            for entity in entity_list:
                entity = entity.strip()
                if entity == "" or entity == " ":
                    continue
                
                entity_length = len(entity)
                # Escape special regex characters
                escaped_entity = entity.replace('(', '\\(').replace(')', '\\)')
                
                try:
                    all_matches = [m.start() for m in re.finditer(escaped_entity.lower(), text.lower())]
                except Exception as e:
                    print(f'Error handling entity: {entity} - {e}')
                    continue
                
                for start in all_matches:
                    key = f"{start}_{entity_length}"
                    if key not in dup_check:
                        dup_check.append(key)
                        result['label'].append([start, start + entity_length, label_type])
        
        return result
    
    def convert_to_jsonl_advanced(self, entities: Dict[str, List[tuple]], text: str) -> Dict[str, Any]:
        """
        Convert advanced entities to JSONL format.
        
        Args:
            entities: Dictionary of entities with position info
            text: Original text
            
        Returns:
            Dictionary with 'text' and 'label' keys
        """
        result = {
            'text': text,
            'label': []
        }
        
        for label_type, entity_list in entities.items():
            for entity_info in entity_list:
                if len(entity_info) >= 3:
                    start, end, entity_type = entity_info[:3]
                    result['label'].append([start, end, entity_type])
        
        return result
