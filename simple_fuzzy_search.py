#!/usr/bin/env python3
"""
Simple fuzzy search demo using the generated index
"""

import json
try:
    from rapidfuzz import fuzz, process
except ImportError:
    # Fallback to fuzzywuzzy if rapidfuzz not available
    try:
        from fuzzywuzzy import fuzz, process
    except ImportError:
        print("❌ Error: Neither rapidfuzz nor fuzzywuzzy available")
        print("   Install with: pip install rapidfuzz")
        exit(1)

def load_index(index_path='question_search_index.json'):
    """Load the search index"""
    with open(index_path) as f:
        return json.load(f)

def simple_fuzzy_search(index, query, threshold=80, limit=5):
    """
    Perform simple fuzzy search
    
    Args:
        index: Loaded search index
        query: User's search query
        threshold: Minimum similarity score (0-100)
        limit: Maximum results to return
        
    Returns:
        List of matches with similarity scores
    """
    questions = list(index.keys())
    
    # Perform fuzzy search
    results = process.extract(
        query,
        questions,
        scorer=fuzz.WRatio,
        score_cutoff=threshold,
        limit=limit
    )
    
    # Enhance results with full data
    enhanced_results = []
    for question_text, score in results:
        for question_data in index[question_text]:
            enhanced_data = question_data.copy()
            enhanced_data['question'] = question_text
            enhanced_data['similarity_score'] = score
            enhanced_results.append(enhanced_data)
    
    return enhanced_results

def demo_search():
    """Interactive demo of fuzzy search"""
    print("🔍 Fuzzy Search Demo")
    print("=" * 50)
    
    # Load index
    index = load_index()
    print(f"📚 Loaded {len(index)} questions")
    
    while True:
        print("\n📝 Enter your search query (or 'quit' to exit):")
        query = input(">> ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            break
            
        if not query:
            continue
        
        # Perform search
        results = simple_fuzzy_search(index, query)
        
        print(f"\n🎯 Found {len(results)} matches:")
        
        if len(results) == 0:
            print("   No matches found. Would fallback to API search.")
            continue
        
        # Show results
        for i, result in enumerate(results, 1):
            print(f"\n📋 Result {i} ({result['similarity_score']}% match):")
            print(f"   Question: {result['question']}")
            print(f"   From: {result['title']}")
            print(f"   Audience: {result['audience']}")
            print(f"   Answer: {result['answer'][:150]}...")
            print(f"   Source: {result['source']}")
            print(f"   URL: {result['url']}")
            
            if i < len(results):  # Don't show separator for last item
                print("-" * 60)
        
        # Show decision logic
        top_score = results[0]['similarity_score'] if results else 0
        
        print(f"\n🤖 Decision:")
        if top_score >= 95:
            print("   ✅ High confidence match - would show answer directly")
        elif top_score >= 85:
            print("   🤔 Good match - would show answer with 'see other options'")
        elif top_score >= 75:
            print("   ❓ Multiple/weaker matches - would show question picker")
        else:
            print("   ❌ Low confidence - would fallback to API search")

if __name__ == "__main__":
    try:
        demo_search()
        print("\n👋 Goodbye!")
    except KeyboardInterrupt:
        print("\n🛑 Search demo stopped")
    except ImportError as e:
        if 'rapidfuzz' in str(e):
            print("❌ Error: rapidfuzz library required for fuzzy search")
            print("   Install with: pip install rapidfuzz")
        else:
            print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()