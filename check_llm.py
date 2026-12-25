from agent.llm import ask_llm

if __name__ == "__main__":
    answer = ask_llm(
        "Ответь одним предложением: что такое ИИ-агент?"
    )
    print("Ответ модели:")
    print(answer)