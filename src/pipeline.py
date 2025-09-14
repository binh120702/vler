"""
Main pipeline orchestrator for the Vietnamese Legal Entity Recognition system.
"""

import os
import uuid
from typing import Dict, List, Any, Optional
from tqdm import tqdm

from .config import PipelineConfig, EntityConfig, RuleConfig
from .extractors import LLMExtractor
from .filters import EntityFilter
from .rules import RuleEngine
from .utils import DataUtils, TextUtils
from .tokenizer import VietnameseTokenizer


class VietnameseLegalNERPipeline:
    """Main pipeline for Vietnamese Legal Entity Recognition and Relation Extraction."""
    
    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        
        # Initialize components
        self.entity_extractor = LLMExtractor(
            model=self.config.llm_model,
            entity_config=self.config.entity_config
        )
        
        self.entity_filter = EntityFilter()
        self.rule_engine = RuleEngine(self.config.rule_config)
        self.tokenizer = VietnameseTokenizer()
        
        # Set API key if provided
        if self.config.llm_api_key:
            os.environ['OPENAI_KEY'] = self.config.llm_api_key
    
    def process_single_document(self, text: str, document_name: str = None) -> Dict[str, Any]:
        """
        Process a single document through the entire pipeline.
        
        Args:
            text: Input text
            document_name: Optional document name
            
        Returns:
            Processed document with entities and relationships
        """
        result = {
            'text': text,
            'name': document_name or 'unknown',
            'entities': [],
            'relationships': []
        }
        
        # Step 1: Extract entities
        print(f"Extracting entities from {document_name or 'document'}...")
        entities = self.entity_extractor.extract_entities(
            text, 
            allowed_types=self.config.entity_config.allowed_types or None
        )
        
        # Convert to JSONL format
        jsonl_result = self.entity_extractor.convert_to_jsonl_format(entities, text)
        character_entities = jsonl_result['label']
        
        # Step 2: Apply filtering if enabled
        if self.config.enable_filtering:
            print("Applying entity filters...")
            filtered_doc = self.entity_filter.filter_entities(jsonl_result)
            character_entities = filtered_doc['label']
        
        # Step 3: Assign unique IDs to entities and convert format
        entities_with_ids = self._assign_entity_ids(character_entities, text)
        
        if self.config.extraction_level == "token":
            print("Converting to token-level format...")
            result['sentences'] = self.tokenizer.convert_to_token_format(text, character_entities)
            # Add UUIDs to token-level entities
            result['sentences'] = self._add_uuids_to_token_entities(result['sentences'])
            result['extraction_level'] = 'token'
        else:
            print("Using character-level format...")
            result['entities'] = entities_with_ids
            result['extraction_level'] = 'character'
        
        # Step 4: Extract relationships if enabled
        if self.config.enable_relationship_extraction:
            print("Extracting relationships...")
            if self.config.extraction_level == "token":
                # Use token-level sentences directly
                relationships = self.rule_engine.extract_relationships(result['sentences'])
            else:
                # Convert to sentence-based format for relationship extraction
                sentences = self._convert_to_sentence_format(text, character_entities)
                relationships = self.rule_engine.extract_relationships(sentences)
            result['relationships'] = relationships
        
        return result
    
    def process_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process multiple documents through the pipeline.
        
        Args:
            documents: List of documents with 'text' and optional 'name' keys
            
        Returns:
            List of processed documents
        """
        results = []
        
        for doc in tqdm(documents, desc="Processing documents"):
            result = self.process_single_document(
                doc['text'], 
                doc.get('name', 'unknown')
            )
            results.append(result)
        
        return results
    
    def process_directory(self, input_directory: str, output_directory: str) -> None:
        """
        Process all documents in a directory.
        
        Args:
            input_directory: Directory containing input files
            output_directory: Directory to save processed files
        """
        # Load documents
        documents, file_names = DataUtils.load_directory_files(input_directory)
        
        # Process documents
        results = self.process_documents(documents)
        
        # Save results
        DataUtils.save_directory_files(results, file_names, output_directory)
        
        print(f"Processed {len(results)} documents and saved to {output_directory}")
    
    def process_file(self, input_file: str, output_file: str) -> None:
        """
        Process a single file.
        
        Args:
            input_file: Path to input file
            output_file: Path to output file
        """
        # Load document
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        document_name = os.path.basename(input_file)
        
        # Process document
        result = self.process_single_document(text, document_name)
        
        # Save result
        DataUtils.save_json_file(result, output_file)
        
        print(f"Processed {document_name} and saved to {output_file}")
    
    def _convert_to_sentence_format(self, text: str, entities: List[List[int]]) -> List[Dict[str, Any]]:
        """
        Convert document to sentence-based format for relationship extraction.
        
        Args:
            text: Original text
            entities: List of entities with [start, end, type] format
            
        Returns:
            List of sentences with entities
        """
        sentences = TextUtils.extract_sentences(text)
        sentence_data = []
        
        char_offset = 0
        
        for sentence_text in sentences:
            sentence_start = char_offset
            sentence_end = char_offset + len(sentence_text)
            
            # Find entities in this sentence
            sentence_entities = []
            for entity in entities:
                entity_start, entity_end, entity_type = entity
                
                # Check if entity is in this sentence
                if (entity_start >= sentence_start and entity_end <= sentence_end):
                    # Adjust entity positions relative to sentence
                    relative_start = entity_start - sentence_start
                    relative_end = entity_end - sentence_start
                    
                    sentence_entities.append({
                        'start': relative_start,
                        'end': relative_end,
                        'type': entity_type,
                        'text': sentence_text[relative_start:relative_end],
                        'preview': sentence_text[max(0, relative_start-10):relative_end+10]
                    })
            
            sentence_data.append({
                'tokens': TextUtils.tokenize_text(sentence_text),
                'entities': sentence_entities
            })
            
            char_offset = sentence_end + 1  # +1 for sentence delimiter
        
        return sentence_data
    
    def _assign_entity_ids(self, character_entities: List[List[int]], text: str) -> List[Dict[str, Any]]:
        """
        Assign unique UUIDs to entities and convert to enhanced format.
        
        Args:
            character_entities: List of entities with [start, end, type] format
            text: Original text
            
        Returns:
            List of entities with unique UUIDs and additional information
        """
        entities_with_ids = []
        for entity in character_entities:
            start, end, entity_type = entity
            entity_text = text[start:end]
            
            entity_info = {
                'uid': str(uuid.uuid4()),  # Universal unique identifier
                'start': start,
                'end': end,
                'type': entity_type,
                'text': entity_text
            }
            entities_with_ids.append(entity_info)
        
        return entities_with_ids
    
    def _add_uuids_to_token_entities(self, sentences: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Add UUIDs to token-level entities by matching them with character-level entities.
        
        Args:
            sentences: List of sentences with token-level entities
            
        Returns:
            Sentences with UUIDs added to token-level entities
        """
        
        # Add UUIDs to token-level entities
        for sentence in sentences:
            for entity in sentence.get('entities', []):
                entity['uid'] = str(uuid.uuid4())
        
        return sentences
    
    def get_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about processed results."""
        return DataUtils.get_statistics(results)
    
    def add_custom_relationship(self, src: str, dest: str, name: str) -> None:
        """Add a custom relationship definition."""
        self.rule_engine.add_relationship_definition(src, dest, name)
    
    def remove_relationship(self, src: str, dest: str) -> None:
        """Remove a relationship definition."""
        self.rule_engine.remove_relationship_definition(src, dest)
    
    def update_entity_config(self, entity_config: EntityConfig) -> None:
        """Update entity configuration."""
        self.config.entity_config = entity_config
        self.entity_extractor.entity_config = entity_config
    
    def update_rule_config(self, rule_config: RuleConfig) -> None:
        """Update rule configuration."""
        self.config.rule_config = rule_config
        self.rule_engine.rule_config = rule_config
    
    def save_config(self, file_path: str) -> None:
        """Save current configuration to file."""
        DataUtils.save_json_file(self.config.to_dict(), file_path)
    
    def load_config(self, file_path: str) -> None:
        """Load configuration from file."""
        config_dict = DataUtils.load_json_file(file_path)
        self.config = PipelineConfig.from_dict(config_dict)
        
        # Update components with new config
        self.entity_extractor.entity_config = self.config.entity_config
        self.rule_engine.rule_config = self.config.rule_config
