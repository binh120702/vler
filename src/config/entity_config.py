"""
Entity configuration for Vietnamese legal document processing.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class EntityConfig:
    """Configuration for entity types and their definitions."""
    
    # Entity type definitions
    entity_types: Dict[str, str] = None
    
    # Few-shot examples for each entity type
    fewshot_examples: Dict[str, str] = None
    
    # Which entity types to extract (empty means all)
    allowed_types: List[str] = None
    
    def __post_init__(self):
        if self.entity_types is None:
            self.entity_types = {
                "PER": "Tên người, chỉ người, KHÔNG bao gồm những tên riêng chỉ nơi chốn hay tổ chức. Ví dụ, 'ông Nguyễn Văn A', 'bà Nguyễn Thị X', ...",
                "ORG": "Tổ chức. Ví dụ, 'Ủy ban nhân dân huyện X', 'Công ty Y', 'Văn phòng Luật sư Z', ...",
                "LOC": "Địa chỉ, vị trí. Nếu gồm nhiều cấp (xã, huyện, tỉnh, ...) thì chỉ thể hiện một thực thể lớn nhất là toàn bộ các cấp đó. Ví dụ, 'Tỉnh Bình Phước', 'Thành Phố Hồ Chí Minh', 'ấp B, xã C, huyện D, tỉnh E',...",
                "DATE": "Thời gian, ngày tháng năm. Ví dụ, 'ngày 08 tháng 3 năm 2024', 'ngày 1/1/2024', 'năm 2010', ...",
                "PETITIONER": "Tên nguyên đơn, bị đơn, ... Ví dụ, 'nguyên đơn Nguyễn Văn A', 'người đệ đơn X', 'ông Phan Văn Y', 'bà Nguyễn Thị X',...",
                "RESPONDENT": "Tên nguyên cáom bị cáo, ... Ví dụ, 'bị đơn Nguyễn Văn A', 'bị cáo Nguyễn Văn X', 'ông Phan Văn Y', 'bà Nguyễn Thị X',...",
                "COURT": "Toà án. Ví dụ, 'TÒA ÁN NHÂN DÂN TỈNH X', 'Toà án nhân dân huyện X, tỉnh Y', ...",
                "STATUTE": "Bộ luật hay nghị quyết. Ví dụ, 'Bộ luật dân sự', 'Nghị quyết số 123 ngày 30/12/2016 về ...', 'Luật Thi hành án dân sự', ...",
                "PROVISION": "Chỉ bao gồm các điều, khoản của một bộ luật. Ví dụ 'Điều 166', 'khoản 2 Điều 308', ... KHÔNG ĐƯỢC LÀ các quyết định hay bản án, vụ án, số hiệu. Ví dụ Bản án về..., vụ án thụ lý số ...",
                "DOCID": "Số hiệu của văn bản, như số hiệu bản án. Ví dụ 461/2023/DS-PT",
                "AMT": "Số lượng cụ thể của một thứ gì đó. Ví dụ, 78,6 trong 78,6 m2, hay 200.000.000 trong 200.000.000 đồng, 500 triệu, ..."
            }
        
        if self.fewshot_examples is None:
            self.fewshot_examples = {
                "AMT": """Example 1: Ghi nhận sự tự nguyện của nguyên đơn trả lại giá trị căn nhà cho bà Nguyễn Thị S số tiền là 172.174.670 đồng ngay sau khi bản án có hiệu lực pháp luật. 
                Output 1: 172.174.670
                Example 2: Ông Nguyễn Văn T tự nguyện hoàn trả giá trị căn nhà trên phần đất 78,6m2 và hỗ trợ chi phí di dời cho bà S tổng số tiền là 200.000.000 đồng (hai trăm triệu đồng).
                Output 2: 78,6___200.000.000"""
            }
        
        if self.allowed_types is None:
            self.allowed_types = []
    
    def get_entity_definitions_text(self) -> str:
        """Get formatted entity definitions for LLM prompts."""
        lines = []
        for entity_type, definition in self.entity_types.items():
            lines.append(f"{entity_type}\t{definition}")
        return "\n".join(lines)
    
    def get_fewshot_examples_text(self, entity_type: str) -> str:
        """Get few-shot examples for a specific entity type."""
        return self.fewshot_examples.get(entity_type, "")
