#!/usr/bin/env python3
"""
Script to find duplicate questions and answers across JSON files
and analyze contextual differences.
"""

import json
import os
from collections import defaultdict
from typing import Dict, List, Tuple
import difflib

# Find all question JSON files
json_files = []
for root, dirs, files in os.walk('./docs'):
    for file in files:
        if file.endswith('questions.json'):
            json_files.append(os.path.join(root, file))

print(f"Found {len(json_files)} question JSON files")

# Load all questions
all_questions = []
file_questions = []

for json_file in json_files:
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
            source_file = data.get('source_article', 'unknown')
            title = data.get('title', 'unknown')
            
            for question_data in data.get('questions', []):
                question_text = question_data.get('question', '')
                answer = question_data.get('answer', '')
                audience = question_data.get('audience', '')
                quote = question_data.get('quote', '')
                
                all_questions.append({
                    'question': question_text,
                    'answer': answer,
                    'audience': audience,
                    'quote': quote,
                    'source_file': source_file,
                    'title': title,
                    'file_path': json_file
                })
                
            file_questions.append({
                'file_path': json_file,
                'source_file': source_file,
                'title': title,
                'questions': data.get('questions', [])
            })
                
    except Exception as e:
        print(f"Error reading {json_file}: {e}")

print(f"Loaded {len(all_questions)} total questions")

# Find exact duplicates by question text
exact_duplicates = defaultdict(list)
for i, q in enumerate(all_questions):
    exact_duplicates[q['question']].append(i)

# Find exact duplicates
exact_dup_groups = {q: indices for q, indices in exact_duplicates.items() if len(indices) > 1}

print(f"\n=== EXACT DUPLICATE QUESTIONS ===")
print(f"Found {len(exact_dup_groups)} groups of exact duplicate questions")

for question_text, indices in list(exact_dup_groups.items())[:5]:  # Show first 5
    print(f"\nQuestion: '{question_text[:80]}...'")
    print(f"Found in {len(indices)} different files:")
    
    for idx in indices:
        q = all_questions[idx]
        print(f"  - {q['title']}")
        print(f"    Source: {q['source_file']}")
        print(f"    Audience: {q['audience']}")
        print(f"    Answer preview: {q['answer'][:100]}...")
        print()

# Find similar questions using fuzzy matching
print(f"\n=== SIMILAR QUESTIONS (fuzzy matching) ===")

# Create a set of unique questions for comparison
unique_questions = []
seen_questions = set()

for q in all_questions:
    if q['question'] not in seen_questions:
        seen_questions.add(q['question'])
        unique_questions.append(q)

# Compare questions for similarity
similar_pairs = []
threshold = 0.8  # similarity threshold

for i in range(len(unique_questions)):
    for j in range(i + 1, len(unique_questions)):
        q1 = unique_questions[i]['question']
        q2 = unique_questions[j]['question']
        
        similarity = difflib.SequenceMatcher(None, q1, q2).ratio()
        
        if similarity > threshold:
            similar_pairs.append((
                similarity,
                unique_questions[i],
                unique_questions[j]
            ))

# Sort by similarity (highest first)
similar_pairs.sort(reverse=True, key=lambda x: x[0])

print(f"Found {len(similar_pairs)} similar question pairs (similarity > {threshold})")

# Show top 5 most similar pairs
for similarity, q1, q2 in similar_pairs[:5]:
    print(f"\nSimilarity: {similarity:.3f}")
    print(f"Question 1: '{q1['question'][:60]}...'")
    print(f"  From: {q1['title']}")
    print(f"  Audience: {q1['audience']}")
    print(f"  Answer: {q1['answer'][:80]}...")
    
    print(f"Question 2: '{q2['question'][:60]}...'")
    print(f"  From: {q2['title']}")
    print(f"  Audience: {q2['audience']}")
    print(f"  Answer: {q2['answer'][:80]}...")
    print()

# Analyze questions with same core but different answers
print(f"\n=== CONTEXTUAL VARIATIONS ===")
print("Questions that appear similar but have different answers based on context:")

# Group by question similarity and analyze answer differences
contextual_variations = []

for similarity, q1, q2 in similar_pairs[:10]:  # Check first 10 similar pairs
    if q1['answer'] != q2['answer']:
        # Calculate answer similarity
        answer_similarity = difflib.SequenceMatcher(None, q1['answer'], q2['answer']).ratio()
        
        if answer_similarity < 0.7:  # Significant difference in answers
            contextual_variations.append((
                similarity,
                answer_similarity,
                q1,
                q2
            ))

for i, (q_sim, a_sim, q1, q2) in enumerate(contextual_variations[:3]):  # Show top 3
    print(f"\nVariation {i+1}:")
    print(f"Question similarity: {q_sim:.3f}, Answer similarity: {a_sim:.3f}")
    print(f"\nQuestion 1: {q1['question']}")
    print(f"From: {q1['title']}")
    print(f"Audience: {q1['audience']}")
    print(f"Answer: {q1['answer'][:150]}...")
    
    print(f"\nQuestion 2: {q2['question']}")
    print(f"From: {q2['title']}")
    print(f"Audience: {q2['audience']}")
    print(f"Answer: {q2['answer'][:150]}...")
    print("-" * 80)

print(f"\n=== SUMMARY ===")
print(f"Total question JSON files: {len(json_files)}")
print(f"Total questions loaded: {len(all_questions)}")
print(f"Exact duplicate question groups: {len(exact_dup_groups)}")
print(f"Similar question pairs: {len(similar_pairs)}")
print(f"Contextual variations found: {len(contextual_variations)}")