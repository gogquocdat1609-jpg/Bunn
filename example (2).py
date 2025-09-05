# bot_discord_economy.py
# Code hoàn chỉnh cho bot Discord Economy - Chạy được trên Python Code Pad và Python 3IDE

import discord
from discord.ext import commands
import random
import asyncio
import datetime
import json
import os
from typing import Dict, List, Optional

# ==================== CẤU HÌNH BOT ====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix='>', intents=intents, help_command=None)

# ==================== LƯU TRỮ DỮ LIỆU ====================
user_data = {}
shop_items = {
    "shield": {"price": 500, "duration": 5, "name": "🛡️ Khiên bảo vệ (5 phút)"},
    "workbot": {"price": 2000, "duration": 60, "name": "🤖 Workbot cơ bản (1 giờ)"},
    "ring": {"price": 5000, "duration": 0, "name": "💍 Nhẫn cầu hôn"},
    "house": {"price": 10000, "duration": 0, "name": "🏠 Nhà sang trọng"}
}

# ==================== HÀM TIỆN ÍCH ====================
def get_user_data(user_id: int) -> Dict:
    """Lấy dữ liệu người dùng"""
    if user_id not in user_data:
        user_data[user_id] = {
            'balance': 0,
            'total_earned': 0,
            'last_daily': None,
            'daily_streak': 0,
            'last_work': None,
            'inventory': {},
            'protection': None,
            'married_to': None,
            'children': [],
            'parents': []
        }
    return user_data[user_id]

def format_money(amount: int) -> str:
    """Định dạng số tiền"""
    return f"${amount:,}"

def is_protected(user_id: int) -> bool:
    """Kiểm tra bảo vệ"""
    data = get_user_data(user_id)
    if data['protection'] and datetime.datetime.now() < datetime.datetime.fromisoformat(data['protection']):
        return True
    return False

# ==================== SỰ KIỆN BOT ====================
@bot.event
async def on_ready():
    print(f'✅ {bot.user} đã kết nối thành công!')
    print(f'📊 Đang kết nối đến {len(bot.guilds)} server')
    await bot.change_presence(activity=discord.Game(name=">help | Economy Bot"))

