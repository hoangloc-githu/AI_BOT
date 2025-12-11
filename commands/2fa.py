import pyotp
import time
from main import bot

@bot.message_handler(commands=['2fa'])
def twofa_handler(message):
    args = message.text.split()

    if len(args) < 2:
        bot.reply_to(message,
            "⚠ Dùng:\n"
            "/2fa <mã_2fa_base32>\n\n"
            "Ví dụ:\n"
            "/2fa JBSWY3DPEHPK3PXP"
        )
        return

    secret = args[1]

    try:
        # Tạo đối tượng TOTP từ mã Base32
        totp = pyotp.TOTP(secret)

        # Lấy mã 2FA hiện tại
        code = totp.now()

        # Thời gian còn lại trước khi mã đổi
        remain = 30 - (int(time.time()) % 30)

        # Gửi thông báo đẹp
        bot.send_message(
            message.chat.id,
            f"🔐 <b>MÃ 2FA HIỆN TẠI</b>\n"
            f"<code>{code}</code>\n"
            f"⏳ Còn <b>{remain}s</b> nữa sẽ đổi mã mới.",
            parse_mode="HTML"
        )

    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {e}")
