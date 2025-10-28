#!/usr/bin/env python3
"""
Generate SFT training data for visual defect detection using OpenAI Vision API.

This script reads MVTec AD dataset annotations and generates ShareGPT format
training data with detailed reasoning and region-based defect localization.
"""

import base64
import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Optional

import requests
from PIL import Image
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from tenacity import retry, stop_after_attempt, wait_exponential

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None


# Configure rich logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)],
)
log = logging.getLogger("rich")


# Prompt templates
DEFECT_PROMPT = """You are a highly precise quality control inspector analyzing this image for defects.

Please perform the following analysis:
1. First, identify what type of object this is
2. Describe what defects this type of object commonly has
3. Carefully examine the image and locate any defects - describe the location naturally in detail
4. Identify which region of the image contains the defect

Divide the image into 9 regions (like a grid):
- top-left, top-center, top-right
- middle-left, center, middle-right  
- bottom-left, bottom-center, bottom-right

Format your response EXACTLY as follows:
<think>
[Provide step-by-step reasoning: 
1. What object is this? 
2. What defects are common for this type of object?
3. Where exactly is the defect located? Describe it naturally (e.g., "on the upper left portion of the bottle body", "in the center of the tile surface")
4. What are the visual characteristics of the defect?]
</think>
<region>
[Choose ONE region from: top-left, top-center, top-right, middle-left, center, middle-right, bottom-left, bottom-center, bottom-right]
</region>

Important: Provide ONLY the exact format above. Do not include any other text outside the tags."""

GOOD_PROMPT = """You are a highly precise quality control inspector analyzing this image.

Please perform the following analysis:
1. Identify what type of object this is
2. Explain why this object appears to be defect-free and meets quality standards

Format your response EXACTLY as follows:
<think>
[Provide detailed reasoning: What object is this? What are the expected quality standards? Why does this object appear normal and healthy without any defects?]
</think>
<region>
N/A
</region>

Important: Provide ONLY the exact format above. Do not include any other text outside the tags."""


