import json
import re
from typing import Dict, Any

# --- THE GOLD STANDARD ---
# The exact values we expect from the image (VAV-29-1 to VAV-29-8)
EXPECTED_ITEMS = {
    "VAV-29-1": {"max_cfm": 150, "min_cfm": 45},
    "VAV-29-3": {"max_cfm": 1470, "min_cfm": 445}, # The Big One
    "VAV-29-8": {"max_cfm": 310, "min_cfm": 95}     # The Last One
}

def extract_json_from_markdown(text: str) -> str:
    pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
    match = re.search(pattern, text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

def get_assert(output: str, context: Dict[str, Any]) -> Dict[str, Any]:
    failures = []
    
    # 1. Parse JSON
    try:
        clean_output = extract_json_from_markdown(output)
        parsed = json.loads(clean_output)
    except Exception as e:
        return {'pass': False, 'score': 0.0, 'reason': f"JSON Crash: {str(e)}"}

    # 2. Global Checks (The Traps)
    global_specs = parsed.get('global_specs', {})
    voltage = str(global_specs.get('voltage', '')).lower()
    
    if '120' not in voltage:
        failures.append(f"❌ Voltage Trap Failed: Expected '120/1', got '{voltage}'")

    if 'bms' not in str(global_specs.get('controls_scope', '')).lower():
        failures.append(f"❌ Scope Gap Failed: Missed 'BMS' in controls scope")

    # 3. Row-by-Row Precision Check
    items = parsed.get('items', [])
    
    # Index items by Tag for easy lookup
    extracted_map = {item.get('tag'): item for item in items}
    
    for tag, expected in EXPECTED_ITEMS.items():
        if tag not in extracted_map:
            failures.append(f"❌ Missing Unit: AI did not find {tag}")
            continue
            
        actual = extracted_map[tag]
        
        # Check Max CFM
        # We allow a small tolerance or exact string match logic if needed
        act_max = actual.get('performance', {}).get('max_cfm') or actual.get('performance', {}).get('max_air_flow_cfm')
        if str(act_max) != str(expected['max_cfm']):
            failures.append(f"❌ {tag} Max CFM: Expected {expected['max_cfm']}, got {act_max}")

        # Check Min CFM
        act_min = actual.get('performance', {}).get('min_cfm') or actual.get('performance', {}).get('min_air_flow_cfm')
        if str(act_min) != str(expected['min_cfm']):
            failures.append(f"❌ {tag} Min CFM: Expected {expected['min_cfm']}, got {act_min}")

    # 4. Final Grading
    if len(failures) == 0:
        return {
            'pass': True, 
            'score': 1.0, 
            'reason': f"✅ PERFECT: Voltage found, Scope found, and all {len(items)} rows match Gold Standard."
        }
    else:
        return {
            'pass': False, 
            'score': 0.0, 
            'reason': "\n".join(failures)
        }