from uuid import UUID

from presentation.http.base_dto import BaseDTO


class GameTargetAction(BaseDTO):
    target_id: UUID
