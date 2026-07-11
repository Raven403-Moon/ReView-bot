import discord
from discord import app_commands
import datetime  # 시간 표시를 위해 추가

# 테스트할 디스코드 서버(길드)의 ID를 입력해주세요 (숫자만)
MY_GUILD_ID = discord.Object(id=1522258750722015292) # 여기에 본인 서버 ID를 넣으세요!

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
    
    # 1. 리뷰를 예쁘게 보여줄 Embed(메시지 박스) 생성
    embed = discord.Embed(
        title="✨ 새로운 리뷰가 등록되었습니다!",
        description=f"**리뷰 내용**\n{리뷰작성}",
        color=0xFFD700, # 황금색 별 색상
        timestamp=datetime.datetime.now(datetime.timezone.utc) # 생성 시점에 현재 시간 바로 주입
    )
    
    # 유저의 프로필 닉네임과 프사를 상단에 배치
    embed.set_author(name=f"{user.display_name} 님의 리뷰", icon_url=user.display_avatar.url)
    
    # 별 개수 표시 추가
    embed.add_field(name="평점", value=f"{별개수.name} ({별개수.value}/5)", inline=False)

    # 2. 채널에 봇이 메시지를 직접 전송 (유저가 삭제/수정 불가)
    await interaction.channel.send(embed=embed)

    # 3. 명령어를 친 유저에게만 "등록 완료" 비밀 메시지 보내기 (다른 사람에겐 안 보임)
    await interaction.response.send_message("리뷰가 성공적으로 등록되었습니다!", ephemeral=True)

# 1단계에서 재발행한 안전한 봇 토큰을 입력하세요.
bot.run('MTUyNTQ4MTE5MDc4ODgyNTEzOA.Gh6UfF.bTNaEOLPPxdiS7DzkR9eCHazgDDZykjm7kt9Hw')