#!/usr/bin/env python3
"""
Generate search index from all question JSON files
"""

import json
import os
from collections import defaultdict
try:
    from tqdm import tqdm
except ImportError:
    # Fallback if tqdm not available
    def tqdm(iterable, **kwargs):
        return iterable

def generate_search_index():
    """
    Generate a unified search index from all question JSON files
    
    Returns:
        Tuple of (index, total_questions, total_files)
    """
    search_index = defaultdict(list)
    total_questions = 0
    total_files = 0
    
    print("🔍 Scanning for question JSON files...")
    
    # Find all question JSON files
    json_files = []
    for root, dirs, files in os.walk('./docs'):
        for file in files:
            if file.endswith('questions.json'):
                json_files.append(os.path.join(root, file))
    
    print(f"📚 Found {len(json_files)} question JSON files")
    
    # Process each file
    for json_file in tqdm(json_files, desc="📝 Processing files"):
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
                
            total_files += 1
            
            for question_data in data.get('questions', []):
                question_text = question_data.get('question', '')
                if not question_text:
                    continue
                    
                search_index[question_text].append({
                    'answer': question_data.get('answer', ''),
                    'quote': question_data.get('quote', ''),
                    'audience': question_data.get('audience', ''),
                    'source': data.get('source_article', ''),
                    'title': data.get('title', ''),
                    'url': data.get('source_url', ''),
                    'file_path': json_file,
                    'published': data.get('published', ''),
                    'author': data.get('author', ''),
                    'similarity_score': 0.0  # Will be populated during search
                })
                
                total_questions += 1
                
        except Exception as e:
            print(f"❌ Error processing {json_file}: {e}")
    
    # Save index
    index_path = 'question_search_index.json'
    with open(index_path, 'w') as f:
        json.dump(dict(search_index), f, indent=2)
    
    print(f"✅ Generated search index successfully!")
    print(f"   Files processed: {total_files}")
    print(f"   Questions indexed: {total_questions}")
    print(f"   Unique questions: {len(search_index)}")
    print(f"   Index saved to: {index_path}")
    print(f"   Index size: {os.path.getsize(index_path) / 1024:.1f} KB")
    
    return dict(search_index), total_questions, total_files

def analyze_index(index):
    """
    Analyze the generated index for insights
    """
    print("\n📊 Index Analysis:")
    
    # Question length distribution
    question_lengths = [len(q) for q in index.keys()]
    avg_length = sum(question_lengths) / len(question_lengths)
    print(f"   Average question length: {avg_length:.1f} characters")
    
    # Answer length distribution
    answer_lengths = []
    for question_data_list in index.values():
        for data in question_data_list:
            answer_lengths.append(len(data['answer']))
    
    avg_answer_length = sum(answer_lengths) / len(answer_lengths) if answer_lengths else 0
    print(f"   Average answer length: {avg_answer_length:.1f} characters")
    
    # Audience distribution
    audiences = defaultdict(int)
    for question_data_list in index.values():
        for data in question_data_list:
            audiences[data['audience']] += 1
    
    print(f"   Top 5 audiences:")
    for audience, count in sorted(audiences.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"     {count:4d} - {audience}")
    
    # Duplicate questions (same text, different sources)
    duplicates = sum(1 for q, data_list in index.items() if len(data_list) > 1)
    print(f"   Questions with multiple sources: {duplicates}")

if __name__ == "__main__":
    try:
        # Check if rapidfuzz is available for progress bar
        try:
            from tqdm import tqdm
        except ImportError:
            def tqdm(iterable, **kwargs):
                return iterable
        
        index, total_questions, total_files = generate_search_index()
        analyze_index(index)
        
    except KeyboardInterrupt:
        print("\n🛑 Operation cancelled by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()