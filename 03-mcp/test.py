from tools import fetch_page_as_markdown


if __name__ == "__main__":
    # Test with the example URL
    test_url = "https://github.com/alexeygrigorev/minsearch"
    print(f"Fetching markdown content from: {test_url}")
    print("=" * 60)

    result = fetch_page_as_markdown(test_url)

    print(result)
    print("=" * 60)
    print(f"Successfully fetched {len(result)} characters")
