import json
import argparse
from typing import List
from dataclasses import dataclass
import minsearch

from fastmcp import FastMCP
import requests


def load_markdown_files(json_file: str) : #-> List[MarkdownFile]:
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
            md_file = { #MarkdownFile(
                "filename":item['filename'],
                "content":item['content'],
                "route":item['route']
            }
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



documents = load_markdown_files("output.json")

index = minsearch.Index(
    text_fields=["filename", "content"], 
    #["question", "text", "section"],
    #keyword_fields=["course"]
)

index.fit(documents)


  # ✅ Agrega paréntesis
def min_search(query: str) -> str:

    filter_dict = {}#"course": "data-engineering-zoomcamp"}
    boost_dict = {}#"question": 3}

    results = index.search(query, filter_dict, boost_dict, num_results=5)

    #for result in results:
    #    print(json.dumps(result, indent=2))
    
    return json.dumps(results, indent=2)

if __name__ == "__main__":
    mcp.run()