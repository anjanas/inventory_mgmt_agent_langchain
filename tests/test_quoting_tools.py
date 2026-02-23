"""
Tests for quoting-related tools in tools.py:
- search_historical_quotes
- search_historical_quotes_tool
"""

from dotenv import load_dotenv

from src.project_starter import init_database, db_engine
from src.tools import search_historical_quotes, search_historical_quotes_tool


def main() -> None:
    """Basic smoke tests for quoting tools."""
    load_dotenv()

    # Ensure database is initialized
    print("Initializing database for quoting tool tests...")
    init_database(db_engine)

    # Test 1: Terms that may not match (edge case)
    test_terms_no_match = "parade, paper plates"
    print("\n" + "="*60)
    print("[Test 1] Testing with terms that may not match")
    print("="*60)
    print(f"\n[Test] search_historical_quotes (function) - terms: '{test_terms_no_match}'")
    try:
        result = search_historical_quotes(test_terms_no_match, limit=3)
        print(result[:500] if len(result) > 500 else result)
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes: {e}")

    print(f"\n[Test] search_historical_quotes_tool (StructuredTool) - terms: '{test_terms_no_match}'")
    try:
        result = search_historical_quotes_tool.invoke(
            {"search_terms": test_terms_no_match, "limit": 3}
        )
        print(result[:500] if len(result) > 500 else result)
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes_tool: {e}")

    # Test 2: Terms that should definitely match (from actual quote data)
    test_terms_with_match = "Photo paper, cardstock, meeting"
    print("\n" + "="*60)
    print("[Test 2] Testing with terms that should return matching quotes")
    print("="*60)
    print(f"\n[Test] search_historical_quotes (function) - terms: '{test_terms_with_match}'")
    try:
        result = search_historical_quotes(test_terms_with_match, limit=5)
        if "No matching quotes" in result:
            print(f"⚠️  No matches found: {result}")
        else:
            print("✅ Found matching quotes!")
            print(result[:1000] if len(result) > 1000 else result)
            # Count how many quotes were returned
            quote_count = result.count("Quote")
            print(f"\n📊 Total quotes returned: {quote_count}")
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes: {e}")

    print(f"\n[Test] search_historical_quotes_tool (StructuredTool) - terms: '{test_terms_with_match}'")
    try:
        result = search_historical_quotes_tool.invoke(
            {"search_terms": test_terms_with_match, "limit": 5}
        )
        if "No matching quotes" in result:
            print(f"⚠️  No matches found: {result}")
        else:
            print("✅ Found matching quotes!")
            print(result[:1000] if len(result) > 1000 else result)
            # Count how many quotes were returned
            quote_count = result.count("Quote")
            print(f"\n📊 Total quotes returned: {quote_count}")
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes_tool: {e}")

    # Test 3: Single term that should match
    test_single_term = "bulk order"
    print("\n" + "="*60)
    print("[Test 3] Testing with single search term")
    print("="*60)
    print(f"\n[Test] search_historical_quotes (function) - term: '{test_single_term}'")
    try:
        result = search_historical_quotes(test_single_term, limit=3)
        if "No matching quotes" in result:
            print(f"⚠️  No matches found: {result}")
        else:
            print("✅ Found matching quotes!")
            print(result[:800] if len(result) > 800 else result)
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes: {e}")

    # Test 4: Retrieval of small orders in historical quotes
    test_small_order_terms = "small order"
    print("\n" + "="*60)
    print("[Test 4] Retrieval of small orders in historical quotes")
    print("="*60)
    print(f"\n[Test] search_historical_quotes (function) - terms: '{test_small_order_terms}'")
    try:
        result = search_historical_quotes(test_small_order_terms, limit=5)
        if "No matching quotes" in result:
            print(f"⚠️  No matches found: {result}")
        else:
            print("✅ Found small order quotes!")
            print(result[:1200] if len(result) > 1200 else result)
            quote_count = result.count("Quote")
            print(f"\n📊 Small order quotes returned: {quote_count}")
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes: {e}")

    print(f"\n[Test] search_historical_quotes_tool (StructuredTool) - terms: '{test_small_order_terms}'")
    try:
        result = search_historical_quotes_tool.invoke(
            {"search_terms": test_small_order_terms, "limit": 5}
        )
        if "No matching quotes" in result:
            print(f"⚠️  No matches found: {result}")
        else:
            print("✅ Found small order quotes!")
            print(result[:1200] if len(result) > 1200 else result)
            quote_count = result.count("Quote")
            print(f"\n📊 Small order quotes returned: {quote_count}")
    except Exception as e:  # pragma: no cover
        print(f"Error in search_historical_quotes_tool: {e}")


if __name__ == "__main__":
    main()
