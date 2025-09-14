"""
Entity filtering module for cleaning and refining extracted entities.
"""

import re
import copy
from typing import Dict, List, Any, Optional, Tuple
from tqdm import tqdm

from .base_filter import BaseFilter


class EntityFilter(BaseFilter):
    """Comprehensive entity filter with multiple rule-based filters."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.rules = self._initialize_rules()
    
    def _initialize_rules(self) -> List[callable]:
        """Initialize all filtering rules."""
        return [
            self._rule_remove_short_entities,
            self._rule_special_case_correct,
            self._rule_special_location_guess,
            self._rule_special_location_correct,
            self._rule_1_court_priority,
            self._rule_2_location_priority,
            self._rule_3_role_conflicts,
            self._rule_4_duplicate_entities,
            self._rule_5_org_priority,
            self._rule_6_amt_conflicts,
            self._rule_7_amt_extension,
        ]
    
    def filter_entities(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply all filtering rules to a document.
        
        Args:
            data: Document with 'text' and 'label' keys
            
        Returns:
            Filtered document
        """
        filtered_data = copy.deepcopy(data)
        
        # Apply all rules in sequence
        for rule in self.rules:
            rule(filtered_data)
        
        return filtered_data
    
    def _rule_remove_short_entities(self, data: Dict[str, Any]) -> None:
        """Remove entities shorter than 2 characters."""
        data['label'] = [x for x in data['label'] if x[1] - x[0] >= 2]
    
    def _rule_special_case_correct(self, data: Dict[str, Any]) -> None:
        """Remove case-related entities from non-case documents."""
        if 'CASE' in data.get('name', ''):
            return
        
        case_relative_entities = ['CRIME_LOCATION', 'CRIME_TIME', 'CRIME_TOOL', 'CRIMINAL', 'VICTIM', 'PETITIONER', 'RESPONDENT']
        data['label'] = [x for x in data['label'] if x[2] not in case_relative_entities]
    
    def _rule_special_location_guess(self, data: Dict[str, Any]) -> None:
        """Add location entities after 'địa chỉ:' markers."""
        loc_guess = 'địa chỉ:'
        loc_guess_lower = loc_guess.lower()
        all_matches = [m.start() for m in re.finditer(loc_guess_lower, data['text'].lower())]
        
        for match_start in all_matches:
            start = match_start + len(loc_guess)
            end = start
            while end < len(data['text']) and data['text'][end] not in ['.', '\n']:
                end += 1
            data['label'].append((start, end, 'LOC'))
    
    def _rule_special_location_correct(self, data: Dict[str, Any]) -> None:
        """Combine adjacent location entities."""
        loc_entities = []
        for entity in data['label']:
            if entity[2] in ['LOC', 'CRIME_LOCATION']:
                loc_entities.append(entity)
        
        if len(loc_entities) < 2:
            return
        
        loc_entities = sorted(loc_entities, key=lambda x: x[0])
        i = 0
        while i < len(loc_entities) - 1:
            j = i
            while (j < len(loc_entities) - 1) and (loc_entities[j+1][0] - loc_entities[j][1] <= 10):
                j += 1
            if j != i:
                data['label'].append((loc_entities[i][0], loc_entities[j][1], 'LOC'))
            i = j + 1
    
    def _rule_1_court_priority(self, data: Dict[str, Any]) -> None:
        """Rule 1: COURT entities take priority over non-LOC entities."""
        self._apply_pairwise_rule(data, self._rule_1_check)
    
    def _rule_1_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 1 condition."""
        if self._contains(e1, e2) and e1[2] == 'COURT' and e2[2] != 'LOC':
            return (True, False)  # Keep e1, remove e2
        return (True, True)  # Keep both
    
    def _rule_2_location_priority(self, data: Dict[str, Any]) -> None:
        """Rule 2: LOC entities take priority over non-COURT entities."""
        self._apply_pairwise_rule(data, self._rule_2_check)
    
    def _rule_2_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 2 condition."""
        if self._duplicate(e1, e2) and e1[2] == 'LOC' and e2[2] != 'COURT':
            return (True, False)  # Keep e1, remove e2
        return (True, True)  # Keep both
    
    def _rule_3_role_conflicts(self, data: Dict[str, Any]) -> None:
        """Rule 3: Resolve conflicts between role entities."""
        self._apply_pairwise_rule(data, self._rule_3_check)
    
    def _rule_3_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 3 condition."""
        if self._duplicate(e1, e2):
            # PETITIONER/RESPONDENT take priority over VICTIM/CRIMINAL
            if ((e1[2] in ['PETITIONER', 'RESPONDENT'] and e2[2] in ['VICTIM', 'CRIMINAL']) or
                (e2[2] in ['PETITIONER', 'RESPONDENT'] and e1[2] in ['VICTIM', 'CRIMINAL'])):
                if e1[2] in ['PETITIONER', 'RESPONDENT']:
                    return (True, False)  # Keep PETITIONER/RESPONDENT
                else:
                    return (False, True)  # Keep PETITIONER/RESPONDENT
        return (True, True)  # Keep both
    
    def _rule_4_duplicate_entities(self, data: Dict[str, Any]) -> None:
        """Rule 4: Remove duplicate entities of the same type."""
        self._apply_pairwise_rule(data, self._rule_4_check)
    
    def _rule_4_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 4 condition."""
        if self._contains(e1, e2) and e1[2] == e2[2]:
            return (True, False)  # Keep e1, remove e2
        return (True, True)  # Keep both
    
    def _rule_5_org_priority(self, data: Dict[str, Any]) -> None:
        """Rule 5: ORG entities take priority over non-COURT entities."""
        self._apply_pairwise_rule(data, self._rule_5_check)
    
    def _rule_5_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 5 condition."""
        if self._duplicate(e1, e2) and e1[2] == 'ORG' and e2[2] != 'COURT':
            return (True, False)  # Keep e1, remove e2
        return (True, True)  # Keep both
    
    def _rule_6_amt_conflicts(self, data: Dict[str, Any]) -> None:
        """Rule 6: Remove AMT entities that conflict with other entities."""
        self._apply_pairwise_rule(data, self._rule_6_check)
    
    def _rule_6_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 6 condition."""
        if e1[2] == 'AMT' and e2[2] != 'AMT':
            if (self._cross(e1, e2) or self._contains(e1, e2) or self._contains(e2, e1)):
                return (False, True)  # Remove AMT, keep other
        return (True, True)  # Keep both
    
    def _rule_7_amt_extension(self, data: Dict[str, Any]) -> None:
        """Rule 7: Choose larger AMT entity when they contain each other."""
        self._apply_pairwise_rule(data, self._rule_7_check)
    
    def _rule_7_check(self, e1: Tuple, e2: Tuple) -> Tuple[bool, bool]:
        """Check rule 7 condition."""
        if self._contains(e1, e2) and e1[2] == 'AMT' and e2[2] == 'AMT':
            return (True, False)  # Keep larger AMT
        return (True, True)  # Keep both
    
    def _apply_pairwise_rule(self, data: Dict[str, Any], rule_check: callable) -> None:
        """Apply a pairwise rule to all entity pairs."""
        keep_list = [True] * len(data['label'])
        
        for i in range(len(data['label'])):
            for j in range(len(data['label'])):
                if i == j or not keep_list[i] or not keep_list[j]:
                    continue
                
                result = rule_check(data['label'][i], data['label'][j])
                keep_list[i] = result[0]
                keep_list[j] = result[1]
        
        data['label'] = [data['label'][i] for i in range(len(data['label'])) if keep_list[i]]
    
    # Helper methods for entity relationships
    def _duplicate(self, e1: Tuple, e2: Tuple) -> bool:
        """Check if two entities are duplicates."""
        return e1[0] == e2[0] and e1[1] == e2[1]
    
    def _cross(self, e1: Tuple, e2: Tuple) -> bool:
        """Check if two entities cross each other."""
        return ((e1[0] <= e2[0] and e1[1] > e2[0]) or 
                (e1[0] < e2[1] and e1[1] >= e2[1]))
    
    def _inside(self, e1: Tuple, e2: Tuple) -> bool:
        """Check if e1 is inside e2."""
        return e1[0] >= e2[0] and e1[1] <= e2[1]
    
    def _contains(self, e1: Tuple, e2: Tuple) -> bool:
        """Check if e1 contains e2."""
        return e1[0] <= e2[0] and e1[1] >= e2[1]
    
    def _very_close(self, e1: Tuple, e2: Tuple) -> bool:
        """Check if two entities are very close."""
        return e2[0] - e1[1] < 3
    
    def remake_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remake data by finding all occurrences of entities in text.
        
        Args:
            data: List of documents
            
        Returns:
            List of documents with all entity occurrences
        """
        new_data = []
        
        for doc in tqdm(data, desc="Remaking data"):
            text = doc['text']
            entities = [(l[0], l[1], l[2]) for l in doc['label']]
            
            tmp = {
                'text': text,
                'label': []
            }
            hash_memory = {}
            
            for entity in entities:
                if entity[1] - entity[0] < 3:
                    tmp['label'].append(entity)
                    continue
                
                entity_text = text[entity[0]:entity[1]]
                # Escape special regex characters
                escaped_text = re.escape(entity_text)
                
                key = f"{entity_text}_{entity[2]}"
                if key in hash_memory:
                    continue
                hash_memory[key] = 1
                
                try:
                    all_matches = [m.start() for m in re.finditer(escaped_text.lower(), text.lower())]
                    for match_start in all_matches:
                        start = match_start
                        end = match_start + entity[1] - entity[0]
                        entity_type = entity[2]
                        
                        # Check for duplicates
                        duplicate = False
                        for existing in tmp['label']:
                            if (existing[0] == start and existing[1] == end and 
                                existing[2] == entity_type):
                                duplicate = True
                                break
                        
                        if not duplicate:
                            tmp['label'].append((start, end, entity_type))
                except Exception as e:
                    print(f"Error processing entity {entity_text}: {e}")
            
            new_data.append(tmp)
        
        return new_data
