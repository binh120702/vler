"""
Pipeline configuration for the entire processing workflow.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from .entity_config import EntityConfig
from .rule_config import RuleConfig


@dataclass
class PipelineConfig:
    """Configuration for the entire processing pipeline."""
    
    # Component configurations
    entity_config: EntityConfig = None
    rule_config: RuleConfig = None
    
    # LLM settings
    llm_model: str = "gpt-4o-mini"
    llm_api_key: Optional[str] = None
    
    # Processing settings
    batch_size: int = 1
    max_retries: int = 3
    enable_filtering: bool = True
    enable_relationship_extraction: bool = True
    extraction_level: str = "token"  # "token" or "character"
    
    # Output settings
    output_format: str = "json"  # json, jsonl, conll
    save_intermediate_results: bool = False
    
    def __post_init__(self):
        if self.entity_config is None:
            self.entity_config = EntityConfig()
        
        if self.rule_config is None:
            self.rule_config = RuleConfig()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            'llm_model': self.llm_model,
            'batch_size': self.batch_size,
            'max_retries': self.max_retries,
            'enable_filtering': self.enable_filtering,
            'enable_relationship_extraction': self.enable_relationship_extraction,
            'extraction_level': self.extraction_level,
            'output_format': self.output_format,
            'save_intermediate_results': self.save_intermediate_results,
            'entity_types': self.entity_config.entity_types,
            'relationships': self.rule_config.relationships,
            'rule_parameters': self.rule_config.rule_parameters
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'PipelineConfig':
        """Create configuration from dictionary."""
        entity_config = EntityConfig()
        rule_config = RuleConfig()
        
        if 'entity_types' in config_dict:
            entity_config.entity_types = config_dict['entity_types']
        if 'relationships' in config_dict:
            rule_config.relationships = config_dict['relationships']
        if 'rule_parameters' in config_dict:
            rule_config.rule_parameters = config_dict['rule_parameters']
        
        return cls(
            entity_config=entity_config,
            rule_config=rule_config,
            llm_model=config_dict.get('llm_model', 'gpt-4o-mini'),
            batch_size=config_dict.get('batch_size', 1),
            max_retries=config_dict.get('max_retries', 3),
            enable_filtering=config_dict.get('enable_filtering', True),
            enable_relationship_extraction=config_dict.get('enable_relationship_extraction', True),
            extraction_level=config_dict.get('extraction_level', 'token'),
            output_format=config_dict.get('output_format', 'json'),
            save_intermediate_results=config_dict.get('save_intermediate_results', False)
        )
