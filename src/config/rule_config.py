"""
Rule configuration for relationship extraction.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any


@dataclass
class RuleConfig:
    """Configuration for relationship extraction rules."""
    
    # Available relationship definitions
    relationships: List[Dict[str, str]] = None
    
    # Rule parameters
    rule_parameters: Dict[str, Any] = None
    
    # Which rules to apply (empty means all)
    enabled_rules: List[str] = None
    
    def __post_init__(self):
        if self.relationships is None:
            self.relationships = [
                # PER relationships
                {'src': 'PER', 'dest': 'PER', 'name': 'represents_for'},
                {'src': 'PER', 'dest': 'ORG', 'name': 'works_for'},
                {'src': 'PER', 'dest': 'LOC', 'name': 'resides_in'},
                {'src': 'PER', 'dest': 'DATE', 'name': 'was_born_on'},
                {'src': 'PER', 'dest': 'AMT', 'name': 'pays_to'},
                {'src': 'PER', 'dest': 'PETITIONER', 'name': 'represents_for'},
                {'src': 'PER', 'dest': 'RESPONDENT', 'name': 'represents_for'},
                
                # ORG relationships
                {'src': 'ORG', 'dest': 'PER', 'name': 'employs_as'},
                {'src': 'ORG', 'dest': 'LOC', 'name': 'is_located_in'},
                {'src': 'ORG', 'dest': 'DATE', 'name': 'was_founded_on'},
                {'src': 'ORG', 'dest': 'PETITIONER', 'name': 'represents_for'},
                {'src': 'ORG', 'dest': 'RESPONDENT', 'name': 'represents_for'},
                {'src': 'ORG', 'dest': 'DOCID', 'name': 'issues_as'},
                
                # LOC relationships
                {'src': 'LOC', 'dest': 'PER', 'name': 'is_address_for'},
                {'src': 'LOC', 'dest': 'ORG', 'name': 'is_host_to'},
                {'src': 'LOC', 'dest': 'LOC', 'name': 'belongs_to'},
                {'src': 'LOC', 'dest': 'PETITIONER', 'name': 'is_address_for'},
                {'src': 'LOC', 'dest': 'RESPONDENT', 'name': 'is_address_for'},
                {'src': 'LOC', 'dest': 'COURT', 'name': 'is_venue_for'},
                
                # DATE relationships
                {'src': 'DATE', 'dest': 'PER', 'name': 'marks_birth_of'},
                {'src': 'DATE', 'dest': 'ORG', 'name': 'marks_founding_of'},
                {'src': 'DATE', 'dest': 'PETITIONER', 'name': 'marks_birth_of'},
                {'src': 'DATE', 'dest': 'RESPONDENT', 'name': 'marks_birth_of'},
                {'src': 'DATE', 'dest': 'COURT', 'name': 'marks_hearing_at'},
                {'src': 'DATE', 'dest': 'STATUTE', 'name': 'marks_effect_of'},
                
                # PETITIONER relationships
                {'src': 'PETITIONER', 'dest': 'PER', 'name': 'is_presented_by'},
                {'src': 'PETITIONER', 'dest': 'ORG', 'name': 'is_presented_by'},
                {'src': 'PETITIONER', 'dest': 'LOC', 'name': 'resides_in'},
                {'src': 'PETITIONER', 'dest': 'AMT', 'name': 'claims_for'},
                {'src': 'PETITIONER', 'dest': 'RESPONDENT', 'name': 'disputes_with'},
                
                # RESPONDENT relationships
                {'src': 'RESPONDENT', 'dest': 'PER', 'name': 'is_presented_by'},
                {'src': 'RESPONDENT', 'dest': 'ORG', 'name': 'is_presented_by'},
                {'src': 'RESPONDENT', 'dest': 'LOC', 'name': 'resides_in'},
                {'src': 'RESPONDENT', 'dest': 'AMT', 'name': 'owes_to'},
                {'src': 'RESPONDENT', 'dest': 'PETITIONER', 'name': 'is_disputed_by'},
                
                # COURT relationships
                {'src': 'COURT', 'dest': 'LOC', 'name': 'is_located_in'},
                {'src': 'COURT', 'dest': 'DATE', 'name': 'holds_session_on'},
                {'src': 'COURT', 'dest': 'DOCID', 'name': 'issues_as'},
                {'src': 'COURT', 'dest': 'STATUTE', 'name': 'applies_in'},
                
                # STATUTE relationships
                {'src': 'STATUTE', 'dest': 'DATE', 'name': 'came_into_effect_on'},
                {'src': 'STATUTE', 'dest': 'PROVISION', 'name': 'contains_within'},
                {'src': 'STATUTE', 'dest': 'COURT', 'name': 'is_enforced_by'},
                
                # PROVISION relationships
                {'src': 'PROVISION', 'dest': 'STATUTE', 'name': 'belongs_to'},
                
                # DOCID relationships
                {'src': 'DOCID', 'dest': 'COURT', 'name': 'is_issued_by'},
                {'src': 'DOCID', 'dest': 'DATE', 'name': 'is_issued_on'},
                {'src': 'DOCID', 'dest': 'PETITIONER', 'name': 'appears_in'},
                {'src': 'DOCID', 'dest': 'RESPONDENT', 'name': 'appears_in'},
                
                # AMT relationships
                {'src': 'AMT', 'dest': 'PER', 'name': 'is_claimed_by'},
                {'src': 'AMT', 'dest': 'PETITIONER', 'name': 'is_claimed_by'},
                {'src': 'AMT', 'dest': 'RESPONDENT', 'name': 'is_owed_by'},
                {'src': 'AMT', 'dest': 'STATUTE', 'name': 'is_specified_by'},
            ]
        
        if self.rule_parameters is None:
            self.rule_parameters = {
                'close_distance': 3,
                'close_sentence_distance': 3,
                'money_keywords': ['đồng', 'nợ', 'triệu', 'tỷ'],
                'representation_keywords': ['đại diện', 'bảo vệ'],
                'birth_keywords': ['sinh']
            }
        
        if self.enabled_rules is None:
            self.enabled_rules = []
    
    def get_relationships_by_type(self, entity_type: str) -> List[Dict[str, str]]:
        """Get all relationships for a specific entity type."""
        return [rel for rel in self.relationships if rel['src'] == entity_type]
    
    def get_relationship_definition(self, src: str, dest: str) -> Optional[Dict[str, str]]:
        """Get relationship definition between two entity types."""
        for rel in self.relationships:
            if rel['src'] == src and rel['dest'] == dest:
                return rel
        return None
