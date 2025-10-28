# SFT Data Generation for Visual Defect Detection

Generate ShareGPT format training data using OpenAI Vision API for visual defect detection tasks.

## Features

- 🤖 Uses OpenAI GPT-4V to generate detailed visual reasoning
- 📦 ShareGPT format output compatible with visual-language model training
- 🎯 Automatic bounding box generation for defect localization
- 🔄 Resume capability for interrupted runs
- 📊 Rich progress tracking and logging
- ⚡ Retry logic for API failures

## Installation

1. Install dependencies:
```bash
pip install -r requirements_sft.txt
```

## Configuration

1. Copy and edit the configuration file:
```bash
cp sft_config.toml sft_config.toml
```

2. Update the following settings in `sft_config.toml`:

```toml
# REQUIRED: Your OpenAI API key
api_key = "sk-..."

# REQUIRED: Root directory where MVTec images are stored
dataset_root = "/path/to/mvtec/dataset"

# Input and output files
input = "data/mvtec.jsonl"
output = "data/mvtec_sft.jsonl"

# Model selection (gpt-4o recommended for best quality)
model = "gpt-4o"

# API endpoint URL (optional)
# Default: OpenAI official endpoint
# Customize this if using proxy or compatible services
api_url = "https://api.openai.com/v1/chat/completions"

# Optional: Limit for testing (remove or set to null for all data)
# limit = 10
```

### API URL Configuration

The `api_url` parameter allows you to customize the API endpoint:

**Use cases:**
- **Proxy services**: Use a proxy endpoint for better access or lower cost
  ```toml
  api_url = "https://your-proxy.com/v1/chat/completions"
  ```
  
- **Compatible services**: Use OpenAI-compatible APIs (e.g., Azure OpenAI)
  ```toml
  api_url = "https://your-resource.openai.azure.com/openai/deployments/your-deployment/chat/completions?api-version=2024-02-15-preview"
  ```
  
- **Local deployments**: Use locally hosted LLM services
  ```toml
  api_url = "http://localhost:8000/v1/chat/completions"
  ```

## Usage

### Basic Usage

```bash
python generate_sft.py
```

### Testing with Limited Data

For testing, set `limit = 10` in `sft_config.toml` to process only first 10 items.

### Resume from Interruption

The script automatically resumes from the last successful item if interrupted. To start fresh:
```bash
rm data/mvtec_sft.jsonl
python generate_sft.py
```

## Output Format

The generated data follows ShareGPT format with visual defect detection annotations:

```json
{
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nAnalyze this image for defects..."
    },
    {
      "from": "gpt",
      "value": "<think>\n[detailed reasoning]\n</think>\n<location>\n[{\"bbox_2d\": [x_min, y_min, x_max, y_max]}]\n</location>\n<type>\nbroken_large\n</type>\n<answer>\nYes. There has been a defect detected.\n</answer>"
    }
  ],
  "image": "bottle/test/broken_large/000.png",
  "metadata": {
    "clsname": "bottle",
    "label": 1,
    "label_name": "broken_large"
  }
}
```

### Response Structure

Each assistant response contains:
- `<think>`: Detailed step-by-step reasoning
  - Object identification
  - Common defects for this object type
  - Defect location description
  - Visual characteristics
- `<location>`: Bounding box in format `[{"bbox_2d": [x_min, y_min, x_max, y_max]}]`
  - Empty list `[]` for defect-free images
  - Integer pixel coordinates
- `<type>`: Defect type (e.g., "broken_large", "crack") or "good"
- `<answer>`: "Yes. There has been a defect detected." or "No. There is no defect detected."

## Cost Estimation

- Model: GPT-4o
- Approximate cost: $0.01-0.03 per image
- Full MVTec dataset (1823 images): ~$18-55

Tips for cost optimization:
- Start with `limit = 10` for testing
- Use `gpt-4o-mini` for lower cost (lower quality)
- Enable `resume = true` to avoid reprocessing

## Troubleshooting

### API Key Error
```
ERROR: API key not found in config
```
**Solution**: Set `api_key` in `sft_config.toml`

### Image Not Found
```
WARNING: Image not found: /path/to/image.png
```
**Solution**: Check `dataset_root` path in config matches your MVTec dataset location

### Rate Limit Error
The script includes automatic retry with exponential backoff. If you still hit rate limits:
- Reduce processing speed (increase sleep time in code)
- Use a higher tier API key

### Parse Error
```
WARNING: Failed to parse location JSON
```
The model occasionally returns malformed JSON. The script will:
- Log the warning
- Use empty location `[]` as fallback
- Continue processing

## Development

### Adding Custom Prompts

Edit the prompt templates in `generate_sft.py`:
```python
DEFECT_PROMPT = """..."""
GOOD_PROMPT = """..."""
```

### Adjusting Retry Logic

Modify retry parameters in the decorator:
```python
@retry(
    stop=stop_after_attempt(3),  # Max retries
    wait=wait_exponential(multiplier=1, min=2, max=10),  # Wait times
)
```

## License

Same as parent project.

