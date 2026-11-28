#
# Copyright (C) 2021-2022 by TeamYukki@Github, < https://github.com/TeamYukki >.
#
# This file is part of < https://github.com/TeamYukki/HadesMusicBot > project,
# and is released under the "GNU v3.0 License Agreement".
# Please see < https://github.com/TeamYukki/HadesMusicBot/blob/master/LICENSE >
#
# All rights reserved.

import asyncio
import importlib

from pyrogram import idle
from pytgcalls.exceptions import NoActiveGroupCall

import config
from config import BANNED_USERS
from HadesMusic import LOGGER, app, userbot
from HadesMusic.core.call import HadesMusic
from HadesMusic.plugins import ALL_MODULES
from HadesMusic.utils.database import add_on, get_banned_users, get_gbanned

loop = asyncio.get_event_loop()


async def init():
    assistant_configured = any(
        [
            config.STRING1,
            config.STRING2,
            config.STRING3,
            config.STRING4,
            config.STRING5,
        ]
    )
    if not assistant_configured:
        LOGGER("HadesMusic").error(
            "No STRING_SESSION configured. Bot commands will stay online, but play/vplay require at least one assistant session."
        )
    if (
        not config.STRING1
        and not config.STRING2
        and not config.STRING3
        and not config.STRING4
        and not config.STRING5
    ):
        LOGGER("HadesMusic").warning(
            "Assistant startup skipped because no STRING_SESSION variable is set."
        )
    if (
        not config.SPOTIFY_CLIENT_ID
        and not config.SPOTIFY_CLIENT_SECRET
    ):
        LOGGER("HadesMusic").warning(
            "No Spotify Vars defined. Your bot won't be able to play spotify queries."
        )
    if config.LOG_GROUP_ID:
        await add_on(config.LOG)
    try:
        users = await get_gbanned()
        for user_id in users:
            BANNED_USERS.add(user_id)
        users = await get_banned_users()
        for user_id in users:
            BANNED_USERS.add(user_id)
    except:
        pass
    await app.start()
    for all_module in ALL_MODULES:
        importlib.import_module("HadesMusic.plugins" + all_module)
    LOGGER("HadesMusic.plugins").info(
        "Successfully Imported Modules "
    )
    if assistant_configured:
        await userbot.start()
        await HadesMusic.start()
    if assistant_configured and config.LOG_GROUP_ID:
        try:
            await HadesMusic.stream_call(
                "http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4"
            )
        except NoActiveGroupCall:
            LOGGER("HadesMusic").warning(
                "LOG_GROUP_ID has no active voice chat; skipping logger-group health probe."
            )
        except Exception as exc:
            LOGGER("HadesMusic").warning(
                f"Logger-group health probe skipped: {exc}"
            )
    if assistant_configured:
        await HadesMusic.decorators()
    LOGGER("HadesMusic").info(
        "HadesMusic bot started successfully%s."
        % (" with assistant playback enabled" if assistant_configured else " without assistant playback")
    )
    await idle()


if __name__ == "__main__":
    loop.run_until_complete(init())
    LOGGER("HadesMusic").info("Stopping HadesMusic Bot! Goodbye")
