import telebot
import os
import importlib

from config import TOKEN

bot = telebot.TeleBot(TOKEN)


# ===== Load tất cả commands trong thư mục /commands =====
def load_commands():
    folder = "commands"

    print("📂 Danh sách file trong commands/:")
    print(os.listdir(folder))

    for file in os.listdir(folder):
        if file.endswith(".py") and file not in ["__init__.py"]:
            module_name = file[:-3]   # CHUẨN - cắt .py (3 ký tự)
            path = f"{folder}.{module_name}"

            try:
                importlib.import_module(path)
                print(f"✅ Loaded command: {module_name}")
            except Exception as e:
                print(f"❌ Lỗi khi load {module_name}: {e}")


load_commands()

print("🤖 BOT ĐÃ KHỞI ĐỘNG...")
bot.infinity_polling()
