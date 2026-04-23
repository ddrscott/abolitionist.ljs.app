# Fuzzy Search Implementation Plan

## Overview
Implement a hybrid search system that combines fuzzy matching against our curated question database with fallback to the existing search API for unmatched queries.

## System Architecture

```mermaid
graph TD
    A[User Query] --> B[Fuzzy Matching Engine]
    B -->|Exact/High Confidence Match| C[Return Canned Question + Answer]
    B -->|Multiple Matches| D[Show Question Picker]
    B -->|No Good Matches| E[Fallback to Search API]
    E --> F[Return API Results]
```

## Phase 1: Data Preparation

### 1.1 Create Unified Question Index
- **Input**: All `*questions.json` files
- **Output**: `question_search_index.json`
- **Format**:
```json
{
  "question_text": [
    {
      "answer": "...",
      "quote": "...", 
      "audience": "...",
      "source": "...",
      "title": "...",
      "url": "...",
      "file_path": "...",
      "similarity_score": 0.0
    }
  ]
}
```

### 1.2 Index Generation Script
```python
# generate_search_index.py
import json
import os
from collections import defaultdict

def generate_search_index():
    search_index = defaultdict(list)
    
    for root, dirs, files in os.walk('./docs'):
        for file in files:
            if file.endswith('questions.json'):
                try:
                    with open(os.path.join(root, file)) as f:
                        data = json.load(f)
                        
                    for q in data.get('questions', []):
                        search_index[q['question']].append({
                            'answer': q['answer'],
                            'quote': q['quote'],
                            'audience': q['audience'],
                            'source': data['source_article'],
                            'title': data['title'],
                            'url': data['source_url'],
                            'file_path': os.path.join(root, file),
                            'similarity_score': 0.0  # Will be populated during search
                        })
                except Exception as e:
                    print(f"Error processing {file}: {e}")
    
    with open('question_search_index.json', 'w') as f:
        json.dump(dict(search_index), f, indent=2)
    
    return len(search_index)

if __name__ == "__main__":
    count = generate_search_index()
    print(f"Generated search index with {count} unique questions")
```

## Phase 2: Fuzzy Matching Implementation

### 2.1 Fuzzy Matching Algorithm
```python
# search_engine.py
from rapidfuzz import fuzz, process
import json

class QuestionSearchEngine:
    def __init__(self, index_path='question_search_index.json'):
        with open(index_path) as f:
            self.index = json.load(f)
        self.questions = list(self.index.keys())
        
    def fuzzy_search(self, query, threshold=85, limit=5):
        """
        Perform fuzzy search on user query
        
        Args:
            query: User's search query
            threshold: Minimum similarity score (0-100)
            limit: Maximum results to return
            
        Returns:
            List of matches with similarity scores
        """
        # Use rapidfuzz for efficient fuzzy matching
        results = process.extract(
            query,
            self.questions,
            scorer=fuzz.WRatio,  # Weighted ratio for better results
            score_cutoff=threshold,
            limit=limit
        )
        
        # Enhance results with full question data
        enhanced_results = []
        for question_text, score in results:
            for question_data in self.index[question_text]:
                enhanced_data = question_data.copy()
                enhanced_data['similarity_score'] = score
                enhanced_data['question'] = question_text
                enhanced_results.append(enhanced_data)
        
        return enhanced_results
```

### 2.2 Matching Strategy

**Similarity Thresholds:**
- **95-100%**: Exact/near-exact match → Auto-select
- **85-94%**: High confidence match → Show as top suggestion
- **75-84%**: Possible match → Include in picker
- **<75%**: Low confidence → Fallback to API

**Matching Algorithms:**
- Primary: `fuzz.WRatio` (weighted ratio)
- Secondary: `fuzz.token_set_ratio` (for different word orders)
- Fallback: `fuzz.partial_ratio` (for partial matches)

## Phase 3: User Interface Flow

### 3.1 Search Result Handling Logic
```javascript
// Pseudocode for frontend logic
async function handleSearch(query) {
    // Step 1: Fuzzy search our question index
    const fuzzyResults = await fuzzySearch(query);
    
    if (fuzzyResults.length === 0) {
        // No matches - fallback to API
        return await searchAPI(query);
    }
    
    // Step 2: Determine best action based on results
    const topResult = fuzzyResults[0];
    
    if (topResult.similarity_score >= 95) {
        // High confidence - show answer directly
        return showCannedAnswer(topResult);
    }
    else if (topResult.similarity_score >= 85) {
        // Good match - show with option to see others
        return showAnswerWithOptions(topResult, fuzzyResults.slice(1));
    }
    else {
        // Multiple/weaker matches - show picker
        return showQuestionPicker(fuzzyResults);
    }
}
```

### 3.2 UI Components

