from enum import StrEnum


class PlayerStatus(StrEnum):
    RAIDED = "Raided"  # by mafia
    ASSAULTED = "Assaulted"  # by maniac
    HEALED = "Healed"  # by doctor
    DISABLED = "Disabled"  # by prostitute

    HEALED_PREV = "HealedPrev"  # for doctor check
    DISABLED_PREV = "DisabledPrev"  # for prostitute check

    ACTED = "Acted"  # if role action performed

    UNTARGETABLE = "Untargetable"