class SFTDataGenerator:
    """Generator for SFT training data using OpenAI Vision API."""
    
    def __init__(
        self,
        api_key: str,
        dataset_root: str,
        model: str = "gpt-4o",
        api_url: str = "https://api.openai.com/v1/chat/completions",
        max_retries: int = 3,
    ):
        """
        Initialize the SFT data generator.
        
        Args:
            api_key: OpenAI API key
            dataset_root: Root directory of the dataset (where images are located)
            model: OpenAI model to use (default: gpt-4o)
            api_url: API endpoint URL (default: OpenAI endpoint)
            max_retries: Maximum number of retries for API calls
        """
        self.api_key = api_key
        self.dataset_root = Path(dataset_root)
        self.model = model
        self.api_url = api_url
        self.max_retries = max_retries
        
        log.info(f"Initialized SFTDataGenerator with model: {model}")
        log.info(f"API URL: {self.api_url}")
        log.info(f"Dataset root: {self.dataset_root}")
    
    def encode_image_to_base64(self, image_path: Path) -> str:
        """
        Encode image to base64 string.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Base64 encoded image string
        """
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    
    def get_image_info(self, image_path: Path) -> dict[str, int]:
        """
        Get image dimensions.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with 'width' and 'height' keys
        """
        with Image.open(image_path) as img:
            return {"width": img.width, "height": img.height}
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def call_vision_api(
        self,
        image_path: Path,
        prompt: str,
        has_defect: bool,
    ) -> dict[str, Any]:
        """
        Call OpenAI Vision API with retry logic.
        
        Args:
            image_path: Path to the image file
            prompt: Prompt for the model
            has_defect: Whether the image has a defect
            
        Returns:
            API response dictionary
        """
        # Encode image
        base64_image = self.encode_image_to_base64(image_path)
        
        # Prepare request
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt,
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}",
                                "detail": "high",
                            },
                        },
                    ],
                }
            ],
            "max_tokens": 1000,
            "temperature": 0.7,
        }
        
        # Make request
        response = requests.post(self.api_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        return response.json()
    
    def parse_model_response(self, response_text: str) -> dict[str, Any]:
        """
        Parse model response to extract think and region tags.
        
        Args:
            response_text: Raw response text from the model
            
        Returns:
            Dictionary with 'think' and 'region' keys
        """
        result = {"think": "", "region": ""}
        
        # Extract <think> content
        think_start = response_text.find("<think>")
        think_end = response_text.find("</think>")
        if think_start != -1 and think_end != -1:
            result["think"] = response_text[think_start + 7:think_end].strip()
        
        # Extract <region> content
        region_start = response_text.find("<region>")
        region_end = response_text.find("</region>")
        if region_start != -1 and region_end != -1:
            result["region"] = response_text[region_start + 8:region_end].strip()
        
        return result
    
    def build_assistant_response(
        self,
        think: str,
        region: str,
        label: int,
        label_name: str,
    ) -> str:
        """
        Build complete assistant response with all tags.
        
        Args:
            think: Reasoning text
            region: Region label (e.g., "top-left", "center", "N/A")
            label: Label (0=good, 1=defect)
            label_name: Label name (e.g., "broken_large", "good")
            
        Returns:
            Complete formatted response string
        """
        # Determine type
        defect_type = "good" if label == 0 else label_name
        
        # Determine answer
        answer = (
            "No. There is no defect detected."
            if label == 0
            else "Yes. There has been a defect detected."
        )
        
        # Build response
        response = f"""<think>
{think}
</think>
<region>
{region}
</region>
<type>
{defect_type}
</type>
<answer>
{answer}
</answer>"""
        
        return response
    
    def process_item(self, item: dict[str, Any], progress=None, task_id=None) -> Optional[dict[str, Any]]:
        """
        Process a single item from the dataset.
        
        Args:
            item: Dataset item dictionary
            progress: Optional progress bar
            task_id: Optional task ID for progress update
            
        Returns:
            ShareGPT format dictionary or None if failed
        """
        filename = item.get("filename")
        clsname = item.get("clsname")
        label = item.get("label")
        label_name = item.get("label_name")
        
        # Build image path
        image_path = self.dataset_root / filename
        
        if not image_path.exists():
            log.warning(f"Image not found: {image_path}")
            return None
        
        # Select prompt based on label
        has_defect = label == 1
        prompt = DEFECT_PROMPT if has_defect else GOOD_PROMPT
        
        try:
            # Call API
            response = self.call_vision_api(image_path, prompt, has_defect)
            response_text = response["choices"][0]["message"]["content"]
            
            # Parse response
            parsed = self.parse_model_response(response_text)
            
            # Build complete assistant response
            assistant_content = self.build_assistant_response(
                think=parsed["think"],
                region=parsed["region"],
                label=label,
                label_name=label_name,
            )
            
            # Build ShareGPT format
            result = {
                "conversations": [
                    {
                        "from": "human",
                        "value": f"<image>\nAnalyze this image for defects. If there is no defect, answer 'no'. If there is defect, answer 'yes'.",
                    },
                    {
                        "from": "gpt",
                        "value": assistant_content,
                    },
                ],
                "image": filename,
                "metadata": {
                    "clsname": clsname,
                    "label": label,
                    "label_name": label_name,
                },
            }
            
            if progress and task_id:
                progress.update(task_id, advance=1)
            
            return result
            
        except Exception as e:
            log.error(f"Failed to process {filename}: {e}")
            return None
    
    def generate_all(
        self,
        input_jsonl: str,
        output_jsonl: str,
        limit: Optional[int] = None,
        resume: bool = True,
    ) -> None:
        """
        Generate SFT data for all items in the input file.
        
        Args:
            input_jsonl: Path to input JSONL file
            output_jsonl: Path to output JSONL file
            limit: Optional limit on number of items to process
            resume: Whether to resume from existing output file
        """
        # Read input data
        log.info(f"Reading input from: {input_jsonl}")
        with open(input_jsonl, "r", encoding="utf-8") as f:
            items = [json.loads(line) for line in f if line.strip()]
        
        total_items = len(items)
        log.info(f"Total items: {total_items}")
        
        if limit is not None and limit > 0:
            items = items[:limit]
            log.info(f"Limited to first {limit} items")
        
        # Check for existing output
        processed_filenames = set()
        if resume and os.path.exists(output_jsonl):
            with open(output_jsonl, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        processed_filenames.add(data.get("image"))
            log.info(f"Resuming: {len(processed_filenames)} items already processed")
        
        # Filter out already processed items
        items_to_process = [
            item for item in items
            if item.get("filename") not in processed_filenames
        ]
        
        if not items_to_process:
            log.info("All items already processed!")
            return
        
        log.info(f"Processing {len(items_to_process)} items...")
        
        # Open output file in append mode
        mode = "a" if resume else "w"
        success_count = len(processed_filenames)
        fail_count = 0
        
        with open(output_jsonl, mode, encoding="utf-8") as f:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
            ) as progress:
                task = progress.add_task(
                    "[cyan]Generating SFT data...",
                    total=len(items_to_process),
                )
                
                for item in items_to_process:
                    result = self.process_item(item, progress, task)
                    
                    if result:
                        f.write(json.dumps(result, ensure_ascii=False) + "\n")
                        f.flush()
                        success_count += 1
                    else:
                        fail_count += 1
                    
                    # Rate limiting
                    time.sleep(0.5)
        
        log.info(f"✓ Generation complete!")
        log.info(f"  Success: {success_count}")
        log.info(f"  Failed: {fail_count}")
        log.info(f"  Output: {output_jsonl}")


def load_config(config_path: str) -> dict[str, Any]:
    """Load configuration from TOML file."""
    if tomllib is None:
        raise RuntimeError("TOML parser not available. Please install 'tomli'")
    
    with open(config_path, "rb") as f:
        return tomllib.load(f)


def main():
    """Main entry point."""
    # Load configuration
    script_dir = Path(__file__).parent
    config_path = script_dir / "sft_config.toml"
    
    if not config_path.exists():
        log.error(f"Configuration file not found: {config_path}")
        log.error("Please create sft_config.toml with required settings")
        return
    
    config = load_config(config_path)
    
    # Extract settings
    api_key = config.get("api_key")
    if not api_key:
        log.error("API key not found in config. Please set 'api_key' in sft_config.toml")
        return
    
    dataset_root = config.get("dataset_root", ".")
    input_file = config.get("input", "data/mvtec.jsonl")
    output_file = config.get("output", "data/mvtec_sft.jsonl")
    model = config.get("model", "gpt-4o")
    api_url = config.get("api_url", "https://api.openai.com/v1/chat/completions")
    limit = config.get("limit")
    resume = config.get("resume", True)
    
    # Initialize generator
    generator = SFTDataGenerator(
        api_key=api_key,
        dataset_root=dataset_root,
        model=model,
        api_url=api_url,
    )
    
    # Generate data
    generator.generate_all(
        input_jsonl=input_file,
        output_jsonl=output_file,
        limit=limit,
        resume=resume,
    )


if __name__ == "__main__":
    main()

