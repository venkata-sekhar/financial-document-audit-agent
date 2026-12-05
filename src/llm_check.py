from langchain_ollama import ChatOllama


def main():

    llm = ChatOllama(
        model="llama3:latest",
        temperature=0
    )

    response = llm.invoke(
        "Explain what financial auditing means in simple English."
    )

    print(response.content)


if __name__ == "__main__":
    main()