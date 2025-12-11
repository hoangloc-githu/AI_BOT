import os
from main import bot

GIF_URL = "https://www.icegif.com/wp-content/uploads/2024/08/anime-icegif-7.gif"

# Hàm lấy danh sách lệnh trong thư mục commands
def get_all_commands():
    folder = "commands"
    commands_list = []

    for file in os.listdir(folder):
        if file.endswith(".py") and file not in ["__init__.py", "start.py"]:
            cmd_name = file.replace(".py", "")
            commands_list.append(f"/{cmd_name}")

    return sorted(commands_list)


@bot.message_handler(commands=['start'])
def start_bot(message):
    commands_text = "\n".join([f"╠ <b>{cmd}</b>" for cmd in get_all_commands()])

    caption = f"""
🌸 <b>Chào mừng bạn đến với Bot 36 thanh hoá mãi đỉnh</b> 🌸
━━━━━━━━━━━━━━━━━━
🤖 Bot đa chức năng giúp bạn:
• Tra cứu thông tin
• Tải video / ảnh
• Check tài khoản
• Làm QR
• Check GitHub
• FB / IG / TT Tools
• GPT AI trả lời
• Và nhiều hơn nữa...

📚 <b>Danh sách lệnh đầy đủ:</b>
{commands_text}
╚────────────────────

💡 <b>Dùng:</b>
Gõ <code>/lệnh</code> + nội dung phù hợp  
Ví dụ: <code>/github dungkon2002</code>

🌟 Chúc bạn sử dụng vui vẻ!
"""

    # Gửi GIF + caption
    bot.send_animation(
        message.chat.id,
        GIF_URL,
        caption=caption,
        parse_mode="HTML"
    )
