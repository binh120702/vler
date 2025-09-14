"""
Command-line interface for the Vietnamese Legal Entity Recognition system.
"""

import argparse
import os
import json
from src.pipeline import VietnameseLegalNERPipeline
from src.config import PipelineConfig, EntityConfig, RuleConfig


def main():
    parser = argparse.ArgumentParser(
        description="Vietnamese Legal Entity Recognition and Relation Extraction System"
    )
    
    # Input/Output arguments
    parser.add_argument("--input", "-i", required=True, help="Input file or directory")
    parser.add_argument("--output", "-o", required=True, help="Output file or directory")
    parser.add_argument("--mode", "-m", choices=["file", "directory"], default="file",
                       help="Processing mode: file or directory")
    
    # Configuration arguments
    parser.add_argument("--config", "-c", help="Configuration file path")
    parser.add_argument("--model", default="gpt-4o-mini", help="LLM model to use")
    parser.add_argument("--entity-types", nargs="+", help="Entity types to extract")
    parser.add_argument("--disable-filtering", action="store_true", 
                       help="Disable entity filtering")
    parser.add_argument("--disable-relationships", action="store_true",
                       help="Disable relationship extraction")
    
    # Processing arguments
    parser.add_argument("--batch-size", type=int, default=1, help="Batch size for processing")
    parser.add_argument("--max-retries", type=int, default=3, help="Maximum retries for LLM calls")
    
    args = parser.parse_args()
    
    # Load configuration
    if args.config and os.path.exists(args.config):
        config_dict = json.load(open(args.config, 'r', encoding='utf-8'))
        config = PipelineConfig.from_dict(config_dict)
    else:
        # Create configuration from arguments
        entity_config = EntityConfig()
        if args.entity_types:
            entity_config.allowed_types = args.entity_types
        
        config = PipelineConfig(
            entity_config=entity_config,
            llm_model=args.model,
            batch_size=args.batch_size,
            max_retries=args.max_retries,
            enable_filtering=not args.disable_filtering,
            enable_relationship_extraction=not args.disable_relationships
        )
    
    # Initialize pipeline
    pipeline = VietnameseLegalNERPipeline(config)
    
    # Process based on mode
    if args.mode == "file":
        if not os.path.exists(args.input):
            print(f"Error: Input file {args.input} does not exist")
            return
        
        pipeline.process_file(args.input, args.output)
        print(f"Processed {args.input} and saved to {args.output}")
    
    elif args.mode == "directory":
        if not os.path.exists(args.input):
            print(f"Error: Input directory {args.input} does not exist")
            return
        
        pipeline.process_directory(args.input, args.output)
        print(f"Processed directory {args.input} and saved to {args.output}")


if __name__ == "__main__":
    main()
