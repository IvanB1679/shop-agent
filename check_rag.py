from agent.rag import search_knowledge


questions = [
    "Какие курсы связаны с Python?",
    "Что нужно знать перед курсом по машинному обучению?",
    "Когда покупатель может получить возврат?",
    "Когда выдают сертификат?"
]

for question in questions:
    print("Вопрос:", question)

    results = search_knowledge(question)

    if not results:
        print("Ничего не найдено.")
        continue

    for result in results:
        print(f"\nИсточник: {result['source']}")
        print(f"Релевантность: {result['score']}")
        print(result["text"])