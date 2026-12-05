from infrastructure.logger import get_logger
from infrastructure.exceptions import LLMException
from infrastructure.llm_client.deep_seek_client import DeepSeekClient


logger = get_logger(f"{__name__}.CommentatorService")


class CommentatorService:
    def __init__(self, llm_client: DeepSeekClient) -> None:
        self._llm_client = llm_client

    async def comment(
        self,
        game_event: str,
        example: str,
        extra_data: dict[str, str] | None = None,
    ):
        logger.info(f"Commenting on {game_event}")
        try:
            comment = await self._llm_client.generate_text(
                game_event, example, extra_data
            )
        except LLMException as exc:
            logger.error(f"LLM failed, using fallback text: {exc}")
            return game_event

        return comment or game_event
