import logging

from .agent import agent


def main() -> None:
    logging.basicConfig(level=logging.WARNING)
    print("🌊 Coastal Guardian CLI (輸入 quit 退出)")
    print("-------------------------------")

    while True:
        prompt = input("You: ")
        if prompt.strip().lower() in {"quit", "exit"}:
            break
        try:
            response = agent.run(prompt)
            print("Bot:", response.text)
        except Exception as exc:
            print(f"查詢失敗：{exc}")


if __name__ == "__main__":
    main()
