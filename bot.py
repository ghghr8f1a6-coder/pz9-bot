import os
import discord
from aiohttp import web

# Токен автоматически подтянется из поля "Bot Token" на сайте Bothost!
DISCORD_TOKEN = os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN") or "ВСТАВЬТЕ_ТОКЕН_СЮДА_НА_ВСЯКИЙ_СЛУЧАЙ"
GUILD_ID = 123456789012345678  # Вставьте ID вашего сервера (ТОЛЬКО ЦИФРЫ, без кавычек!)
SECRET_KEY = "МойСекретныйКлюч123"  # Ваш придуманный ключ (как в Google Таблице)

intents = discord.Intents.default()
intents.members = True
client = discord.Client(intents=intents)

async def handle_home(request):
    return web.Response(text="Bothost PZ Bot is alive!")

async def handle_quiz(request):
    data = await request.json()
    if data.get("secret") != SECRET_KEY:
        return web.Response(status=403, text="Forbidden")

    discord_nick = data.get("discord_nick", "").strip().lower()
    login = data.get("login")
    password = data.get("password")
    passed = data.get("passed")

    guild = client.get_guild(GUILD_ID)
    if not guild:
        return web.Response(status=500, text="Server not found")

    member = discord.utils.find(
        lambda m: m.name.lower() == discord_nick or m.display_name.lower() == discord_nick,
        guild.members
    )

    if not member:
        print(f"Игрок '{discord_nick}' не найден на сервере")
        return web.Response(status=404, text=f"User '{discord_nick}' not found")

    try:
        if passed:
            await member.send(
                f"✅ **Поздравляем! Вы сдали тест на знание правил Project Zomboid!**\n\n"
                f"Ваши данные для входа:\n"
                f"**Логин:** `{login}`\n"
                f"**Пароль:** `{password}`"
            )
        else:
            await member.send(
                f"❌ **Тест не пройден.** Вы набрали меньше 80% правильных ответов.\n"
                f"Перечитайте правила и попробуйте снова!"
            )
        print(f"Сообщение успешно отправлено игроку {member.name}")
        return web.Response(status=200, text="OK")
    except discord.Forbidden:
        print(f"У игрока {member.name} закрыты ЛС")
        return web.Response(status=403, text="DMs closed by user")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle_home)
    app.router.add_post('/quiz', handle_quiz)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

@client.event
async def on_ready():
    print(f'Бот {client.user} успешно запущен и в сети!')
    await start_web_server()

client.run(DISCORD_TOKEN)
