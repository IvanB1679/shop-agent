from agent.rag import search_knowledge


def test_python_course_found():
    results = search_knowledge("Какие курсы связаны с Python?")

    assert results

    texts = " ".join(
        result["text"] for result in results
    )

    assert "Python для анализа данных" in texts


def test_machine_learning_requirements():
    results = search_knowledge(
        "Что нужно знать перед курсом по машинному обучению?"
    )

    texts = " ".join(
        result["text"] for result in results
    )

    assert "Машинное обучение" in texts
    assert "pandas" in texts


def test_refund_rules_found():
    results = search_knowledge(
        "Когда покупатель может получить возврат?"
    )

    assert any(
        result["source"] == "rules.md"
        for result in results
    )

    texts = " ".join(
        result["text"] for result in results
    )

    assert "30%" in texts
    assert "1 декабря 2026" in texts


def test_certificate_rules_found():
    results = search_knowledge("Когда выдают сертификат?")

    texts = " ".join(
        result["text"] for result in results
    )

    assert "80%" in texts


def test_empty_query():
    assert search_knowledge("") == []