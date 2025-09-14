# Vietnamese legal entity recognition and relation extraction system

A modular system for extracting entities from Vietnamese legal documents using large language models (LLMs), applying filtering rules, and extracting relationships based on configurable rules. Features both programmatic API and interactive Streamlit web interface.

Colab notebook: &nbsp;[<img align="center" src="https://colab.research.google.com/assets/colab-badge.svg" />](https://colab.research.google.com/drive/1mws8_1zCeY9fzXQjoliVS3Fmfff56men?usp=sharing)

## Features

- **Modular architecture**: Clean separation of concerns with configurable components
- **LLM-based entity extraction**: Uses OpenAI GPT models for entity recognition
- **Rule-based filtering**: Comprehensive filtering system to clean and refine entities
- **Configurable relationship extraction**: Flexible rule engine for extracting relationships between entities
- **Multiple processing modes**: Support for single documents, batches, and directory processing
- **Vietnamese legal domain**: Specialized for Vietnamese legal documents
- **Interactive web UI**: Streamlit-based interface for easy exploration and visualization
- **Advanced visualizations**: Network graphs, statistics, and annotated text highlighting

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd vietnamese-legal-ner
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Create a .env file with your OpenAI API key
echo "OPENAI_KEY=your_openai_api_key_here" > .env
```

## Quick start

### 🚀 Streamlit web interface (recommended)

The easiest way to use the system is through the interactive Streamlit web interface:

```bash
# Launch the web interface
streamlit run streamlit_app.py

# Or use the launcher script
python run_ui.py
```

Then open your browser to `http://localhost:8501` and follow these steps:

1. **Enter your OpenAI API key** in the sidebar
2. **Paste Vietnamese legal text** in the text area
3. **Click "Extract Entities and Relations"** to process
4. **Explore results** in the interactive tabs

![Streamlit UI Overview](img/overview.png)

### 📊 Streamlit UI features

#### **Entities tab**
View all extracted entities with their types, positions, and unique IDs.

![Entities Tab](img/entities.png)

#### **Relationships tab** 
Explore relationships between entities with confidence scores.

![Relationships Tab](img/relationships.png)

#### **Network tab**
Interactive network visualization showing entity relationships with edge labels.

![Network Tab](img/network.png)

#### **Statistics tab**
Comprehensive statistics and charts about entity distribution and relationships.

![Statistics Tab](img/statistics.png)

#### **Export tab**
Export results in various formats and view highlighted text with annotations.

![Export Tab](img/export.png)

### 💻 Programmatic usage

Example notebook: [test_new_pipeline.ipynb](test_new_pipeline.ipynb)

```python
from src.pipeline import VietnameseLegalNERPipeline

# Initialize pipeline
pipeline = VietnameseLegalNERPipeline()

# Process a single document
text = "Your Vietnamese legal text here..."
result = pipeline.process_single_document(text, "document_name.txt")

# Access results
entities = result['entities']
relationships = result['relationships']
```

### Command line interface

```bash
# Process a single file
python main.py --input input.txt --output output.json --mode file

# Process a directory
python main.py --input input_directory/ --output output_directory/ --mode directory

# Use custom configuration
python main.py --input input.txt --output output.json --config config.json
```

## Configuration

### Entity types

The system supports the following entity types:

- **PER**: Person names
- **ORG**: Organizations
- **LOC**: Locations
- **DATE**: Dates and times
- **PETITIONER**: Petitioners/appellants
- **RESPONDENT**: Respondents/defendants
- **COURT**: Courts
- **STATUTE**: Laws and regulations
- **PROVISION**: Legal provisions
- **DOCID**: Document identifiers
- **AMT**: Amounts and quantities

### Custom configuration

```python
from src.config import PipelineConfig, EntityConfig, RuleConfig

# Custom entity configuration
entity_config = EntityConfig()
entity_config.allowed_types = ["PER", "ORG", "LOC"]  # Only extract these types

# Custom rule configuration
rule_config = RuleConfig()
rule_config.rule_parameters = {
    'close_distance': 5,
    'money_keywords': ['đồng', 'triệu', 'tỷ']
}

# Pipeline configuration
config = PipelineConfig(
    entity_config=entity_config,
    rule_config=rule_config,
    llm_model="gpt-4o-mini",
    enable_filtering=True,
    enable_relationship_extraction=True
)

pipeline = VietnameseLegalNERPipeline(config)
```

## Architecture

### Core components

1. **Extractors** (`src/extractors/`): Entity extraction using LLMs
2. **Filters** (`src/filters/`): Entity cleaning and filtering
3. **Rules** (`src/rules/`): Relationship extraction rules
4. **Config** (`src/config/`): Configuration management
5. **Utils** (`src/utils/`): Utility functions
6. **Pipeline** (`src/pipeline.py`): Main orchestrator

### Adding custom rules

```python
# Add custom relationship
pipeline.add_custom_relationship("PER", "PER", "is_married_to")

# Remove relationship
pipeline.remove_relationship("PER", "PER")
```

### Custom filters

```python
from src.filters import EntityFilter

class CustomFilter(EntityFilter):
    def custom_filter_rule(self, data):
        # Your custom filtering logic
        pass

# Use custom filter
pipeline.entity_filter = CustomFilter()
```

## Examples

See `examples/example_usage.py` for comprehensive usage examples including:

- Single document processing
- Custom configuration
- Directory processing
- Adding custom rules
- Configuration management

## API reference

### VietnameseLegalNERPipeline

Main pipeline class for processing documents.

#### Methods

- `process_single_document(text, document_name)`: Process a single document
- `process_documents(documents)`: Process multiple documents
- `process_directory(input_dir, output_dir)`: Process all files in a directory
- `add_custom_relationship(src, dest, name)`: Add custom relationship
- `save_config(file_path)`: Save configuration
- `load_config(file_path)`: Load configuration

### Configuration classes

- `PipelineConfig`: Main pipeline configuration
- `EntityConfig`: Entity extraction configuration
- `RuleConfig`: Relationship extraction configuration


