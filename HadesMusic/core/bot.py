#
# Copyright (C) 2021-2022 by TeamYukki@Github, < https://github.com/TeamYukki >.
#
# This file is part of < https://github.com/TeamYukki/HadesMusicBot > project,
# and is released under the "GNU v3.0 License Agreement".
# Please see < https://github.com/TeamYukki/HadesMusicBot/blob/master/LICENSE >
#
# All rights reserved.

from pyrogram import Client
from pyrogram.types import BotCommand

import config

from ..logging import LOGGER


class HadesMusicBot(Client):
    def __init__(self):
        LOGGER(__name__).info(f"Starting Bot")
        super().__init__(
            "HadesMusicBot",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
        )

    async def start(self):
        await super().start()
        get_me = await self.get_me()
        self.username = get_me.username
        self.id = get_me.id
        if config.LOG_GROUP_ID:
            try:
                await self.send_message(config.LOG_GROUP_ID, "Bot Started")
            except Exception:
                LOGGER(__name__).warning(
                    "Bot cannot access LOG_GROUP_ID; continuing without logger-group notifications."
                )
        else:
            LOGGER(__name__).warning(
                "LOG_GROUP_ID is not configured; continuing without logger-group notifications."
            )
        if config.SET_CMDS == str(True):
            try:
                await self.set_bot_commands(
                    [
                        BotCommand("ping", "Check that bot is alive or dead"),
                        BotCommand("play", "Starts playing the requested song"),
                        BotCommand("skip", "Moves to the next track in queue"),
                        BotCommand("pause", "Pause the current playing song"),
                        BotCommand("resume", "Resume the paused song"),
                        BotCommand("end", "Clear the queue and leave voice chat"),
                        BotCommand("shuffle", "Randomly shuffles the queued playlist."),
                        BotCommand("playmode", "Allows you to change the default playmode for your chat"),
                        BotCommand("settings", "Open the settings of the music bot for your chat.")
                        ]
                    )
            except:
                pass
        else:
            pass
        if config.LOG_GROUP_ID:
            try:
                a = await self.get_chat_member(config.LOG_GROUP_ID, self.id)
                if a.status != "administrator":
                    LOGGER(__name__).warning(
                        "Bot is not an administrator in LOG_GROUP_ID; continuing."
                    )
            except Exception:
                LOGGER(__name__).warning(
                    "Unable to verify bot permissions in LOG_GROUP_ID; continuing."
                )
        if get_me.last_name:
            self.name = get_me.first_name + " " + get_me.last_name
        else:
            self.name = get_me.first_name
        LOGGER(__name__).info(f"MusicBot Started as {self.name}")
