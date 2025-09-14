"""
LLM-based entity extractor using OpenAI GPT models.
"""

import os
import re
import json
from typing import Dict, List, Optional, Any
from openai import OpenAI
from dotenv import load_dotenv
import tiktoken

from .base_extractor import BaseExtractor
from ..config.entity_config import EntityConfig


class LLMExtractor(BaseExtractor):
    """Entity extractor using OpenAI GPT models."""
    
    def __init__(self, model: str = "gpt-4o-mini", entity_config: Optional[EntityConfig] = None):
        super().__init__()
        
        load_dotenv()
        self.api_key = os.getenv('OPENAI_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.entity_config = entity_config or EntityConfig()
        
    def num_tokens_from_string(self, string: str) -> int:
        """Returns the number of tokens in a text string."""
        encoding = tiktoken.encoding_for_model(self.model)
        num_tokens = len(encoding.encode(string))
        return num_tokens
    
    def ask(self, question: str) -> str:
        """Send a question to the LLM and get response."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system", 
                    "content": """You are an advanced chatbot specialized in Vietnamese legal document analysis. 
                     Your primary task is to act as a Nested Named Entity Recognition tagger for Vietnamese legal text."""
                },
                {"role": "user", "content": question}
            ]
        )
        return response.choices[0].message.content
    
    def extract_entities(self, text: str, allowed_types: Optional[List[str]] = None) -> Dict[str, List[str]]:
        """
        Extract entities from text using LLM.
        
        Args:
            text: Input text
            allowed_types: List of entity types to extract (None for all)
            
        Returns:
            Dictionary mapping entity types to lists of entities
        """
        schema = """
        Given the following set of labels: {}

        Based on the provided set of labels, identify named entities (which may be nested) belong to the {} class in the following document:
        {}

        Some examples:
        {}
        
        Let's think step by step and answer in a single line, listing the entities separated by "___", do not add any unnecessary information.
        """
        
        entities_dict = {}
        labels_text = self.entity_config.get_entity_definitions_text()
        
        # Iterate through all entity types
        for line in labels_text.split('\n'):
            if not line.strip():
                continue
                
            entity_type = line.split()[0]
            
            # Skip if not in allowed types
            if allowed_types and entity_type not in allowed_types:
                continue
            
            print(f"Extracting {entity_type}...", end=' ')
            
            entities = None
            tries = 0
            
            while entities is None:
                try:
                    tries += 1
                    
                    fewshot_example = self.entity_config.get_fewshot_examples_text(entity_type)
                    question = schema.format(labels_text, entity_type, text, fewshot_example)
                    
                    entities = self.ask(question)
                except Exception as e:
                    if tries >= self.config.get('max_retries', 3):
                        entities = ""
                        print('Failed after retries!')
                    else:
                        print(f'Failed attempt {tries}: {e}')
            
            # Parse result
            print(entities)
            entities_list = entities.split("___")
            entities_dict[entity_type] = entities_list
            
        return entities_dict
    
    def extract_entities_advanced(self, text: str) -> Dict[str, List[tuple]]:
        """
        Extract entities with position information using advanced LLM method.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary mapping entity types to lists of (start, end, type, text) tuples
        """
        schema = """
        Given the following definition of label: {}

        Based on the provided definition of label, identify named entities in the following passage:

        {}

        Question: Redact all the entities with the given type of entity in the passage above? Remember that the passage may contains no entity.  
        Answer the passage after replacing all the entities with the term "[redacted]". Must have the square brackets. Do not add any spare information.
        """
        
        entities_dict = {}
        labels_text = self.entity_config.get_entity_definitions_text()
        
        # Iterate through all entity types
        for line in labels_text.split('\n'):
            if not line.strip():
                continue
                
            entity_type = line.split()[0]
            print(f"Extracting {entity_type}...")
            
            entities = None
            tries = 0
            
            while entities is None:
                try:
                    tries += 1
                    question = schema.format(line, text)
                    entities = self.ask(question)
                except Exception as e:
                    if tries >= self.config.get('max_retries', 3):
                        entities = ""
                        print('Failed after retries!')
                    else:
                        print(f'Failed attempt {tries}: {e}')
            
            # Parse result
            print(entities)
            entities = entities.strip()
            entities = self._remove_endline(entities)
            
            # Save to temp file for processing
            with open("temp_redacted.txt", "w", encoding="utf-8") as f:
                f.write(entities)
            
            entities_dict[entity_type] = self._process_advanced(entities, text)
            
        return entities_dict
    
    def _remove_endline(self, text: str) -> str:
        """Remove unnecessary endlines from text."""
        new_text = ''
        for line in text.split('\n'):
            new_text += line.strip() + '\n'
        return new_text
    
    def _process_advanced(self, redacted: str, original: str) -> List[tuple]:
        """
        Process redacted text to find entity positions in original text.
        
        Args:
            redacted: Text with entities replaced by [redacted]
            original: Original text
            
        Returns:
            List of (start, end) tuples for entity positions
        """
        positions = []
        original_index = 0
        redacted_index = 0
        redacted_marker = "[redacted]"
        
        while redacted_index < len(redacted):
            if redacted[redacted_index:redacted_index + len(redacted_marker)] == redacted_marker:
                # Start position in the original text
                start = original_index
                
                # Move the redacted index past the marker
                redacted_index += len(redacted_marker)
                
                # Find the length of the replaced entity in the original text
                next_redacted_index = redacted_index
                while (next_redacted_index < len(redacted) and 
                       redacted[next_redacted_index:next_redacted_index + len(redacted_marker)] != redacted_marker):
                    next_redacted_index += 1
                
                len_overlap = next_redacted_index - redacted_index - 1
                
                # Find matching position in original text
                while original_index < len(original) and (
                    redacted[redacted_index:].startswith(original[original_index:min(len(original), original_index + len_overlap)]) is False
                ):
                    original_index += 1
                
                # End position in the original text
                end = original_index
                print(original[start:end])
                positions.append((start, end))
            else:
                # Move both indices if characters match
                if original_index < len(original) and original[original_index] == redacted[redacted_index]:
                    original_index += 1
                redacted_index += 1
        
        return positions
    
    def extract_by_sentences(self, text: str) -> Dict[str, List[tuple]]:
        """
        Extract entities sentence by sentence.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary mapping entity types to lists of (start, end, type, text) tuples
        """
        schema = """
        Given the following definition of labels: {}

        Based on the provided definition of labels, identify named entities in the following sentence:

        {}

        Question: List all the entities in the sentence above? Remember that the sentence may contains no entity.  
        Answer multiple lines, each line is an entity and it's label, separated by "___", e.g. Tiền Giang___LOC. 
        Do not add any spare information. If there isn't any entity in the sentence. Answer "no entity".
        """
        
        pre_char = 0
        entities_dict = {}
        labels_text = self.entity_config.get_entity_definitions_text()
        
        # Initialize entity types
        for line in labels_text.split('\n'):
            if line.strip():
                entity_type = line.split()[0]
                entities_dict[entity_type] = []
        
        # Process each sentence
        for sentence in text.split('\n'):
            if not sentence.strip():
                pre_char += 1
                continue
            
            entities = None
            tries = 0
            
            while entities is None:
                try:
                    tries += 1
                    question = schema.format(labels_text, sentence)
                    entities = self.ask(question)
                except Exception as e:
                    if tries >= self.config.get('max_retries', 3):
                        entities = "no entity"
                        print('Failed after retries!')
                    else:
                        print(f'Failed attempt {tries}: {e}')
            
            print(f'\t{entities}')
            entities = entities.strip()
            
            # Parse results
            for line in entities.split('\n'):
                if "___" not in line:
                    print(f'\tSKIP: {line}')
                    continue
                
                parts = line.split('___')
                if len(parts) != 2:
                    print(f'\tSKIP: {line}')
                    continue
                
                entity_text, entity_type = parts[0].strip(), parts[1].strip()
                
                if entity_type not in entities_dict:
                    print(f'\tSKIP: {line}')
                    continue
                
                # Find matches in sentence
                try:
                    all_matches = [m.start() for m in re.finditer(re.escape(entity_text.lower()), sentence.lower())]
                    if len(all_matches) == 0:
                        print(f'\tError: {entity_text}___{entity_type} not found in {sentence}')
                    for match in all_matches:
                        entities_dict[entity_type].append((
                            pre_char + match, 
                            pre_char + match + len(entity_text), 
                            entity_type, 
                            entity_text
                        ))
                except Exception as e:
                    print(f'\tError processing {entity_text}: {e}')
            
            pre_char += len(sentence) + 1
        
        return entities_dict
