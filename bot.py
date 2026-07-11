import os
import asyncio
from aiohttp import web
import discord
from discord import app_commands
import datetime

# 테스트할 디스코드 서버(길드)의 ID (숫자만)
MY_GUILD_ID = discord.Object(id=1522258750722015292)

# ========================================================
# 1. Render 포트 체크 통과용 미니 웹 서버 설정
# ========================================================
async def handle(request):
    return web.Response(text="Bot is running smoothly!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Render가 주는 PORT 환경변수를 읽고, 없으면 8080을 씁니다.
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"[Render] 웹 서버가 {port}번 포트에서 시작되었습니다.")

# ========================================================
# 2. 디스코드 봇 설정 (기존 코드 유지)
# ========================================================
class MyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.tree.copy_global_to(guild=MY_GUILD_ID)
        await self.tree.sync(guild=MY_GUILD_ID)

bot = MyBot()

@bot.event
async def on_ready():
    print(f'{bot.user.name} 리뷰 봇이 성공적으로 로그인했습니다!')

# /리뷰 명령어 정의
@bot.tree.command(name="리뷰", description="서버에 리뷰를 남깁니다.")
@app_commands.describe(
    별개수="별 개수를 선택해주세요 (1~5개)",
    리뷰작성="리뷰 내용을 입력해주세요."
)
@app_commands.choices(별개수=[
    app_commands.Choice(name="⭐", value=1),
    app_commands.Choice(name="⭐⭐", value=2),
    app_commands.Choice(name="⭐⭐⭐", value=3),
    app_commands.Choice(name="⭐⭐⭐⭐", value=4),
    app_commands.Choice(name="⭐⭐⭐⭐⭐", value=5),
])
async def review(interaction: discord.Interaction, 별개수: app_commands.Choice[int], 리뷰작성: str):
    user = interaction.user
    
    # 1. 리뷰를 예쁘게 보여줄 Embed 생성
    embed = discord.Embed(
        title="✨ 새로운 리뷰가 등록되었습니다!",
        description=f"**리뷰 내용**\n{리뷰작성}",
        color=0xFFD700, 
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    
    embed.set_author(name=f"{user.display_name} 님의 리뷰", icon_url=user.display_avatar.url)
    embed.add_field(name="평점", value=f"{별개수.name} ({별개수.value}/5)", inline=False)

    # 2. 채널에 전송
    await interaction.channel.send(embed=embed)

    # 3. 비밀 메시지 전송
    await interaction.response.send_message("리뷰가 성공적으로 등록되었습니다!", ephemeral=True)

# ========================================================
# 3. 웹 서버와 디스코드 봇을 동시에 실행하는 메인 함수
# ========================================================
async def main():
    # Render의 포트 스캔을 통과시키기 위해 웹 서버를 먼저 실행합니다.
    await start_web_server()
    
    # 디스코드 봇을 실행합니다.
    async with bot:
        # 안전을 위해 토큰을 Render 환경 변수(Environment Variables)에 DISCORD_TOKEN으로 넣는 것을 추천합니다.
        # 일단은 기존에 작성하신 토큰을 그대로 유지해 두었습니다.
        token = os.environ.get("DISCORD_TOKEN", "MTUyNTQ4MTE5MDc4ODgyNTEzOA.Gh6UfF.bTNaEOLPPxdiS7DzkR9eCHazgDDZykjm7kt9Hw")
        await bot.start(token)

if __name__ == "__main__":
    # 기존 bot.run() 대신 asyncio를 통해 main()을 실행합니다.
    asyncio.run(main())