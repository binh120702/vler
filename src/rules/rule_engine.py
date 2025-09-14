"""
Rule engine for extracting relationships between entities.
"""

from typing import Dict, List, Any, Optional, Tuple
from .base_rule import BaseRule
from .relationship_rules import RelationshipRules
from ..config.rule_config import RuleConfig


class RuleEngine:
    """Engine for applying relationship extraction rules."""
    
    def __init__(self, rule_config: Optional[RuleConfig] = None):
        self.rule_config = rule_config or RuleConfig()
        self.relationship_rules = RelationshipRules(self.rule_config)
    
    def extract_relationships(self, document: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract relationships from a document.
        
        Args:
            document: Document with sentences containing entities
            
        Returns:
            List of relationships found
        """
        # Flatten entities from all sentences
        entities = self._flatten_entities(document)
        
        relationships = []
        
        # Check all possible entity pairs
        for i in range(len(entities)):
            for j in range(i + 1, len(entities)):
                entity1, entity2 = entities[i], entities[j]
                
                # Check if relationship exists
                relationship = self._check_entity_pair(entity1, entity2, document)
                if relationship:
                    relationships.append(relationship)
        
        return relationships
    
    def _flatten_entities(self, document: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Flatten entities from all sentences with sentence ID."""
        entities = []
        sentence_id = 0
        
        for sentence in document:
            for entity in sentence.get('entities', []):
                entity_with_sent = entity.copy()
                entity_with_sent['sent_id'] = sentence_id
                entities.append(entity_with_sent)
            sentence_id += 1
        
        return entities
    
    def _check_entity_pair(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                           document: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Check if a relationship exists between two entities."""
        # Get relationship definition
        relationship_def = self.rule_config.get_relationship_definition(
            entity1['type'], entity2['type']
        )
        
        if not relationship_def:
            return None
        
        # Check if relationship exists using rules
        if self.relationship_rules.check_relationship(
            entity1, entity2, relationship_def, document
        ):
            return {
                'source': entity1,
                'target': entity2,
                'relationship': relationship_def['name'],
                'confidence': 1.0  # Rule-based, so high confidence
            }
        
        return None
    
    def get_available_relationships(self) -> List[Dict[str, str]]:
        """Get list of all available relationship types."""
        return self.rule_config.relationships
    
    def add_relationship_definition(self, src: str, dest: str, name: str) -> None:
        """Add a new relationship definition."""
        self.rule_config.relationships.append({
            'src': src,
            'dest': dest,
            'name': name
        })
    
    def remove_relationship_definition(self, src: str, dest: str) -> None:
        """Remove a relationship definition."""
        self.rule_config.relationships = [
            rel for rel in self.rule_config.relationships
            if not (rel['src'] == src and rel['dest'] == dest)
        ]
