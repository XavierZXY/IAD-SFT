# SFT Data Output Format

This document describes the output format for the generated SFT training data.

## ShareGPT Format Structure

Each line in the output JSONL file contains one training example in ShareGPT format:

```json
{
  "conversations": [...],
  "image": "path/to/image.png",
  "metadata": {...}
}
```

## Complete Example - Defect Sample

```json
{
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nAnalyze this image for defects. If there is no defect, answer 'no'. If there is defect, answer 'yes'."
    },
    {
      "from": "gpt",
      "value": "<think>\nThis is a glass bottle. Common defects for glass bottles include cracks, chips, broken areas, and contamination. Looking at this image carefully, I can see a large broken area on the upper left portion of the bottle body. The glass appears to be fractured with irregular edges and missing material, creating a significant structural defect. This break is located in the top-left quadrant of the image.\n</think>\n<region>\ntop-left\n</region>\n<type>\nbroken_large\n</type>\n<answer>\nYes. There has been a defect detected.\n</answer>"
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

## Complete Example - Good Sample

```json
{
  "conversations": [
    {
      "from": "human",
      "value": "<image>\nAnalyze this image for defects. If there is no defect, answer 'no'. If there is defect, answer 'yes'."
    },
    {
      "from": "gpt",
      "value": "<think>\nThis is a glass bottle. Expected quality standards for bottles include: clear, uniform glass without cracks or chips, smooth surfaces, proper shape and symmetry, and no contamination. Examining this bottle carefully, the glass appears completely transparent and uniform throughout. The bottle maintains its proper cylindrical shape with smooth, even surfaces. There are no visible cracks, chips, breaks, or any other structural defects. The bottle appears to be in perfect condition and meets all quality standards.\n</think>\n<region>\nN/A\n</region>\n<type>\ngood\n</type>\n<answer>\nNo. There is no defect detected.\n</answer>"
    }
  ],
  "image": "bottle/train/good/048.png",
  "metadata": {
    "clsname": "bottle",
    "label": 0,
    "label_name": "good"
  }
}
```

## Response Structure Breakdown

### `<think>` Tag
Contains detailed step-by-step reasoning:

1. **Object Identification**: What type of object is this?
2. **Common Defects**: What defects are typical for this object type?
3. **Location Description**: Where is the defect? Described naturally (e.g., "upper left portion", "center of the surface")
4. **Visual Characteristics**: What does the defect look like?

**Example**:
```
<think>
This is a glass bottle. Common defects for glass bottles include cracks, 
chips, broken areas, and contamination. Looking at this image carefully, 
I can see a large broken area on the upper left portion of the bottle body. 
The glass appears to be fractured with irregular edges and missing material, 
creating a significant structural defect. This break is located in the 
top-left quadrant of the image.
</think>
```

### `<region>` Tag
Simple region label indicating where the defect is located.

**9 Possible Regions** (for images with defects):
```
┌─────────────┬─────────────┬─────────────┐
│  top-left   │ top-center  │  top-right  │
├─────────────┼─────────────┼─────────────┤
│ middle-left │   center    │middle-right │
├─────────────┼─────────────┼─────────────┤
│bottom-left  │bottom-center│bottom-right │
└─────────────┴─────────────┴─────────────┘
```

**For good samples** (no defects):
```
<region>
N/A
</region>
```

**Examples**:
- `<region>top-left</region>` - Defect in upper left area
- `<region>center</region>` - Defect in center area
- `<region>bottom-right</region>` - Defect in lower right area
- `<region>N/A</region>` - No defect present

### `<type>` Tag
The defect type or "good" for defect-free samples.

**For defective samples**:
- Uses the specific defect type from the dataset
- Examples: `broken_large`, `crack`, `scratch`, `bent_wire`, etc.

**For good samples**:
- Always: `good`

**Examples**:
```xml
<type>broken_large</type>
<type>crack</type>
<type>contamination</type>
<type>good</type>
```

### `<answer>` Tag
Simple yes/no answer indicating if a defect was detected.

**Only two possible values**:
```xml
<answer>Yes. There has been a defect detected.</answer>
```
or
```xml
<answer>No. There is no defect detected.</answer>
```

## Region Selection Guidelines

The model divides the image into a 3×3 grid and selects the region containing the main defect:

**Selection Logic**:
1. Identify the primary defect location
2. Map it to one of the 9 grid regions
3. If defect spans multiple regions, choose the most prominent one
4. For centered defects, use `center`
5. For no defects, use `N/A`

**Examples by Object Type**:

- **Bottle defects**:
  - Broken neck → `top-center`
  - Body crack on left → `middle-left`
  - Base contamination → `bottom-center`

- **Tile defects**:
  - Corner crack → `top-left`, `top-right`, `bottom-left`, or `bottom-right`
  - Central scratch → `center`
  - Edge defect → `middle-left` or `middle-right`

- **Cable defects**:
  - Left wire bent → `middle-left`
  - Right connection issue → `middle-right`
  - Central cut → `center`

## Metadata Fields

The `metadata` object contains original dataset information:

```json
{
  "clsname": "bottle",        // Object class name
  "label": 1,                 // 0=good, 1=defect
  "label_name": "broken_large" // Specific defect type or "good"
}
```

## Usage in Training

This format is designed for:

1. **Visual Language Model Training**: The `<image>` token and conversation structure
2. **Reasoning Ability**: Detailed `<think>` content teaches step-by-step analysis
3. **Spatial Understanding**: `<region>` labels provide coarse localization
4. **Classification**: `<type>` and `<answer>` tags for defect identification

## Statistics

Typical dataset distribution:
- **Total samples**: 1823
- **Defective samples**: ~30-40%
- **Good samples**: ~60-70%
- **Object classes**: 15 (bottle, cable, capsule, carpet, etc.)
- **Defect types**: ~70 unique types across all classes

## Validation

Use `validate_sft_data.py` to check:
- ✓ All required tags present
- ✓ Region values are valid
- ✓ Type matches metadata
- ✓ Answer consistency with label
- ✓ Format correctness

## Example Validation Check

```bash
python validate_sft_data.py data/mvtec_sft.jsonl
```

Expected output:
```
✓ Loaded 1823 items
✓ All items have valid format
✓ No errors found

Statistics:
  Total items: 1823
  Defect samples: 734 (40.3%)
  Good samples: 1089 (59.7%)
  
Region Distribution:
  N/A: 1089
  center: 245
  top-left: 98
  ...
```

## Notes

- The `<think>` content should be natural and descriptive
- Region labels are simplified for easier model learning
- The detailed spatial description in `<think>` provides richer information than just the region label
- This format balances detail (thinking) with structured output (region/type/answer)

