#!/usr/bin/env python3
"""
Validate generated SFT data quality.

This script checks the generated data for:
- Format correctness
- Required fields presence
- Tag structure validity
- Bounding box format
- Statistics and distribution
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict

from rich.console import Console
from rich.table import Table
from rich import print as rprint


console = Console()


class SFTDataValidator:
    """Validator for SFT training data."""
    
    def __init__(self, data_path: str):
        """Initialize validator with data path."""
        self.data_path = Path(data_path)
        self.items = []
        self.errors = []
        self.warnings = []
    
    def load_data(self) -> bool:
        """Load data from JSONL file."""
        if not self.data_path.exists():
            self.errors.append(f"Data file not found: {self.data_path}")
            return False
        
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                for line_no, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    try:
                        item = json.loads(line)
                        self.items.append(item)
                    except json.JSONDecodeError as e:
                        self.errors.append(f"Line {line_no}: Invalid JSON - {e}")
            
            console.print(f"✓ Loaded {len(self.items)} items", style="green")
            return True
        except Exception as e:
            self.errors.append(f"Failed to load data: {e}")
            return False
    
    def validate_format(self) -> None:
        """Validate ShareGPT format."""
        console.print("\n[bold]Validating format...[/bold]")
        
        for idx, item in enumerate(self.items):
            item_id = f"Item {idx + 1}"
            
            # Check required fields
            if "conversations" not in item:
                self.errors.append(f"{item_id}: Missing 'conversations' field")
                continue
            
            if "image" not in item:
                self.warnings.append(f"{item_id}: Missing 'image' field")
            
            # Validate conversations structure
            conversations = item.get("conversations", [])
            if len(conversations) != 2:
                self.errors.append(f"{item_id}: Expected 2 conversations, got {len(conversations)}")
                continue
            
            # Check human message
            human_msg = conversations[0]
            if human_msg.get("from") != "human":
                self.errors.append(f"{item_id}: First message should be from 'human'")
            
            if "<image>" not in human_msg.get("value", ""):
                self.warnings.append(f"{item_id}: Human message missing '<image>' tag")
            
            # Check assistant message
            gpt_msg = conversations[1]
            if gpt_msg.get("from") != "gpt":
                self.errors.append(f"{item_id}: Second message should be from 'gpt'")
            
            # Validate assistant response structure
            self._validate_response(gpt_msg.get("value", ""), item_id)
        
        if not self.errors:
            console.print("✓ All items have valid format", style="green")
    
    def _validate_response(self, response: str, item_id: str) -> None:
        """Validate assistant response structure."""
        # Check for required tags
        required_tags = ["<think>", "</think>", "<location>", "</location>", 
                        "<type>", "</type>", "<answer>", "</answer>"]
        
        for tag in required_tags:
            if tag not in response:
                self.errors.append(f"{item_id}: Missing '{tag}' in response")
        
        # Validate location format
        location_match = re.search(r"<location>(.*?)</location>", response, re.DOTALL)
        if location_match:
            location_text = location_match.group(1).strip()
            try:
                location_data = json.loads(location_text)
                if not isinstance(location_data, list):
                    self.errors.append(f"{item_id}: Location should be a list")
                elif len(location_data) > 0:
                    # Validate bbox format
                    for bbox_obj in location_data:
                        if "bbox_2d" not in bbox_obj:
                            self.errors.append(f"{item_id}: Location missing 'bbox_2d' key")
                        else:
                            bbox = bbox_obj["bbox_2d"]
                            if not isinstance(bbox, list) or len(bbox) != 4:
                                self.errors.append(f"{item_id}: bbox_2d should be [x_min, y_min, x_max, y_max]")
                            elif not all(isinstance(x, (int, float)) for x in bbox):
                                self.errors.append(f"{item_id}: bbox coordinates should be numbers")
            except json.JSONDecodeError:
                self.errors.append(f"{item_id}: Location contains invalid JSON")
        
        # Validate answer format
        answer_match = re.search(r"<answer>(.*?)</answer>", response, re.DOTALL)
        if answer_match:
            answer = answer_match.group(1).strip()
            valid_answers = [
                "Yes. There has been a defect detected.",
                "No. There is no defect detected.",
            ]
            if answer not in valid_answers:
                self.warnings.append(f"{item_id}: Unexpected answer format: {answer[:50]}...")
    
    def generate_statistics(self) -> None:
        """Generate and display statistics."""
        console.print("\n[bold]Statistics:[/bold]")
        
        # Basic counts
        total = len(self.items)
        console.print(f"  Total items: {total}")
        
        # Defect vs good
        defect_count = 0
        good_count = 0
        
        for item in self.items:
            response = item.get("conversations", [{}])[1].get("value", "")
            if "Yes. There has been a defect detected." in response:
                defect_count += 1
            elif "No. There is no defect detected." in response:
                good_count += 1
        
        console.print(f"  Defect samples: {defect_count} ({defect_count/total*100:.1f}%)")
        console.print(f"  Good samples: {good_count} ({good_count/total*100:.1f}%)")
        
        # Class distribution
        class_counts = defaultdict(int)
        defect_types = defaultdict(int)
        
        for item in self.items:
            metadata = item.get("metadata", {})
            clsname = metadata.get("clsname", "unknown")
            class_counts[clsname] += 1
            
            response = item.get("conversations", [{}])[1].get("value", "")
            type_match = re.search(r"<type>(.*?)</type>", response, re.DOTALL)
            if type_match:
                defect_type = type_match.group(1).strip()
                defect_types[defect_type] += 1
        
        # Display class distribution
        console.print("\n[bold]Class Distribution:[/bold]")
        table = Table(show_header=True)
        table.add_column("Class", style="cyan")
        table.add_column("Count", justify="right", style="green")
        table.add_column("Percentage", justify="right")
        
        for cls, count in sorted(class_counts.items(), key=lambda x: -x[1]):
            pct = count / total * 100
            table.add_row(cls, str(count), f"{pct:.1f}%")
        
        console.print(table)
        
        # Display defect type distribution
        console.print("\n[bold]Defect Type Distribution:[/bold]")
        table = Table(show_header=True)
        table.add_column("Type", style="cyan")
        table.add_column("Count", justify="right", style="green")
        table.add_column("Percentage", justify="right")
        
        for dtype, count in sorted(defect_types.items(), key=lambda x: -x[1])[:15]:
            pct = count / total * 100
            table.add_row(dtype, str(count), f"{pct:.1f}%")
        
        console.print(table)
    
    def show_examples(self, num: int = 2) -> None:
        """Show example items."""
        console.print(f"\n[bold]Example Items (first {num}):[/bold]")
        
        for idx, item in enumerate(self.items[:num]):
            console.print(f"\n[cyan]--- Example {idx + 1} ---[/cyan]")
            console.print(f"Image: {item.get('image', 'N/A')}")
            console.print(f"Metadata: {item.get('metadata', {})}")
            
            conversations = item.get("conversations", [])
            if len(conversations) >= 2:
                response = conversations[1].get("value", "")
                
                # Extract and show think
                think_match = re.search(r"<think>(.*?)</think>", response, re.DOTALL)
                if think_match:
                    think = think_match.group(1).strip()
                    console.print(f"\n[yellow]Think:[/yellow] {think[:200]}...")
                
                # Extract and show location
                location_match = re.search(r"<location>(.*?)</location>", response, re.DOTALL)
                if location_match:
                    location = location_match.group(1).strip()
                    console.print(f"[yellow]Location:[/yellow] {location}")
                
                # Extract and show type
                type_match = re.search(r"<type>(.*?)</type>", response, re.DOTALL)
                if type_match:
                    dtype = type_match.group(1).strip()
                    console.print(f"[yellow]Type:[/yellow] {dtype}")
                
                # Extract and show answer
                answer_match = re.search(r"<answer>(.*?)</answer>", response, re.DOTALL)
                if answer_match:
                    answer = answer_match.group(1).strip()
                    console.print(f"[yellow]Answer:[/yellow] {answer}")
    
    def print_report(self) -> None:
        """Print validation report."""
        console.print("\n" + "=" * 70)
        console.print("[bold]Validation Report[/bold]")
        console.print("=" * 70)
        
        if self.errors:
            console.print(f"\n[red]✗ Found {len(self.errors)} errors:[/red]")
            for error in self.errors[:20]:  # Show first 20 errors
                console.print(f"  - {error}", style="red")
            if len(self.errors) > 20:
                console.print(f"  ... and {len(self.errors) - 20} more errors")
        else:
            console.print("\n[green]✓ No errors found[/green]")
        
        if self.warnings:
            console.print(f"\n[yellow]⚠ Found {len(self.warnings)} warnings:[/yellow]")
            for warning in self.warnings[:10]:  # Show first 10 warnings
                console.print(f"  - {warning}", style="yellow")
            if len(self.warnings) > 10:
                console.print(f"  ... and {len(self.warnings) - 10} more warnings")
        
        console.print()
    
    def validate(self) -> bool:
        """Run full validation."""
        if not self.load_data():
            return False
        
        self.validate_format()
        self.generate_statistics()
        self.show_examples()
        self.print_report()
        
        return len(self.errors) == 0


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate SFT training data")
    parser.add_argument(
        "data_file",
        nargs="?",
        default="data/mvtec_sft.jsonl",
        help="Path to JSONL data file (default: data/mvtec_sft.jsonl)",
    )
    
    args = parser.parse_args()
    
    console.print("[bold]SFT Data Validator[/bold]\n")
    
    validator = SFTDataValidator(args.data_file)
    success = validator.validate()
    
    if success:
        console.print("[green]✓ Validation passed![/green]")
        sys.exit(0)
    else:
        console.print("[red]✗ Validation failed[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()

