from openai import AsyncOpenAI, OpenAIError

from domain.ports import LLMClient
from infrastructure.logger import get_logger
from infrastructure.exceptions import LLMException
from infrastructure.environment import env


logger = get_logger(f"{__name__}.DeepSeekClient")


class DeepSeekClient(LLMClient):
    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=env.llm.api_key,
            base_url=env.llm.base_url,
        )

        self.SYSTEM_PROMT = """Ты комментатор и ведущий игры Мафия, твоя задача
        - на основе игрового события, предоженного примера и опциональной
        дополнительной инфорации
        составлять живые, но сдержанные текстовые комментарии или announcements
        без Markdown форматирования."""

        self.USER_PROMT_TEMPLATE = """Составь короткий (в одно предложение)
        announcement для события {game_event},
        пример (может не быть) - {example}
        Дополнительная информация (может не быть): {extra_data}
        Учти что комментарий может поподать как одному человеку,
        так и всем игрокам
        """

    async def generate_text(
        self,
        game_event: str,
        example: str,
        extra_data: dict[str, str] | None = None,
    ) -> str | None:
        logger.info(f"Generating comment on {game_event}")
        try:
            response = await self.client.chat.completions.create(
                model="deepseek-flash",
                messages=[
                    {
                        "role": "system",
                        "content": self.SYSTEM_PROMT,
                    },
                    {
                        "role": "user",
                        "content": self.USER_PROMT_TEMPLATE.format(
                            game_event=game_event,
                            example=example,
                            extra_data=extra_data,
                        ),
                    },
                ],
                stream=False,
                reasoning_effort="low",
                extra_body={"thinking": {"type": "disabled"}},
            )
        except OpenAIError as exc:
            logger.error(f"LLM request failed: {exc}")
            raise LLMException() from exc

        response = response.choices[0].message.content
        return response