@bot.event
async def on_command_error(ctx, error):
    """Xử lý lỗi command"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send('❌ Lệnh không tồn tại! Gõ `>help` để xem danh sách lệnh')
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send('❌ Thiếu tham số! Vui lòng kiểm tra lại cú pháp')
    elif isinstance(error, commands.BadArgument):
        await ctx.send('❌ Tham số không hợp lệ!')
    else:
        await ctx.send(f'❌ Có lỗi xảy ra: {str(error)}')

# ==================== LỆNH ECONOMY ====================
@bot.command()
async def daily(ctx):
    """Nhận thưởng hàng ngày - >daily"""
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    now = datetime.datetime.now()
    if data['last_daily']:
        last_daily = datetime.datetime.fromisoformat(data['last_daily'])
        if (now - last_daily).days < 1:
            next_daily = last_daily + datetime.timedelta(days=1)
            remaining = next_daily - now
            hours, remainder = divmod(remaining.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            await ctx.send(f"⏰ Bạn đã nhận thưởng hôm nay rồi! Thử lại sau {hours} giờ {minutes} phút.")
            return
        
        streak = data['daily_streak'] + 1 if (now - last_daily).days == 1 else 1
    else:
        streak = 1
    
    base_reward = 500
    bonus = min(streak * 100, 2000)
    total_reward = base_reward + bonus
    
    data['balance'] += total_reward
    data['total_earned'] += total_reward
    data['last_daily'] = now.isoformat()
    data['daily_streak'] = streak
    
    await ctx.send(
        f"🎉 **{ctx.author.mention} nhận daily reward!**\n"
        f"💰 Tiền thưởng: {format_money(total_reward)}\n"
        f"🔥 Chuỗi ngày: {streak}\n"
        f"💵 Số dư: {format_money(data['balance'])}"
    )

@bot.command()
async def work(ctx):
    """Làm việc kiếm tiền - >work"""
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    now = datetime.datetime.now()
    if data['last_work']:
        last_work = datetime.datetime.fromisoformat(data['last_work'])
        if (now - last_work).seconds < 300:  # 5 phút cooldown
            remaining = 300 - (now - last_work).seconds
            minutes, seconds = divmod(remaining, 60)
            await ctx.send(f"⏰ Phải chờ {minutes} phút {seconds} giây nữa mới làm việc được!")
            return
    
    jobs = [
        ("👨‍💻 Lập trình viên", 300, 600),
        ("👨‍🍳 Đầu bếp", 200, 400),
        ("👨‍⚕️ Bác sĩ", 400, 800),
        ("👨‍🏫 Giáo viên", 250, 500),
        ("🎥 Streamer", 100, 1000),
        ("🚗 Tài xế", 150, 350),
        ("👮‍♂️ Bảo vệ", 180, 400)
    ]
    
    job, min_earn, max_earn = random.choice(jobs)
    earnings = random.randint(min_earn, max_earn)
    
    data['balance'] += earnings
    data['total_earned'] += earnings
    data['last_work'] = now.isoformat()
    
    await ctx.send(
        f"💼 **{ctx.author.mention} đi làm!**\n"
        f"🏢 Công việc: {job}\n"
        f"💰 Thu nhập: {format_money(earnings)}\n"
        f"💵 Số dư: {format_money(data['balance'])}"
    )

@bot.command()
async def maths(ctx):
    """Giải toán kiếm tiền - >maths"""
    difficulty = random.choice(["dễ", "trung bình", "khó"])
    
    if difficulty == "dễ":
        a, b = random.randint(10, 50), random.randint(10, 50)
        answer = a + b
        problem = f"{a} + {b}"
        time_limit = 10
        reward_range = (300, 500)
    elif difficulty == "trung bình":
        a, b = random.randint(50, 100), random.randint(50, 100)
        answer = a + b
        problem = f"{a} + {b}"
        time_limit = 15
        reward_range = (400, 600)
    else:
        a, b, c = random.randint(20, 50), random.randint(20, 50), random.randint(1, 20)
        answer = a * b - c
        problem = f"{a} × {b} - {c}"
        time_limit = 20
        reward_range = (500, 800)
    
    await ctx.send(
        f"🧮 **{ctx.author.mention} giải toán ({difficulty})!**\n"
        f"📝 Bài toán: `{problem}`\n"
        f"⏰ Thời gian: {time_limit} giây\n"
        f"💡 Trả lời bằng số!"
    )
    
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel
    
    try:
        msg = await bot.wait_for('message', timeout=time_limit, check=check)
        
        try:
            user_answer = int(msg.content.strip())
            if user_answer == answer:
                reward = random.randint(*reward_range)
                user_id = ctx.author.id
                data = get_user_data(user_id)
                data['balance'] += reward
                data['total_earned'] += reward
                
                await ctx.send(
                    f"✅ **Chính xác!**\n"
                    f"💰 Nhận thưởng: {format_money(reward)}\n"
                    f"💵 Số dư: {format_money(data['balance'])}"
                )
            else:
                await ctx.send(f"❌ **Sai rồi!** Đáp án là: `{answer}`")
        except ValueError:
            await ctx.send("❌ Vui lòng nhập số!")
            
    except asyncio.TimeoutError:
        await ctx.send(f"⏰ **Hết giờ!** Đáp án là: `{answer}`")

@bot.command()
async def cf(ctx, amount: int):
    """Coin flip 50/50 - >cf [số tiền]"""
    if amount <= 0:
        await ctx.send("❌ Số tiền phải lớn hơn 0!")
        return
    
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    if amount > data['balance']:
        await ctx.send("❌ Bạn không đủ tiền!")
        return
    
    # 50% cơ hội thắng
    if random.random() < 0.5:
        data['balance'] += amount
        data['total_earned'] += amount
        await ctx.send(
            f"🎉 **{ctx.author.mention} thắng!**\n"
            f"💰 Nhận được: {format_money(amount)}\n"
            f"💵 Số dư: {format_money(data['balance'])}"
        )
    else:
        data['balance'] -= amount
        await ctx.send(
            f"😢 **{ctx.author.mention} thua!**\n"
            f"💸 Mất: {format_money(amount)}\n"
            f"💵 Số dư: {format_money(data['balance'])}"
        )

# ==================== LỆNH PROFILE ====================
@bot.command()
async def bal(ctx, member: discord.Member = None):
    """Xem số dư - >bal [@user]"""
    member = member or ctx.author
    user_id = member.id
    data = get_user_data(user_id)
    
    await ctx.send(
        f"💰 **Thông tin tài khoản**\n"
        f"👤 Người dùng: {member.mention}\n"
        f"💵 Số dư: {format_money(data['balance'])}\n"
        f"🏆 Tổng kiếm được: {format_money(data['total_earned'])}\n"
        f"🔥 Chuỗi daily: {data['daily_streak']} ngày"
    )

@bot.command()
async def lb(ctx, page: int = 1):
    """Bảng xếp hạng - >lb [trang]"""
    if not user_data:
        await ctx.send("📊 Chưa có dữ liệu xếp hạng!")
        return
    
    # Sắp xếp theo số dư
    sorted_users = sorted(user_data.items(), key=lambda x: x[1]['balance'], reverse=True)
    
    items_per_page = 10
    start_idx = (page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    page_users = sorted_users[start_idx:end_idx]
    
    if not page_users:
        await ctx.send("❌ Trang không tồn tại!")
        return
    
    leaderboard = "🏆 **BẢNG XẾP HẠNG** 🏆\n\n"
    
    for i, (user_id, data) in enumerate(page_users, start_idx + 1):
        try:
            user = await bot.fetch_user(user_id)
            username = user.name
        except:
            username = f"User_{user_id}"
        
        leaderboard += f"{i}. {username}: {format_money(data['balance'])}\n"
    
    total_pages = (len(sorted_users) + items_per_page - 1) // items_per_page
    leaderboard += f"\n📄 Trang {page}/{total_pages}"
    
    await ctx.send(leaderboard)

# ==================== LỆNH REACTION ====================
@bot.command()
async def rob(ctx, member: discord.Member):
    """Cướp tiền - >rob @user"""
    if member == ctx.author:
        await ctx.send("❌ Bạn không thể cướp chính mình!")
        return
    
    robber_id = ctx.author.id
    victim_id = member.id
    
    # Kiểm tra bảo vệ
    if is_protected(victim_id):
        await ctx.send(f"⛔ {member.mention} đang được bảo vệ, không thể cướp!")
        return
    
    robber_data = get_user_data(robber_id)
    victim_data = get_user_data(victim_id)
    
    if victim_data['balance'] < 100:
        await ctx.send(f"❌ {member.mention} không có đủ tiền để cướp!")
        return
    
    # 30% cơ hội thành công
    if random.random() < 0.3:
        amount = random.randint(100, min(500, victim_data['balance']))
        robber_data['balance'] += amount
        victim_data['balance'] -= amount
        
        await ctx.send(
            f"💰 **{ctx.author.mention} cướp thành công!**\n"
            f"🎯 Nạn nhân: {member.mention}\n"
            f"💸 Số tiền: {format_money(amount)}\n"
            f"💵 Số dư mới: {format_money(robber_data['balance'])}"
        )
    else:
        # Phạt nếu thất bại
        fine = random.randint(100, 300)
        if robber_data['balance'] >= fine:
            robber_data['balance'] -= fine
            await ctx.send(
                f"🚔 **{ctx.author.mention} cướp thất bại!**\n"
                f"💸 Bị phạt: {format_money(fine)}\n"
                f"💵 Số dư: {format_money(robber_data['balance'])}"
            )
        else:
            await ctx.send(
                f"🚔 **{ctx.author.mention} cướp thất bại!**\n"
                f"😅 May mắn là bạn không đủ tiền để bị phạt!"
            )

@bot.command()
async def protect(ctx, minutes: int = 5):
    """Mua bảo vệ - >protect [phút]"""
    if minutes < 1 or minutes > 60:
        await ctx.send("❌ Thời gian bảo vệ phải từ 1-60 phút!")
        return
    
    cost = minutes * 100
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    if data['balance'] < cost:
        await ctx.send("❌ Bạn không đủ tiền!")
        return
    
    data['balance'] -= cost
    expiry = datetime.datetime.now() + datetime.timedelta(minutes=minutes)
    data['protection'] = expiry.isoformat()
    
    await ctx.send(
        f"🛡️ **{ctx.author.mention} đã mua bảo vệ!**\n"
        f"⏰ Thời gian: {minutes} phút\n"
        f"💸 Chi phí: {format_money(cost)}\n"
        f"💵 Số dư: {format_money(data['balance'])}"
    )

# ==================== LỆNH SHOP & INVENTORY ====================
@bot.command()
async def shop(ctx):
    """Xem cửa hàng - >shop"""
    shop_text = "🛒 **CỬA HÀNG** 🛒\n\n"
    
    for item_id, item_info in shop_items.items():
        shop_text += f"{item_info['name']}: {format_money(item_info['price'])}\n"
    
    shop_text += "\n💡 Mua đồ bằng lệnh: `>buy [tên vật phẩm]`"
    await ctx.send(shop_text)

@bot.command()
async def buy(ctx, item: str):
    """Mua vật phẩm - >buy [tên vật phẩm]"""
    item = item.lower()
    if item not in shop_items:
        await ctx.send("❌ Vật phẩm không tồn tại! Gõ `>shop` để xem danh sách.")
        return
    
    item_info = shop_items[item]
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    if data['balance'] < item_info['price']:
        await ctx.send("❌ Bạn không đủ tiền!")
        return
    
    data['balance'] -= item_info['price']
    
    # Thêm vào inventory
    if item in data['inventory']:
        data['inventory'][item] += 1
    else:
        data['inventory'][item] = 1
    
    # Áp dụng effect nếu có
    if item == "shield":
        expiry = datetime.datetime.now() + datetime.timedelta(minutes=item_info['duration'])
        data['protection'] = expiry.isoformat()
    
    await ctx.send(
        f"🛍️ **{ctx.author.mention} mua thành công!**\n"
        f"📦 Vật phẩm: {item_info['name']}\n"
        f"💸 Giá: {format_money(item_info['price'])}\n"
        f"💵 Số dư: {format_money(data['balance'])}"
    )

@bot.command()
async def inventory(ctx):
    """Xem túi đồ - >inventory"""
    user_id = ctx.author.id
    data = get_user_data(user_id)
    
    if not data['inventory']:
        await ctx.send("🎒 Túi đồ trống trơn! Gõ `>shop` để mua đồ.")
        return
    
    inv_text = "🎒 **TÚI ĐỒ** 🎒\n\n"
    for item, quantity in data['inventory'].items():
        if item in shop_items:
            inv_text += f"{shop_items[item]['name']}: {quantity} cái\n"
        else:
            inv_text += f"{item}: {quantity} cái\n"
    
    await ctx.send(inv_text)

# ==================== LỆNH FUN ====================
@bot.command()
async def marry(ctx, member: discord.Member):
    """Cầu hôn - >marry @user"""
    if member == ctx.author:
        await ctx.send("❌ Bạn không thể cưới chính mình!")
        return
    
    user_id = ctx.author.id
    target_id = member.id
    
    user_data_obj = get_user_data(user_id)
    target_data = get_user_data(target_id)
    
    if user_data_obj['married_to']:
        await ctx.send("❌ Bạn đã kết hôn rồi!")
        return
    
    if target_data['married_to']:
        await ctx.send(f"❌ {member.mention} đã kết hôn rồi!")
        return
    
    # Kiểm tra có nhẫn không
    if user_data_obj['inventory'].get('ring', 0) < 1:
        await ctx.send("❌ Bạn cần mua nhẫn (💍) để cầu hôn! Gõ `>shop`")
        return
    
    await ctx.send(
        f"💍 **{ctx.author.mention} đã cầu hôn {member.mention}!**\n"
        f"💖 Gõ `>accept` để chấp nhận hoặc `>reject` để từ chối!\n"
        f"⏰ Thời gian: 30 giây"
    )
    
    def check(m):
        return m.author == member and m.channel == ctx.channel and m.content.lower() in ['>accept', '>reject']
    
    try:
        msg = await bot.wait_for('message', timeout=30.0, check=check)
        
        if msg.content.lower() == '>accept':
            user_data_obj['married_to'] = target_id
            target_data['married_to'] = user_id
            user_data_obj['inventory']['ring'] -= 1  # Trừ nhẫn
            
            await ctx.send(
                f"🎉 **Chúc mừng!**\n"
                f"👰 {ctx.author.mention} và 🤵 {member.mention} đã kết hôn!\n"
                f"💕 Chúc hai bạn hạnh phúc!"
            )
        else:
            await ctx.send(f"😢 {member.mention} đã từ chối lời cầu hôn...")
            
    except asyncio.TimeoutError:
        await ctx.send("⏰ Hết thời gian chờ phản hồi!")

# ==================== LỆNH HỖ TRỢ ====================
@bot.command()
async def help(ctx):
    """Xem trợ giúp - >help"""
    help_text = """
