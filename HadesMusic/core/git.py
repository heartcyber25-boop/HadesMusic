#
# Copyright (C) 2021-2022 by TeamYukki@Github, < https://github.com/TeamYukki >.
#
# This file is part of < https://github.com/TeamYukki/HadesMusicBot > project,
# and is released under the "GNU v3.0 License Agreement".
#

import logging
import os

from ..logging import LOGGER


# Updating or installing dependencies while importing the bot made Railway
# startup hang before Pyrogram could register any handlers. Deployments already
# build from the checked-out repository and requirements.txt, so updates are
# deliberately opt-in now.
def git():
    if os.getenv("ENABLE_RUNTIME_GIT_UPDATE", "false").lower() != "true":
        LOGGER(__name__).info(
            "Runtime Git updater disabled; using the deployed HadesMusic code."
        )
        return

    LOGGER(__name__).warning(
        "ENABLE_RUNTIME_GIT_UPDATE is enabled, but runtime updates are not supported in the deployed container."
    )
