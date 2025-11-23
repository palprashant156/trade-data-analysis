"""
Advanced text parsing utilities for extracting information from 
unstructured Goods Description column
"""

import re
import pandas as pd
from typing import Dict, Optional, Tuple

class GoodsDescriptionParser:
    """
    Parse unstructured goods description text to extract:
    - Model Name & Number
    - Capacity/Specifications
    - Material Type
    - Embedded Quantity
    - Unit Price (USD)
    """
    
    def __init__(self):
        # Compile regex patterns for efficiency
        self.model_pattern = re.compile(
            r'(?:model|model no|model number|model name|model#|item|part|product)[\s:]*([A-Z0-9\-\/]+)',
            re.IGNORECASE
        )
        
        self.capacity_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*(ml|l|ltr|litre|kg|kgs|gram|gm|g|ton|mt|mm|cm|inch|"|\'|watt|w|hp|cc)',
            re.IGNORECASE
        )
        
        self.material_pattern = re.compile(
            r'\b(steel|stainless steel|glass|borosilicate|opalware|plastic|wood|wooden|'
            r'aluminium|aluminum|copper|brass|ceramic|porcelain|melamine)\b',
            re.IGNORECASE
        )
        
        self.quantity_pattern = re.compile(
            r'(?:qty|quantity|pack of|set of|lot of)[\s:]*(\d+)',
            re.IGNORECASE
        )
        
        self.usd_price_pattern = re.compile(
            r'(?:usd|us\$|\$|dollar)[\s:]*(\d+(?:\.\d+)?)',
            re.IGNORECASE
        )
        
        self.capacity_spec_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*(?:x\s*(\d+(?:\.\d+)?))?\s*(mm|cm|inch|")',
            re.IGNORECASE
        )
    
    def extract_model_info(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Extract model name and number"""
        if pd.isna(text):
            return None, None
        
        text = str(text)
        
        # Try to find explicit model mentions
        match = self.model_pattern.search(text)
        if match:
            model_code = match.group(1).strip()
            # Try to split into name and number
            parts = re.split(r'[-\/\s]', model_code, maxsplit=1)
            if len(parts) == 2:
                return parts[0], parts[1]
            return model_code, None
        
        # Fallback: extract alphanumeric codes
        codes = re.findall(r'\b[A-Z]{2,}[0-9]{2,}[A-Z0-9]*\b', text)
        if codes:
            return codes[0], None
        
        return None, None
    
    def extract_capacity(self, text: str) -> Optional[str]:
        """Extract capacity/specification"""
        if pd.isna(text):
            return None
        
        text = str(text)
        
        # Check for dimensional specs (e.g., 10 x 15 x 20 mm)
        dim_match = self.capacity_spec_pattern.search(text)
        if dim_match:
            dims = [dim_match.group(i) for i in range(1, 4) if dim_match.group(i)]
            unit = dim_match.group(4)
            return f"{' x '.join(dims)} {unit}"
        
        # Check for single capacity values
        matches = self.capacity_pattern.findall(text)
        if matches:
            # Return the first or most significant capacity
            return f"{matches[0][0]} {matches[0][1].upper()}"
        
        return None
    
    def extract_material(self, text: str) -> Optional[str]:
        """Extract material type"""
        if pd.isna(text):
            return None
        
        text = str(text).lower()
        
        match = self.material_pattern.search(text)
        if match:
            material = match.group(1)
            # Standardize material names
            if 'stainless' in material or 'steel' in material:
                return 'Stainless Steel'
            elif 'borosilicate' in material:
                return 'Borosilicate Glass'
            elif 'opalware' in material:
                return 'Opalware'
            elif 'glass' in material:
                return 'Glass'
            elif 'wood' in material:
                return 'Wood'
            elif 'plastic' in material:
                return 'Plastic'
            elif 'alumin' in material:
                return 'Aluminium'
            elif 'ceramic' in material or 'porcelain' in material:
                return 'Ceramic'
            else:
                return material.title()
        
        return None
    
    def extract_embedded_quantity(self, text: str) -> Optional[int]:
        """Extract embedded quantity from description"""
        if pd.isna(text):
            return None
        
        text = str(text)
        
        match = self.quantity_pattern.search(text)
        if match:
            return int(match.group(1))
        
        # Look for patterns like "24 pcs" or "pack of 12"
        pack_pattern = re.search(r'(\d+)\s*(?:pcs|pieces|nos)', text, re.IGNORECASE)
        if pack_pattern:
            return int(pack_pattern.group(1))
        
        return None
    
    def extract_usd_price(self, text: str) -> Optional[float]:
        """Extract USD unit price if mentioned in description"""
        if pd.isna(text):
            return None
        
        text = str(text)
        
        match = self.usd_price_pattern.search(text)
        if match:
            return float(match.group(1))
        
        return None
    
    def parse_description(self, text: str) -> Dict:
        """Parse all attributes from goods description"""
        model_name, model_number = self.extract_model_info(text)
        
        return {
            'model_name': model_name,
            'model_number': model_number,
            'capacity': self.extract_capacity(text),
            'material_type': self.extract_material(text),
            'embedded_quantity': self.extract_embedded_quantity(text),
            'usd_unit_price': self.extract_usd_price(text)
        }

def test_parser():
    """Test the parser with sample descriptions"""
    parser = GoodsDescriptionParser()
    
    test_cases = [
        "Model ABC-123 Borosilicate Glass Bowl 500 ML Pack of 24 pcs USD 2.50",
        "Stainless Steel Spoon Model SS-001 Set of 12 pieces",
        "Opalware Dinner Plate 10 inch diameter Model DIN-250",
        "Plastic Container 1.5 Litre Model PC-150 Qty: 100"
    ]
    
    print("Testing Goods Description Parser:\n")
    for desc in test_cases:
        print(f"Input: {desc}")
        result = parser.parse_description(desc)
        print(f"Output: {result}\n")

if __name__ == "__main__":
    test_parser()
