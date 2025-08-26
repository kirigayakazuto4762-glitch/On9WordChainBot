import asyncio
import random
import time
from decimal import ROUND_HALF_UP, getcontext

from aiogram import executor, types
from periodic import Periodic

from on9wordchainbot import dp, loop, pool, session, bot
from on9wordchainbot.utils import send_admin_group
from on9wordchainbot.words import Words

random.seed(time.time())
getcontext().rounding = ROUND_HALF_UP


async def on_startup(_) -> None:
    # Notify admin group
    await send_admin_group("Bot starting.")

    # Set bot commands for private chats and groups
    private_commands = [
        types.BotCommand("help", "Show help"),
        types.BotCommand("gameinfo", "Game mode descriptions"),
        types.BotCommand("donate", "Donate"),
        types.BotCommand("feedback", "Send feedback to owner"),
        types.BotCommand("exists", "Check if a word exists"),
        types.BotCommand("reqaddword", "Request word addition"),
        types.BotCommand("ping", "Ping bot"),
    ]
    group_commands = [
        types.BotCommand("startclassic", "Start classic game"),
        types.BotCommand("starthard", "Start hard mode game"),
        types.BotCommand("startchaos", "Start chaos game"),
        types.BotCommand("startcfl", "Start chosen first letter"),
        types.BotCommand("startrfl", "Start random first letter"),
        types.BotCommand("startbl", "Start banned letters"),
        types.BotCommand("startrl", "Start required letter"),
        types.BotCommand("startelim", "Start elimination game"),
        types.BotCommand("startmelim", "Start mixed elimination"),
        types.BotCommand("join", "Join current game"),
        types.BotCommand("extend", "Extend join time"),
        types.BotCommand("addvp", "Add virtual player"),
        types.BotCommand("remvp", "Remove virtual player"),
        types.BotCommand("groupstats", "Group statistics"),
        types.BotCommand("exists", "Check a word"),
        types.BotCommand("reqaddword", "Request word addition"),
        types.BotCommand("ping", "Ping bot"),
    ]
    await bot.set_my_commands(private_commands, scope=types.BotCommandScopeAllPrivateChats())
    await bot.set_my_commands(group_commands, scope=types.BotCommandScopeAllGroupChats())

    await Words.update()

    # Update word list every 3 hours
    task = Periodic(3 * 60 * 60, Words.update)
    await task.start()


async def on_shutdown(_) -> None:
    await asyncio.gather(session.close(), pool.close())


def main() -> None:
    executor.start_polling(
        dp, loop=loop, on_startup=on_startup, on_shutdown=on_shutdown, skip_updates=True
    )


if __name__ == "__main__":
    main()
