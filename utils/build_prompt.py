from langchain.messages import HumanMessage


def build_user_message(
    prompt: str
) -> HumanMessage:
    return HumanMessage(
        content=[
            {
                "type": "text",
                "text": (
                    "User Request:\n"
                    f"{prompt.strip()}\n\n"
                ),
            }
        ]
    )

