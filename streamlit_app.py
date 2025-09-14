"""
Streamlit UI for Vietnamese Legal NER Pipeline
"""

import streamlit as st
import streamlit.components.v1 as components
from annotated_text import annotated_text
from streamlit_agraph import agraph, Node, Edge, Config
import json
import os
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import networkx as nx
from typing import Dict, List, Any
import uuid

# Add src to path
sys.path.append('src')

# Import pipeline components
from src.pipeline import VietnameseLegalNERPipeline
from src.config import PipelineConfig, EntityConfig, RuleConfig

# Page configuration
st.set_page_config(
    page_title="Vietnamese Legal NER",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .entity-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .relationship-card {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #ffc107;
    }
    .metric-card {
        background-color: #d1ecf1;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'api_key_set' not in st.session_state:
        st.session_state.api_key_set = False
    if 'pipeline' not in st.session_state:
        st.session_state.pipeline = None
    if 'results' not in st.session_state:
        st.session_state.results = None
    if 'processing_done' not in st.session_state:
        st.session_state.processing_done = False

def setup_pipeline(api_key: str) -> VietnameseLegalNERPipeline:
    """Setup the pipeline with API key."""
    os.environ['OPENAI_KEY'] = api_key
    
    # Create pipeline configuration
    config = PipelineConfig(
        llm_model="gpt-4o-mini",
        enable_filtering=True,
        enable_relationship_extraction=True,
        extraction_level="token"  # Default to token level
    )
    
    return VietnameseLegalNERPipeline(config)

def visualize_entities_network_agraph(entities: List[Dict], relationships: List[Dict]) -> None:
    """Create a network visualization using streamlit-agraph with edge labels."""
    
    # Entity type colors
    entity_colors = {
        'PER': '#FF6B6B',      # Red for persons
        'ORG': '#4ECDC4',      # Teal for organizations
        'LOC': '#45B7D1',      # Blue for locations
        'DATE': '#96CEB4',     # Green for dates
        'DOCID': '#FFEAA7',    # Yellow for document IDs
        'LAW': '#DDA0DD',      # Purple for legal references
        'MONEY': '#98D8C8',    # Light green for money
        'COURT': '#FFB347',    # Orange for courts
        'STATUTE': '#C7CEEA', # Light blue for statutes
        'AMT': '#F7DC6F',     # Gold for amounts
        'OTHER': '#F7DC6F'     # Default color
    }
    
    # Create nodes
    nodes = []
    for entity in entities:
        entity_type = entity.get('type', 'OTHER')
        color = entity_colors.get(entity_type, '#F7DC6F')
        entity_text = entity.get('preview', '')
        
        # Truncate long entity names for better display
        display_text = entity_text[:40] + "..." if len(entity_text) > 20 else entity_text
        
        nodes.append(Node(
            id=entity['uid'],
            label=f"{display_text}\n({entity_type})",
            size=25,
            color=color,
            font={"color": "black", "size": 12}
        ))
    
    # Create edges with labels
    edges = []
    for rel in relationships:
        source_uid = rel['source'].get('uid')
        target_uid = rel['target'].get('uid')
        relationship_type = rel['relationship']
        
        if source_uid and target_uid:
            edges.append(Edge(
                source=source_uid,
                target=target_uid,
                label=relationship_type,
                type="CURVE_SMOOTH",
                color="#888888",
                width=2,
                font={"color": "#333333", "size": 10}
            ))
    
    # Configuration
    config = Config(
        width=800,
        height=600,
        directed=True,
        nodeHighlightBehavior=True,
        highlightColor="#F7A7A6",
        collapsible=True,
        node={'labelProperty': 'label'},
        link={'labelProperty': 'label', 'renderLabel': True},
        physics={
            "enabled": True,
            "stabilization": {"iterations": 100},
            "barnesHut": {
                "gravitationalConstant": -2000,
                "centralGravity": 0.3,
                "springLength": 95,
                "springConstant": 0.04,
                "damping": 0.09,
                "avoidOverlap": 0.1
            }
        }
    )
    
    # Render the graph
    agraph(nodes=nodes, edges=edges, config=config)

def create_entity_type_chart(entities: List[Dict]) -> go.Figure:
    """Create a pie chart of entity types."""
    entity_counts = {}
    for entity in entities:
        entity_type = entity.get('type', 'OTHER')
        entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
    
    fig = px.pie(
        values=list(entity_counts.values()),
        names=list(entity_counts.keys()),
        title="Entity Type Distribution",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def get_entity_colors(entity_type: str):
    # Entity type colors
    entity_colors = {
        'PER': '#FF6B6B',      # Red for persons
        'ORG': '#4ECDC4',      # Teal for organizations
        'LOC': '#45B7D1',      # Blue for locations
        'DATE': '#96CEB4',     # Green for dates
        'DOCID': '#FFEAA7',    # Yellow for document IDs
        'LAW': '#DDA0DD',      # Purple for legal references
        'MONEY': '#98D8C8',    # Light green for money
        'COURT': '#FFB347',    # Orange for courts
        'STATUTE': '#C7CEEA', # Light blue for statutes
        'AMT': '#F7DC6F',     # Gold for amounts
        'OTHER': '#F7DC6F'     # Default color
    }
    if entity_type in entity_colors:
        return entity_colors[entity_type]
    else:
        return entity_colors['OTHER']

def create_annotated_text(sentences: List[Dict]) -> None:
    """Create annotated text using st-annotated-text component."""
    
    # Sort entities by start position
    for sentence in sentences:
        sentence['entities'] = sorted(sentence['entities'], key=lambda x: x['start'])
    
    all_tokens = []
    for sentence in sentences:
        sentence_tokens = []
        current_entity_pos = 0
        token_pos = 0
        while token_pos < len(sentence['tokens']):
            while current_entity_pos < len(sentence['entities']) and sentence['entities'][current_entity_pos]['start'] < token_pos:
                current_entity_pos += 1
            if current_entity_pos < len(sentence['entities']) and sentence['entities'][current_entity_pos]['start'] == token_pos:
                sentence_tokens.append((sentence['entities'][current_entity_pos]['preview'], sentence['entities'][current_entity_pos]['type'], get_entity_colors(sentence['entities'][current_entity_pos]['type'])))
                token_pos = sentence['entities'][current_entity_pos]['end']
                current_entity_pos += 1
            else:
                sentence_tokens.append((sentence['tokens'][token_pos]))
                token_pos += 1
            sentence_tokens.append(' ')
        sentence_tokens.append('\n\n\n')
        all_tokens.extend(sentence_tokens)
    annotated_text(*all_tokens)

def main():
    """Main Streamlit application."""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">⚖️ Vietnamese Legal NER Pipeline</h1>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Enter your OpenAI API key to use the pipeline"
        )
        
        if api_key and not st.session_state.api_key_set:
            try:
                st.session_state.pipeline = setup_pipeline(api_key)
                st.session_state.api_key_set = True
                st.success("✅ API Key set successfully!")
            except Exception as e:
                st.error(f"❌ Error setting up pipeline: {str(e)}")
        
    
    # Main content area
    if not st.session_state.api_key_set:
        st.warning("⚠️ Please enter your OpenAI API key in the sidebar to continue.")
        st.info("""
        **How to use:**
        1. Enter your OpenAI API key in the sidebar
        2. Paste Vietnamese legal text in the text area below
        3. Click "Extract Entities" to process the text
        4. View the results in the visualization tabs
        """)
        
        # Sample text for testing
        st.subheader("📝 Sample Text")
        sample_text = """
        Bản án về tranh chấp đòi quyền sử dụng đất số 461/2023/DS-PT
        TÒA ÁN NHÂN DÂN TỈNH TIỀN GIANG
        BẢN ÁN 461/2023/DS-PT NGÀY 25/08/2023 VỀ TRANH CHẤP ĐÒI QUYỀN SỬ DỤNG ĐẤT
        
        Ngày 25 tháng 8 năm 2023, tại trụ sở Tòa án nhân dân tỉnh Tiền Giang xét xử phúc thẩm công khai vụ án thụ lý số 85/2023/TLPT-DS ngày 08 tháng 3 năm 2023 về việc tranh chấp "Đòi quyền sử dụng đất".
        
        Do Bản án dân sự sơ thẩm số 07/2023/DS-ST ngày 11 tháng 01 năm 2023 của Toà án nhân dân huyện C, tỉnh Tiền Giang bị kháng cáo.
        
        Theo Quyết định đưa vụ án ra xét xử phúc thẩm số 495/2023/QĐ-PT ngày 23 tháng 3 năm 2023, giữa các đương sự:
        - Nguyên đơn: Ông Nguyễn Văn T, sinh năm 1955 (có mặt);
        Địa chỉ: Ấp B, xã T, huyện C, tỉnh Tiền Giang.
        Người đại diện theo ủy quyền: Ông Bùi Quang N, sinh năm 1956 (có mặt); 
        Địa chỉ: Tổ H, khu B, thị trấn C, huyện C, tỉnh Tiền Giang.
        - Bị đơn: Bà Nguyễn Thị S, sinh năm 1969;
        Địa chỉ: Ấp B, xã T, huyện C, tỉnh Tiền Giang.
        """
        st.text_area("Copy this sample text to test:", value=sample_text, height=200)
        
    else:
        # Text input area
        st.subheader("📝 Input Text")
        input_text = st.text_area(
            "Enter Vietnamese legal text to analyze:",
            height=200,
            placeholder="Paste your Vietnamese legal text here..."
        )
        
        # Process button
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button("🚀 Extract Entities", type="primary"):
                if input_text.strip():
                    with st.spinner("Processing text..."):
                        try:
                            st.session_state.results = st.session_state.pipeline.process_single_document(
                                input_text, "streamlit_input"
                            )
                            st.session_state.processing_done = True
                            st.success("✅ Processing completed!")
                        except Exception as e:
                            st.error(f"❌ Error processing text: {str(e)}")
                else:
                    st.warning("⚠️ Please enter some text to process.")
        
        with col2:
            if st.button("🔄 Clear Results"):
                st.session_state.results = None
                st.session_state.processing_done = False
                st.rerun()
        
        # Results section
        if st.session_state.processing_done and st.session_state.results:
            results = st.session_state.results
            
            # Metrics
            st.subheader("📊 Processing Results")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if results['extraction_level'] == 'token':
                    entity_count = sum(len(sentence.get('entities', [])) for sentence in results['sentences'])
                else:
                    entity_count = len(results['entities'])
                st.metric("Entities Found", entity_count)
            
            with col2:
                st.metric("Relationships Found", len(results['relationships']))
            
            with col3:
                st.metric("Text Length", f"{len(results['text'])} chars")
            
            with col4:
                st.metric("Extraction Level", results['extraction_level'].title())
            
            # Tabs for different views
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "📋 Entities", "🔗 Relationships", "🌐 Network", "📊 Statistics", "💾 Export"
            ])
            
            # Get entities for display
            if results['extraction_level'] == 'token':
                all_entities = []
                for sentence in results['sentences']:
                    all_entities.extend(sentence.get('entities', []))
            else:
                all_entities = results['entities']
            
            # Tab 1: Entities
            with tab1:
                st.subheader("📋 Extracted Entities")
                
                # Entity type filter
                entity_types = list(set(entity.get('type', 'OTHER') for entity in all_entities))
                selected_types = st.multiselect(
                    "Filter by entity type:",
                    entity_types,
                    default=entity_types
                )
                
                # Filter entities
                filtered_entities = [e for e in all_entities if e.get('type', 'OTHER') in selected_types]
                
                # Display entities
                for i, entity in enumerate(filtered_entities, 1):
                    entity_preview = entity.get('preview', '')
                    with st.expander(f"{i}. {entity_preview} ({entity.get('type', 'OTHER')})"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Type:** {entity.get('type', 'OTHER')}")
                            st.write(f"**Text:** {entity_preview}")
                            st.write(f"**Position:** {entity['start']}-{entity['end']}")
                        with col2:
                            st.write(f"**UUID:** `{entity.get('uid', 'N/A')}`")
                            st.write(f"**Length:** {len(entity_preview)} characters")
            
            # Tab 2: Relationships
            with tab2:
                st.subheader("🔗 Extracted Relationships")
                
                if results['relationships']:
                    for i, rel in enumerate(results['relationships'], 1):
                        with st.expander(f"{i}. {rel['source']['type']} --{rel['relationship']}--> {rel['target']['type']}"):
                            col1, col2 = st.columns(2)
                            with col1:
                                source_preview = rel['source'].get('preview', '')
                                st.write(f"**Source:** {source_preview} ({rel['source']['type']})")
                                st.write(f"**Source UUID:** `{rel['source'].get('uid', 'N/A')}`")
                            with col2:
                                target_preview = rel['target'].get('preview', '')
                                st.write(f"**Target:** {target_preview} ({rel['target']['type']})")
                                st.write(f"**Target UUID:** `{rel['target'].get('uid', 'N/A')}`")
                            st.write(f"**Relationship:** {rel['relationship']}")
                            st.write(f"**Confidence:** {rel.get('confidence', 1.0)}")
                else:
                    st.info("No relationships found.")
            
            # Tab 3: Network Visualization
            with tab3:
                st.subheader("🌐 Entity-Relationship Network")
                
                if all_entities and results['relationships']:
                    st.markdown("**Interactive Network Graph with Edge Labels**")
                    st.markdown("*Hover over nodes to see details, drag to move, scroll to zoom*")
                    
                    # Use the new agraph visualization
                    visualize_entities_network_agraph(all_entities, results['relationships'])
                else:
                    st.info("Not enough data to create network visualization.")
            
            # Tab 4: Statistics
            with tab4:
                st.subheader("📊 Statistics")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Entity type distribution
                    fig = create_entity_type_chart(all_entities)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Relationship type distribution
                    if results['relationships']:
                        rel_counts = {}
                        for rel in results['relationships']:
                            rel_type = rel['relationship']
                            rel_counts[rel_type] = rel_counts.get(rel_type, 0) + 1
                        
                        fig = px.bar(
                            x=list(rel_counts.keys()),
                            y=list(rel_counts.values()),
                            title="Relationship Type Distribution",
                            labels={'x': 'Relationship Type', 'y': 'Count'}
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No relationships to display.")
            
            # Tab 5: Export
            with tab5:
                st.subheader("💾 Export Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # JSON export
                    json_data = json.dumps(results, ensure_ascii=False, indent=2)
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_data,
                        file_name="ner_results.json",
                        mime="application/json"
                    )
                
                with col2:
                    # CSV export for entities
                    if all_entities:
                        entities_df = pd.DataFrame(all_entities)
                        csv_data = entities_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Entities CSV",
                            data=csv_data,
                            file_name="entities.csv",
                            mime="text/csv"
                        )
                
                # Display highlighted text
                st.subheader("📝 Highlighted Text")
                
                st.markdown("---")
                
                # Create annotated text
                create_annotated_text(results['sentences'])

if __name__ == "__main__":
    main()