🎮 **BOT ECONOMY - TRỢ GIÚP** 🎮

💰 **LỆNH ECONOMY:**
>daily - Nhận thưởng hàng ngày
>work - Làm việc kiếm tiền
>maths - Giải toán kiếm tiền
>cf [số tiền] - Coin flip 50/50

📊 **LỆNH PROFILE:**
>bal [@user] - Xem số dư
>lb [trang] - Bảng xếp hạng

⚔️ **LỆNH TƯƠNG TÁC:**
>rob @user - Cướp tiền người khác
>protect [phút] - Mua bảo vệ

🛒 **LỆNH SHOP:**
>shop - Xem cửa hàng
>buy [tên vật phẩm] - Mua đồ
>inventory - Xem túi đồ

💖 **LỆNH FUN:**
>marry @user - Cầu hôn
>familytree [@user] - Xem gia phả

❓ **HỖ TRỢ:**
>help - Xem trợ giúp này

💡 **TIP:** Dùng `>help [lệnh]` để xem chi tiết lệnh
"""
    await ctx.send(help_text)

# ==================== CHẠY BOT ====================
def main():
    """Hàm chính chạy bot"""
    print("🔄 Đang khởi động bot...")
    print("💡 Lưu ý: Bot sẽ ngừng hoạt động khi tắt app")
    print("🔑 Đảm bảo bạn đã thay thế TOKEN thật!")
    
    try:
        # THAY THẾ TOKEN CỦA BẠN Ở ĐÂY
        TOKEN = "MTQxMzQ1OTQ3Mjc4OTAxNjYxNg.GIZ9ss.RT5AJmZROMzL5QWaGwCROuulm0xluuMnWxAMdA"
        bot.run(TOKEN)
    except discord.LoginFailure:
        print("❌ Token không hợp lệ! Vui lòng kiểm tra lại.")
    except Exception as e:
        print(f"❌ Lỗi: {e}")

if __name__ == "__main__":
    main()