"""
Base rule class for relationship extraction.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple


class BaseRule(ABC):
    """Abstract base class for relationship extraction rules."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    @abstractmethod
    def check_relationship(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                          document: List[Dict[str, Any]]) -> bool:
        """
        Check if a relationship exists between two entities.
        
        Args:
            entity1: First entity
            entity2: Second entity
            document: Document containing sentences and tokens
            
        Returns:
            True if relationship exists, False otherwise
        """
        pass
    
    @abstractmethod
    def get_relationship_name(self) -> str:
        """Get the name of this relationship rule."""
        pass
