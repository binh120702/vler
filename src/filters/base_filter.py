"""
Base filter class for entity filtering.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
import copy


class BaseFilter(ABC):
    """Abstract base class for entity filters."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    @abstractmethod
    def filter_entities(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Filter entities from a document.
        
        Args:
            data: Document with 'text' and 'label' keys
            
        Returns:
            Filtered document
        """
        pass
    
    def apply_filters(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply filters to a list of documents.
        
        Args:
            data: List of documents
            
        Returns:
            List of filtered documents
        """
        filtered_data = []
        for doc in data:
            filtered_doc = self.filter_entities(doc)
            filtered_data.append(filtered_doc)
        return filtered_data