**A. Direct Answer Display** (95%+ confidence)
```
┌─────────────────────────────────────────────────┐
│ Question: [User's original query]               │
│ Similarity: 98%                                  │
├─────────────────────────────────────────────────┤
│ Answer: [Detailed answer from our index]         │
│                                                 │
│ Quote: "[Direct quote from source]"              │
│                                                 │
│ Source: [Article title] ([URL])                  │
│ Audience: [Target audience]                      │
├─────────────────────────────────────────────────┤
│ [See Full Article]  [Ask Different Question]      │
└─────────────────────────────────────────────────┘
```

**B. Question Picker** (Multiple good matches)
```
┌─────────────────────────────────────────────────┐
│ We found multiple questions that might match:    │
├─────────────────────────────────────────────────┤
│ ✓ (92%) Why does Silberman call SB1728's use...  │
│   From: Remember Bullard's Claim...              │
│   Audience: Pastor or church leader...           │
├─────────────────────────────────────────────────┤
│   (89%) Why does Silberman call SB1728's use...  │
│   From: Senate Bill 1728 Fully Affirms...       │
│   Audience: Christian seeking biblical justice   │
├─────────────────────────────────────────────────┤
│ [None of these match - search all content]      │
└─────────────────────────────────────────────────┘
```

**C. API Fallback** (No good matches)
```
┌─────────────────────────────────────────────────┐
│ Searching all content for: [user query]          │
├─────────────────────────────────────────────────┤
│ [API search results...]                         │
│                                                 │
│ [Suggested related questions:]                   │
│ • Question 1 (82% match)                        │
│ • Question 2 (78% match)                        │
└─────────────────────────────────────────────────┘
```

## Phase 4: Performance Optimization

### 4.1 Index Optimization
- **Pre-compute embeddings** for semantic search
- **Create inverted index** for faster lookup
- **Cache frequent queries** with their results
- **Implement incremental updates** when new questions are added

### 4.2 Search Optimization
```python
# Optimized search with caching
from functools import lru_cache

class OptimizedSearchEngine(QuestionSearchEngine):
    def __init__(self):
        super().__init__()
        self.query_cache = {}
        
    @lru_cache(maxsize=1000)
    def cached_fuzzy_search(self, query, threshold=85, limit=5):
        return super().fuzzy_search(query, threshold, limit)
```

## Phase 5: Monitoring and Improvement

### 5.1 Analytics to Track
- **Match rates**: % of queries matched at different confidence levels
- **Fallback rates**: % requiring API fallback
- **User selections**: Which suggested questions users actually choose
- **Search satisfaction**: Time spent, bounce rates, follow-up queries

### 5.2 Continuous Improvement
- **Add new questions** based on common fallback queries
- **Adjust thresholds** based on user behavior data
- **Improve matching algorithms** using ML feedback
- **Expand index** with synonyms and variations

## Implementation Timeline

| Phase | Tasks | Estimated Time |
|-------|-------|----------------|
| 1 | Data preparation & index generation | 2-4 hours |
| 2 | Fuzzy matching implementation | 4-8 hours |
| 3 | UI integration & testing | 8-16 hours |
| 4 | Performance optimization | 4-8 hours |
| 5 | Monitoring setup & deployment | 2-4 hours |

## Technical Requirements

### Frontend
- JavaScript/TypeScript for search interface
- Fuzzy matching library (or API calls to backend)
- UI components for results display

### Backend
- Python with `rapidfuzz` library
- JSON index file storage
- API endpoint for search queries
- Caching mechanism

### Infrastructure
- Storage for search index (~5MB estimated)
- API endpoint for search queries
- Analytics tracking

## Success Metrics

1. **70%+ match rate** at ≥85% confidence threshold
2. **<15% fallback rate** to API search
3. **User satisfaction** (measured by engagement metrics)
4. **Performance** (<200ms response time for fuzzy search)

## Next Steps

1. ✅ Generate initial search index
2. ⬜ Implement fuzzy matching engine
3. ⬜ Create UI components
4. ⬜ Integrate with existing search API
5. ⬜ Set up monitoring and analytics
6. ⬜ Deploy and iterate based on user feedback

## Files to Create/Modify

```
📁 src/
├── search/
│   ├── generate_search_index.py      # Index generation
│   ├── search_engine.py             # Fuzzy matching logic
│   ├── search_api.py                # API integration
│   └── question_search_index.json   # Generated index
│
📁 web/
├── components/
│   ├── SearchBar.tsx                # Enhanced search input
│   ├── SearchResults.tsx            # Results display
│   └── QuestionPicker.tsx           # Multiple match picker
│
├── pages/
│   └── search.tsx                  # Main search page
│
📁 scripts/
└── update_search_index.sh          # Index update script
```

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Poor match quality | Start with conservative thresholds, adjust based on analytics |
| Performance issues | Implement caching, optimize algorithms, monitor response times |
| Index out of sync | Automated index regeneration on content changes |
| User confusion | Clear UI indicators of match confidence and fallback status |

This plan provides a comprehensive approach to implementing fuzzy search with intelligent fallback, giving users the best of both our curated question database and the full search API.