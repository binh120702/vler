"""
Data utility functions for the Vietnamese Legal Entity Recognition system.
"""

import os
import json
from typing import Dict, List, Any, Optional
from tqdm import tqdm


class DataUtils:
    """Utility class for data operations."""
    
    @staticmethod
    def load_json_file(file_path: str) -> Dict[str, Any]:
        """Load a JSON file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def save_json_file(data: Dict[str, Any], file_path: str) -> None:
        """Save data to a JSON file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def load_jsonl_file(file_path: str) -> List[Dict[str, Any]]:
        """Load a JSONL file."""
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        return data
    
    @staticmethod
    def save_jsonl_file(data: List[Dict[str, Any]], file_path: str) -> None:
        """Save data to a JSONL file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    @staticmethod
    def load_directory_files(directory_path: str, file_extension: str = '.txt') -> List[Dict[str, Any]]:
        """Load all files from a directory."""
        data = []
        file_names = []
        
        for file_name in sorted(os.listdir(directory_path)):
            if file_name.endswith(file_extension):
                file_path = os.path.join(directory_path, file_name)
                try:
                    if file_extension == '.json':
                        item = DataUtils.load_json_file(file_path)
                    else:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            item = {'text': f.read(), 'name': file_name}
                    item['name'] = file_name
                    data.append(item)
                    file_names.append(file_name)
                except Exception as e:
                    print(f"Error loading {file_name}: {e}")
        
        return data, file_names
    
    @staticmethod
    def save_directory_files(data: List[Dict[str, Any]], file_names: List[str], 
                           output_directory: str, file_extension: str = '.json') -> None:
        """Save data to files in a directory."""
        if not os.path.exists(output_directory):
            os.makedirs(output_directory)
        
        for item, file_name in zip(data, file_names):
            if file_extension == '.json':
                output_path = os.path.join(output_directory, file_name)
                DataUtils.save_json_file(item, output_path)
            else:
                output_path = os.path.join(output_directory, file_name)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(item.get('text', ''))
    
    @staticmethod
    def count_entities(data: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count entities by type."""
        entity_count = {}
        for doc in data:
            for entity in doc.get('label', []):
                entity_type = entity[2]
                entity_count[entity_type] = entity_count.get(entity_type, 0) + 1
        return entity_count
    
    @staticmethod
    def count_entities_by_sentences(data: List[List[Dict[str, Any]]]) -> Dict[str, int]:
        """Count entities by type in sentence-based data."""
        entity_count = {}
        for doc in data:
            for sentence in doc:
                for entity in sentence.get('entities', []):
                    entity_type = entity['type']
                    entity_count[entity_type] = entity_count.get(entity_type, 0) + 1
        return entity_count
    
    @staticmethod
    def get_statistics(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get basic statistics about the dataset."""
        total_docs = len(data)
        total_entities = sum(len(doc.get('label', [])) for doc in data)
        total_text_length = sum(len(doc.get('text', '')) for doc in data)
        
        entity_counts = DataUtils.count_entities(data)
        
        return {
            'total_documents': total_docs,
            'total_entities': total_entities,
            'total_text_length': total_text_length,
            'average_entities_per_doc': total_entities / total_docs if total_docs > 0 else 0,
            'average_text_length': total_text_length / total_docs if total_docs > 0 else 0,
            'entity_counts': entity_counts
        }
    
    @staticmethod
    def filter_by_entity_type(data: List[Dict[str, Any]], entity_types: List[str]) -> List[Dict[str, Any]]:
        """Filter documents that contain specific entity types."""
        filtered_data = []
        for doc in data:
            doc_entity_types = {entity[2] for entity in doc.get('label', [])}
            if any(entity_type in doc_entity_types for entity_type in entity_types):
                filtered_data.append(doc)
        return filtered_data
    
    @staticmethod
    def split_data(data: List[Dict[str, Any]], train_ratio: float = 0.8, 
                   val_ratio: float = 0.1) -> tuple:
        """Split data into train, validation, and test sets."""
        total_size = len(data)
        train_size = int(total_size * train_ratio)
        val_size = int(total_size * val_ratio)
        
        train_data = data[:train_size]
        val_data = data[train_size:train_size + val_size]
        test_data = data[train_size + val_size:]
        
        return train_data, val_data, test_data
