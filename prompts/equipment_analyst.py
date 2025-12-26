import base64
import typing
from urllib.request import urlopen

# --- TYPE DEFINITIONS ---
class Vars(typing.TypedDict):
    image_url: str

class Provider(typing.TypedDict):
    id: str
    label: typing.Optional[str]

class PromptFunctionContext(typing.TypedDict):
    vars: Vars
    provider: Provider

# --- HELPER FUNCTIONS ---
def get_image_base64(image_url: str) -> tuple[str, str]:
    """
    Fetch image (local file or URL) and convert to base64.
    Handles 'file://' prefix for local testing.
    """
    # If it's a local file path starting with file://, clean it
    if image_url.startswith('file://'):
        path = image_url.replace('file://', '')
        with open(path, "rb") as image_file:
            # Detect naive media type (defaulting to png for simplicity in tests)
            media_type = "image/png"
            if path.endswith(".jpg") or path.endswith(".jpeg"):
                media_type = "image/jpeg"
            return base64.b64encode(image_file.read()).decode("utf-8"), media_type
            
    # Fallback for actual HTTP URLs
    with urlopen(image_url) as response:
        media_type = response.headers.get("Content-Type", "image/png").split(";")[0]
        return base64.b64encode(response.read()).decode("utf-8"), media_type

# --- THE PROMPT TEXT (The Brain) ---
SYSTEM_PROMPT = """
You are a Senior Mechanical Estimator and Data Analyst. Your job is to extract mechanical equipment schedules from construction drawings into strict JSON.

### EXTRACTION RULES
1. **Header Flattening:** If you see nested headers (e.g., "AIR FLOW" over "MAX" and "MIN"), combine them into a single key.
2. **Data Normalization:** Convert numerical strings to numbers. Convert empty dashes "-" to null.
3. **Global Constraints (CRITICAL):** You MUST read the "NOTES" section at the bottom. 
   - If a note applies to ALL units (e.g., "Voltage 120/1"), extract this into a "global_specs" object.
   - If a note defines scope (e.g., "Controls furnished by BMS"), flag this in a "scope_split" object.

### JSON OUTPUT SCHEMA
Return ONLY a JSON object with this structure:
{
  "schedule_name": "String",
  "global_specs": {
    "voltage": "String",
    "insulation": "String",
    "controls_scope": "String"
  },
  "items": [
    {
      "tag": "String",
      "service": "String",
      "performance": { "max_cfm": Number, "min_cfm": Number },
      "remarks": "String"
    }
  ]
}
"""

USER_MESSAGE = "Extract this mechanical schedule according to the rules."

# --- MAIN HANDLER ---
def format_image_prompt(context: PromptFunctionContext) -> list[dict[str, typing.Any]]:
    """
    The main entry point called by promptfoo.
    """
    provider_id = context["provider"]["id"]
    image_url = context["vars"]["image_url"]

    # 1. ANTHROPIC (Strict Base64 'image' block)
    if provider_id.startswith("anthropic"):
        image_data, media_type = get_image_base64(image_url)
        return [
            {
                "role": "user",
                "content": [
                    { "type": "text", "text": SYSTEM_PROMPT + "\n\n" + USER_MESSAGE },
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    }
                ],
            }
        ]

    # 2. GOOGLE GEMINI (Strict 'inline_data' block)
    if provider_id.startswith("google"):
        image_data, media_type = get_image_base64(image_url)
        return [
            {
                "parts": [
                    { "text": SYSTEM_PROMPT + "\n\n" + USER_MESSAGE },
                    {
                        "inline_data": {
                            "mime_type": media_type,
                            "data": image_data,
                        }
                    }
                ]
            }
        ]

    # 3. OPENAI / XAI / DEFAULT (Standard 'image_url')
    # xAI works best with the 'image_url' format containing the base64 string
    image_data, media_type = get_image_base64(image_url)
    return [
        {
            "role": "system",
            "content": [{"type": "text", "text": SYSTEM_PROMPT}],
        },
        {
            "role": "user",
            "content": [
                { "type": "text", "text": USER_MESSAGE },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{media_type};base64,{image_data}",
                    },
                }
            ],
        },
    ]