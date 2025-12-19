import json
import argparse
from typing import List
from dataclasses import dataclass


@dataclass
class MarkdownFile:
    """
    Represents a markdown file with its metadata and content.

    Attributes:
        filename: The name of the file
        content: The full content of the file
        route: The relative path to the file
    """
    filename: str
    content: str
    route: str

    def __str__(self):
        return f"MarkdownFile(filename='{self.filename}', route='{self.route}', content_length={len(self.content)})"

    def get_preview(self, max_chars: int = 100) -> str:
        """
        Returns a preview of the file content.

        Args:
            max_chars: Maximum number of characters to show

        Returns:
            A truncated preview of the content
        """
        if len(self.content) <= max_chars:
            return self.content
        return self.content[:max_chars] + "..."


def load_markdown_files(json_file: str) -> List[MarkdownFile]:
    """
    Loads markdown files data from a JSON file.

    Args:
        json_file: Path to the JSON file containing markdown data

    Returns:
        A list of MarkdownFile objects
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        markdown_files = []
        for item in data:
            md_file = MarkdownFile(
                filename=item['filename'],
                content=item['content'],
                route=item['route']
            )
            markdown_files.append(md_file)

        return markdown_files

    except FileNotFoundError:
        print(f"Error: File '{json_file}' not found")
        return []
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format - {str(e)}")
        return []
    except KeyError as e:
        print(f"Error: Missing required field {str(e)}")
        return []
    except Exception as e:
        print(f"Error: {str(e)}")
        return []


def main():
    parser = argparse.ArgumentParser(
        description='Load and display markdown files data from JSON'
    )
    parser.add_argument(
        'json_file',
        help='Path to the JSON file containing markdown data'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show full content of each file'
    )

    args = parser.parse_args()

    # Load the markdown files
    markdown_files = load_markdown_files(args.json_file)

    if not markdown_files:
        print("No markdown files loaded")
        return

    # Display the loaded files
    print(f"\n✓ Loaded {len(markdown_files)} markdown files\n")
    print("=" * 80)

    for idx, md_file in enumerate(markdown_files, 1):
        print(f"\n[{idx}] {md_file.filename}")
        print(f"    Route: {md_file.route}")
        print(f"    Content length: {len(md_file.content)} characters")

        if args.verbose:
            print(f"\n    Content:\n{'-' * 76}")
            print(f"    {md_file.content[:500]}...")
        else:
            print(f"    Preview: {md_file.get_preview(80)}")

        print("=" * 80)

    # Example: Access specific files
    print("\n\nExample usage:")
    print(f"  Total files: {len(markdown_files)}")
    print(f"  First file: {markdown_files[0].filename}")
    print(f"  First file route: {markdown_files[0].route}")


if __name__ == '__main__':
    main()
