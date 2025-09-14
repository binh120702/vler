"""
Relationship rules for Vietnamese legal document analysis.
"""

from typing import Dict, List, Any, Optional
import re

from .base_rule import BaseRule
from ..config.rule_config import RuleConfig


class RelationshipRules:
    """Collection of relationship extraction rules."""
    
    def __init__(self, rule_config: RuleConfig):
        self.config = rule_config
        self.parameters = rule_config.rule_parameters
    
    def check_relationship(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                          relationship_def: Dict[str, str], 
                          document: List[Dict[str, Any]]) -> bool:
        """
        Check if a specific relationship exists between two entities.
        
        Args:
            entity1: First entity
            entity2: Second entity
            relationship_def: Relationship definition
            document: Document containing sentences
            
        Returns:
            True if relationship exists
        """
        if entity1.get('preview') == entity2.get('preview'):
            return False
        
        if entity1['type'] != relationship_def['src'] or entity2['type'] != relationship_def['dest']:
            return False
        
        relationship_name = relationship_def['name']
        
        # Apply specific rules based on relationship type
        if relationship_name in ['works_for', 'employs_as']:
            return self._check_works_for(entity1, entity2, document)
        
        elif relationship_name in ['resides_in', 'is_address_for']:
            return self._check_resides_in(entity1, entity2, document)
        
        elif relationship_name in ['was_born_on', 'marks_birth_of']:
            return self._check_was_born_on(entity1, entity2, document)
        
        elif relationship_name in ['is_located_in', 'is_host_to']:
            return self._check_is_located_in(entity1, entity2, document)
        
        elif relationship_name in ['was_founded_on', 'marks_founding_of']:
            return self._check_was_founded_on(entity1, entity2, document)
        
        elif relationship_name == 'represents_for':
            return self._check_represents_for(entity1, entity2, document)
        
        elif relationship_name == 'is_presented_by':
            return self._check_is_presented_by(entity1, entity2, document)
        
        elif relationship_name in ['issues_as', 'is_issued_by']:
            return self._check_issues_as(entity1, entity2, document)
        
        elif relationship_name == 'belongs_to':
            return self._check_belongs_to(entity1, entity2, document)
        
        elif relationship_name in ['marks_hearing_at', 'holds_session_on']:
            return self._check_marks_hearing_at(entity1, entity2, document)
        
        elif relationship_name in ['marks_effect_of', 'came_into_effect_on']:
            return self._check_marks_effect_of(entity1, entity2, document)
        
        elif relationship_name in ['marks_issue_of', 'is_issued_on']:
            return self._check_marks_issue_of(entity1, entity2, document)
        
        elif relationship_name == 'relates_to':
            return self._check_relates_to(entity1, entity2, document)
        
        elif relationship_name in ['disputes_with', 'is_disputed_by']:
            return self._check_disputes_with(entity1, entity2, document)
        
        elif relationship_name in ['files_with', 'receives_case_from']:
            return True
        
        elif relationship_name in ['appears_in', 'refers_to']:
            return self._check_appears_in(entity1, entity2, document)
        
        elif relationship_name in ['appears_before', 'issues_summons_to']:
            return True
        
        elif relationship_name in ['applies_in', 'is_enforced_by']:
            return True
        
        elif relationship_name == 'contains_within':
            return self._check_contains_within(entity1, entity2, document)
        
        elif relationship_name in ['is_claimed_by', 'is_owed_by', 'is_specified_by']:
            return self._check_is_claimed_by(entity1, entity2, document)
        
        elif relationship_name in ['claims_for', 'owes_to', 'specifies_for']:
            return self._check_claims_for(entity1, entity2, document)
        
        return False
    
    def _close(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
               k_dist: int = None) -> bool:
        """Check if two entities are close in the same sentence."""
        if k_dist is None:
            k_dist = self.parameters.get('close_distance', 3)
        
        dist = max(entity1['start'] - entity2['end'], entity2['start'] - entity1['end'])
        return dist <= k_dist
    
    def _close_sent(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                   k_dist: int = None, order: int = 0, flag: str = '') -> bool:
        """Check if two entities are close across sentences."""
        if k_dist is None:
            k_dist = self.parameters.get('close_sentence_distance', 3)
        
        if order == 0:
            dist = abs(entity1['sent_id'] - entity2['sent_id'])
        else:
            if order == 1:
                if entity1['type'] == flag:
                    dist = entity2['sent_id'] - entity1['sent_id']
                else:
                    dist = entity1['sent_id'] - entity2['sent_id']
            else:
                if entity1['type'] == flag:
                    dist = entity1['sent_id'] - entity2['sent_id']
                else:
                    dist = entity2['sent_id'] - entity1['sent_id']
        
        return dist >= 0 and dist <= k_dist
    
    def _contains(self, sentence: Dict[str, Any], words: List[str]) -> bool:
        """Check if sentence contains any of the given words."""
        for token in sentence.get('tokens', []):
            if token.lower() in [word.lower() for word in words]:
                return True
        return False
    
    def _is_money(self, entity: Dict[str, Any], document: List[Dict[str, Any]]) -> bool:
        """Check if entity is related to money."""
        sentence = document[entity['sent_id']]['tokens']
        money_keywords = self.parameters.get('money_keywords', ['đồng', 'nợ'])
        
        def is_post_token_of_money(x):
            return x.lower() in money_keywords
        
        def contains_likely_money_token(x):
            for tok in sentence[x['start']:x['end']]:
                if tok.lower() in ['triệu', 'tỷ']:
                    return True
            return False
        
        if contains_likely_money_token(entity):
            return True
        
        return (entity['end'] < len(sentence) and 
                is_post_token_of_money(sentence[entity['end']]))
    
    # Specific relationship checks
    def _check_works_for(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                        document: List[Dict[str, Any]]) -> bool:
        """Check works_for relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_resides_in(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                         document: List[Dict[str, Any]]) -> bool:
        """Check resides_in relationship."""
        return self._close_sent(entity1, entity2, k_dist=1, order=2, flag='LOC')
    
    def _check_was_born_on(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                          document: List[Dict[str, Any]]) -> bool:
        """Check was_born_on relationship."""
        birth_keywords = self.parameters.get('birth_keywords', ['sinh'])
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2, 5) and 
                self._contains(document[entity1['sent_id']], birth_keywords))
    
    def _check_is_located_in(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                            document: List[Dict[str, Any]]) -> bool:
        """Check is_located_in relationship."""
        return self._close_sent(entity1, entity2)
    
    def _check_was_founded_on(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                            document: List[Dict[str, Any]]) -> bool:
        """Check was_founded_on relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_represents_for(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                             document: List[Dict[str, Any]]) -> bool:
        """Check represents_for relationship."""
        if (entity2['sent_id'] < entity1['sent_id'] and 
            entity1['sent_id'] - entity2['sent_id'] <= 2):
            representation_keywords = self.parameters.get('representation_keywords', ['đại diện', 'bảo vệ'])
            for sentence in document[entity2['sent_id']:entity1['sent_id']+1]:
                if self._contains(sentence, representation_keywords):
                    return True
        return False
    
    def _check_is_presented_by(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                              document: List[Dict[str, Any]]) -> bool:
        """Check is_presented_by relationship."""
        if (entity1['sent_id'] < entity2['sent_id'] and 
            entity2['sent_id'] - entity1['sent_id'] <= 2):
            representation_keywords = self.parameters.get('representation_keywords', ['đại diện', 'bảo vệ'])
            for sentence in document[entity1['sent_id']:entity2['sent_id']+1]:
                if self._contains(sentence, representation_keywords):
                    return True
        return False
    
    def _check_issues_as(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                        document: List[Dict[str, Any]]) -> bool:
        """Check issues_as relationship."""
        return self._close_sent(entity1, entity2, 2)
    
    def _check_belongs_to(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                         document: List[Dict[str, Any]]) -> bool:
        """Check belongs_to relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_marks_hearing_at(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                               document: List[Dict[str, Any]]) -> bool:
        """Check marks_hearing_at relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_marks_effect_of(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                              document: List[Dict[str, Any]]) -> bool:
        """Check marks_effect_of relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_marks_issue_of(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                             document: List[Dict[str, Any]]) -> bool:
        """Check marks_issue_of relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_relates_to(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                         document: List[Dict[str, Any]]) -> bool:
        """Check relates_to relationship."""
        return self._close_sent(entity1, entity2, 2)
    
    def _check_disputes_with(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                            document: List[Dict[str, Any]]) -> bool:
        """Check disputes_with relationship."""
        return self._close_sent(entity1, entity2, 4)
    
    def _check_appears_in(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                         document: List[Dict[str, Any]]) -> bool:
        """Check appears_in relationship."""
        return self._close_sent(entity1, entity2, 2)
    
    def _check_contains_within(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                             document: List[Dict[str, Any]]) -> bool:
        """Check contains_within relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._close(entity1, entity2))
    
    def _check_is_claimed_by(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                            document: List[Dict[str, Any]]) -> bool:
        """Check is_claimed_by relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._is_money(entity1, document))
    
    def _check_claims_for(self, entity1: Dict[str, Any], entity2: Dict[str, Any], 
                         document: List[Dict[str, Any]]) -> bool:
        """Check claims_for relationship."""
        return (entity1['sent_id'] == entity2['sent_id'] and 
                self._is_money(entity2, document))
