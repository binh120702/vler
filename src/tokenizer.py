"""
Tokenizer module for Vietnamese text processing.
"""

import unicodedata
import copy
from typing import List, Dict, Any, Tuple, Optional
from underthesea import chunk, sent_tokenize, text_normalize


class VietnameseTokenizer:
    """Vietnamese text tokenizer with character and token level support."""
    
    def __init__(self):
        self.supported_modes = ['character', 'token']
    
    def chunk_document(self, text: str) -> List[List[str]]:
        """
        Chunk a document: split by lines, then each line will be chunked by underthesea.
        
        Args:
            text: Input text
            
        Returns:
            List of sentences, each sentence is a list of tokens
        """
        sentences = []
        for row in text.split('\n'):
            for sentence in sent_tokenize(row):
                sentences.append(sentence)
        
        chunked_sentences = []
        for sentence in sentences:
            chunked = chunk(sentence)
            token_only_list = [tri[0] for tri in chunked]
            chunked_sentences.append(token_only_list)
        
        return chunked_sentences
    
    def normalize_unicode_data(self, data: str, entities: List[List[int]]) -> Tuple[str, List[List[int]]]:
        """
        Normalize unicode data and adjust entity positions.
        
        Args:
            data: Input text
            entities: List of entities with [start, end, type] format
            
        Returns:
            Tuple of (normalized_text, adjusted_entities)
        """
        normalized = unicodedata.normalize("NFC", data)
        abnormals = []
        pre = 0
        
        for i in range(len(data)):
            for j in range(2, 6):
                if i + j > len(data):
                    break
                if data[i:i+j].strip() != data[i:i+j]:
                    continue
                if text_normalize(data[i:i+j]) == normalized[i-pre]:
                    for x in range(i+1, i+j):
                        abnormals.append(x)
                    pre += j - 1
                    break
        
        adjusted_entities = []
        for entity in entities:
            # Convert tuple to list if needed
            entity_list = list(entity) if isinstance(entity, tuple) else entity
            cnt0 = cnt1 = 0
            for i in abnormals:
                if i <= entity_list[0]:
                    cnt0 += 1
                if i < entity_list[1]:
                    cnt1 += 1
            entity_list[0] -= cnt0
            entity_list[1] -= cnt1
            adjusted_entities.append(entity_list)
        
        return normalized, adjusted_entities
    
    def _typo_error(self, id: int, text: str) -> bool:
        """Check for typo error in text."""
        if id - 2 >= 0 and id + 4 <= len(text):
            if text[id-2:id+4].lower() == "nghành":
                return True
        return False
    
    def extract_entities_from_character_level(self, tokenized_text: List[List[str]], 
                                            original_text: str, 
                                            character_entities: List[List[int]]) -> Dict[int, List[List[int]]]:
        """
        Extract entities from character level and convert to token level.
        
        Args:
            tokenized_text: Tokenized sentences
            original_text: Original text
            character_entities: Character-level entities
            
        Returns:
            Dictionary mapping sentence_id to list of token-level entities
        """
        # Create tokenized concatenated text
        char_concat = ''
        token_numbers = []
        sentence_numbers = []
        
        for sent_id, sentence in enumerate(tokenized_text):
            for tok_id, token in enumerate(sentence):
                for char in token:
                    if char not in '\n \t':
                        char_concat += char
                        sentence_numbers.append(sent_id)
                        token_numbers.append(tok_id)
        
        # Create original concatenated text
        char_original = ''
        removed_positions = []
        
        for id, char in enumerate(original_text):
            if char != ' ' and char != '\n' and char != '\xa0' and not self._typo_error(id, original_text):
                char_original += char
            else:
                removed_positions.append(id)
        
        if len(char_original) != len(char_concat):
            raise RuntimeError(f"Length mismatch: original={len(char_original)}, tokenized={len(char_concat)}")
        
        # Adjust entity positions
        adjusted_entities = []
        for entity in character_entities:
            # Convert tuple to list if needed
            entity_list = list(entity) if isinstance(entity, tuple) else entity
            cnt0 = cnt1 = 0
            for pos in removed_positions:
                if pos <= entity_list[0]:
                    cnt0 += 1
                if pos < entity_list[1]:
                    cnt1 += 1
            entity_list[0] -= cnt0
            entity_list[1] -= cnt1
            adjusted_entities.append(entity_list)
        
        # Convert to token-level entities
        token_entities = {}
        for i in range(len(tokenized_text)):
            token_entities[i] = []
        
        for entity in adjusted_entities:
            sent_id = sentence_numbers[entity[0]]
            tok_start = token_numbers[entity[0]]
            tok_end = token_numbers[entity[1] - 1] + 1
            entity_type = entity[2]
            token_entities[sent_id].append([tok_start, tok_end, entity_type])
        
        return token_entities
    
    def convert_to_token_format(self, text: str, character_entities: List[List[int]]) -> List[Dict[str, Any]]:
        """
        Convert character-level entities to token-level format.
        
        Args:
            text: Input text
            character_entities: Character-level entities
            
        Returns:
            List of sentences with token-level entities
        """
        # Normalize text and entities
        normalized_text, normalized_entities = self.normalize_unicode_data(text, character_entities)
        
        # Tokenize document
        tokenized_sentences = self.chunk_document(normalized_text)
        
        # Convert entities to token level
        token_entities = self.extract_entities_from_character_level(
            tokenized_sentences, normalized_text, normalized_entities
        )
        
        # Create document format
        document = []
        for sent_id, sentence_tokens in enumerate(tokenized_sentences):
            sentence_data = {
                'tokens': sentence_tokens,
                'entities': []
            }
            
            for entity in token_entities.get(sent_id, []):
                sentence_data['entities'].append({
                    'start': entity[0],
                    'end': entity[1],
                    'type': entity[2],
                    'preview': ' '.join(sentence_tokens[entity[0]:entity[1]])
                })
            
            document.append(sentence_data)
        
        return document
    
    def convert_to_character_format(self, text: str, character_entities: List[List[int]]) -> Dict[str, Any]:
        """
        Convert to character-level format (original format).
        
        Args:
            text: Input text
            character_entities: Character-level entities
            
        Returns:
            Document in character-level format
        """
        return {
            'text': text,
            'label': character_entities
        }
