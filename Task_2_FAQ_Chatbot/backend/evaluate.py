"""Small labeled development check, not a full benchmark or accuracy claim."""
from services.faq_matcher import FAQMatcher

CASES = [
    ("What is artificial intelligence?", "ai_definition"),
    ("What is AI?", "ai_definition"),
    ("What is machine learning?", "ml_definition"),
    ("How can I start learning Python?", "python_learning"),
    ("How do I begin studying Python?", "python_learning"),
    ("What is a vector database?", "vector_database"),
    ("Why is my model good on training examples but poor on unseen data?", "overfitting"),
    ("Why should I isolate Python dependencies for each project?", "python_venv"),
    ("How are classification and regression different?", "regression_classification"),
    ("How does this chatbot work?", "chatbot_operation"),
    ("Where can I buy pizza?", None),
    ("Will it rain tomorrow?", None),
    ("How do I treat a broken arm?", None),
    ("Which Python course costs the least in my city?", None),
]


if __name__ == "__main__":
    bot = FAQMatcher()
    passed = 0
    for question, expected in CASES:
        result = bot.match(question)
        correct = result["faq_id"] == expected
        passed += int(correct)
        print(f"{'PASS' if correct else 'CHECK'} | {question}")
        print(f"  expected={expected}, actual={result['faq_id']}, similarity={result['similarity']}")
    print(f"\nDevelopment checks: {passed}/{len(CASES)}")
    print("Review CHECK cases before changing thresholds. These cases are not a held-out benchmark.")
