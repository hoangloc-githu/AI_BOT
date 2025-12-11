import subprocess
import threading
import time
import os
import random
from datetime import datetime
from telebot.types import Message
from main import bot

# ADMIN ID - CHỈ ID NÀY MỚI ĐƯỢC DÙNG LỆNH
ADMIN_ID = 7193062365

# Biến toàn cục
sshx_process = None
is_running = False
sshx_data = {"url": "", "status": "", "start_time": None}

# Hiệu ứng loading
def loading_effect():
    frames = ["🔄", "⚡", "🌀", "✨", "🌟", "💫", "⭐", "🔥"]
    return random.choice(frames)

# Hiệu ứng thanh tiến trình SSHX
def sshx_progress_bar(step, total_steps=5):
    bars = ["░░░░░", "▓░░░░", "▓▓░░░", "▓▓▓░░", "▓▓▓▓░", "▓▓▓▓▓"]
    percentages = ["0%", "20%", "40%", "60%", "80%", "100%"]
    
    idx = min(step, total_steps)
    return f"[{bars[idx]}] {percentages[idx]}"

# Tạo hiệu ứng đẹp cho SSHX
def create_sshx_effect(action, data=None):
    effects = {
        "start": [
            "🚀 KHỞI ĐỘNG SSHX TUNNEL",
            "⚡ KẾT NỐI SSHX CLOUD",
            "🌀 KHỞI TẠO TUNNEL SERVER",
            "✨ ĐANG THIẾT LẬP SSHX"
        ],
        "connecting": [
            "📡 ĐANG KẾT NỐI ĐẾN SSHX.IO",
            "🌐 THIẾT LẬP TUNNEL CLOUD",
            "🔗 TẠO KẾT NỐI BẢO MẬT",
            "⚙️ CẤU HÌNH SSH TUNNEL"
        ],
        "success": [
            "✅ SSHX TUNNEL ĐÃ SẴN SÀNG",
            "🎯 KẾT NỐI THÀNH CÔNG",
            "🚪 CỔNG TUNNEL ĐÃ MỞ",
            "🔓 SSH ACCESS ACTIVATED"
        ],
        "error": [
            "❌ LỖI KẾT NỐI SSHX",
            "⚠️ KHÔNG THỂ KHỞI TẠO TUNNEL",
            "🚫 SSHX CONNECTION FAILED",
            "💥 LỖI HỆ THỐNG SSHX"
        ]
    }
    
    current_time = datetime.now().strftime("%H:%M:%S")
    effect = random.choice(effects.get(action, ["⚡"]))
    
    if action == "start":
        return (
            f"══════════════════════════════\n"
            f"🌐 <b>SSHX CLOUD TUNNEL v1.0</b> 🌐\n"
            f"══════════════════════════════\n"
            f"⏰ <b>Thời gian:</b> {current_time}\n"
            f"⚡ <b>Trạng thái:</b> ĐANG KHỞI ĐỘNG...\n"
            f"══════════════════════════════\n"
            f"{effect}\n"
            f"{sshx_progress_bar(0)}\n"
            f"══════════════════════════════\n"
            f"💻 <i>Đang kết nối đến sshx.io...</i>"
        )
    
    elif action == "connecting" and data:
        step = data.get("step", 1)
        return (
            f"══════════════════════════════\n"
            f"🔄 <b>SSHX CONNECTION IN PROGRESS</b>\n"
            f"══════════════════════════════\n"
            f"⏰ <b>Thời gian:</b> {current_time}\n"
            f"📶 <b>Tiến trình:</b> Bước {step}/5\n"
            f"⚡ <b>Trạng thái:</b> ĐANG KẾT NỐI {loading_effect()}\n"
            f"══════════════════════════════\n"
            f"{effect}\n"
            f"{sshx_progress_bar(step)}\n"
            f"══════════════════════════════\n"
            f"💾 <i>Đang tải và cài đặt SSHX...</i>"
        )
    
    elif action == "success" and data:
        url = data.get("url", "")
        elapsed = data.get("elapsed", 0)
        
        return (
            f"══════════════════════════════\n"
            f"🎉 <b>SSHX TUNNEL READY!</b> 🎉\n"
            f"══════════════════════════════\n"
            f"⏰ <b>Thời gian:</b> {current_time}\n"
            f"⏱️ <b>Thời gian chạy:</b> {elapsed}s\n"
            f"✅ <b>Trạng thái:</b> HOẠT ĐỘNG\n"
            f"══════════════════════════════\n"
            f"{effect}\n"
            f"{sshx_progress_bar(5)}\n"
            f"══════════════════════════════\n"
            f"🔗 <b>SSHX LINK:</b>\n<code>{url}</code>\n"
            f"══════════════════════════════\n"
            f"📌 <b>Cách dùng:</b>\n"
            f"1. Sao chép link trên\n"
            f"2. Dán vào terminal\n"
            f"3. Nhấn Enter để kết nối\n"
            f"══════════════════════════════\n"
            f"💡 <i>Tunnel sẽ tự động hủy sau 24h</i>"
        )
    
    elif action == "error" and data:
        error_msg = data.get("error", "Unknown error")
        return (
            f"══════════════════════════════\n"
            f"❌ <b>SSHX CONNECTION FAILED</b>\n"
            f"══════════════════════════════\n"
            f"⏰ <b>Thời gian:</b> {current_time}\n"
            f"⚠️ <b>Lỗi:</b> {error_msg[:100]}...\n"
            f"⚡ <b>Trạng thái:</b> LỖI KẾT NỐI\n"
            f"══════════════════════════════\n"
            f"{effect}\n"
            f"{sshx_progress_bar(0)}\n"
            f"══════════════════════════════\n"
            f"🔄 <i>Vui lòng thử lại sau...</i>"
        )
    
    return effect

# Kiểm tra admin
def is_admin(user_id):
    return user_id == ADMIN_ID

# Hàm chạy SSHX trong thread
def run_sshx_command(chat_id, message_id):
    global sshx_process, is_running, sshx_data
    
    try:
        start_time = time.time()
        
        # Cập nhật trạng thái connecting
        for step in range(1, 6):
            if not is_running:
                break
                
            update_data = {"step": step}
            update_msg = create_sshx_effect("connecting", update_data)
            
            try:
                bot.edit_message_text(
                    update_msg,
                    chat_id,
                    message_id,
                    parse_mode="HTML"
                )
            except:
                pass
            
            time.sleep(random.uniform(0.5, 1.2))
        
        if not is_running:
            return
        
        # Chạy lệnh curl thật
        command = "curl -sSf https://sshx.io/get | sh -s run"
        
        try:
            # Chạy lệnh với timeout
            sshx_process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # Đọc output trong thời gian thực
            output_lines = []
            start_timeout = time.time()
            timeout = 30  # Timeout 30 giây
            
            while True:
                if time.time() - start_timeout > timeout:
                    sshx_process.terminate()
                    raise TimeoutError("Timeout after 30 seconds")
                
                # Đọc một dòng từ stdout
                line = sshx_process.stdout.readline()
                if line:
                    output_lines.append(line.strip())
                    
                    # Tìm URL SSHX trong output
                    if "sshx.io" in line or "sshx.io" in line.lower():
                        # Trích xuất URL từ dòng
                        import re
                        url_pattern = r'https?://[^\s]+'
                        urls = re.findall(url_pattern, line)
                        if urls:
                            sshx_data["url"] = urls[0]
                            break
                
                # Kiểm tra nếu process đã kết thúc
                if sshx_process.poll() is not None:
                    break
                
                time.sleep(0.1)
            
            # Đọc stderr nếu có
            stderr_output = sshx_process.stderr.read()
            if stderr_output:
                output_lines.append(f"STDERR: {stderr_output[:200]}")
            
            elapsed = int(time.time() - start_time)
            sshx_data["elapsed"] = elapsed
            
            if sshx_data["url"]:
                sshx_data["status"] = "success"
                
                # Gửi thông báo thành công
                success_msg = create_sshx_effect("success", sshx_data)
                bot.edit_message_text(
                    success_msg,
                    chat_id,
                    message_id,
                    parse_mode="HTML"
                )
                
                # Gửi thêm thông tin chi tiết
                detail_msg = (
                    f"📋 <b>SSHX TUNNEL DETAILS</b>\n"
                    f"══════════════════════════════\n"
                    f"🌐 <b>Service:</b> SSHX Cloud Tunnel\n"
                    f"🔗 <b>URL:</b> <code>{sshx_data['url']}</code>\n"
                    f"⏱️ <b>Setup time:</b> {elapsed} giây\n"
                    f"📡 <b>Protocol:</b> SSH over HTTPS\n"
                    f"🔒 <b>Security:</b> TLS 1.3 Encrypted\n"
                    f"══════════════════════════════\n"
                    f"🚀 <b>QUICK START:</b>\n"
                    f"1. Terminal/CMD: ssh <code>{sshx_data['url'].replace('https://', '')}</code>\n"
                    f"2. Hoặc: <code>curl {sshx_data['url']}</code>\n"
                    f"3. Dùng ngay không cần cài đặt\n"
                    f"══════════════════════════════\n"
                    f"💡 <b>FEATURES:</b>\n"
                    f"• No installation required\n"
                    f"• Works behind firewall\n"
                    f"• Auto HTTPS termination\n"
                    f"• Secure SSH connections\n"
                    f"══════════════════════════════\n"
                    f"⚠️ <i>Lưu ý: Tunnel sẽ expire sau 24h</i>"
                )
                
                bot.send_message(
                    chat_id,
                    detail_msg,
                    parse_mode="HTML"
                )
                
            else:
                # Không tìm thấy URL
                sshx_data["status"] = "error"
                error_data = {"error": "Không tìm thấy SSHX URL trong output"}
                error_msg = create_sshx_effect("error", error_data)
                bot.edit_message_text(
                    error_msg,
                    chat_id,
                    message_id,
                    parse_mode="HTML"
                )
                
        except TimeoutError as e:
            sshx_data["status"] = "error"
            error_data = {"error": str(e)}
            error_msg = create_sshx_effect("error", error_data)
            bot.edit_message_text(
                error_msg,
                chat_id,
                message_id,
                parse_mode="HTML"
            )
            
        except Exception as e:
            sshx_data["status"] = "error"
            error_data = {"error": str(e)}
            error_msg = create_sshx_effect("error", error_data)
            bot.edit_message_text(
                error_msg,
                chat_id,
                message_id,
                parse_mode="HTML"
            )
            
    except Exception as e:
        print(f"SSHX thread error: {e}")
    finally:
        is_running = False

@bot.message_handler(commands=['sshx'])
def sshx_command(message: Message):
    global is_running, sshx_data
    
    # Kiểm tra admin
    if not is_admin(message.from_user.id):
        bot.reply_to(message,
            "⛔ <b>ACCESS DENIED - SSHX TUNNEL</b>\n"
            "══════════════════════════════\n"
            "🔒 <b>Chỉ Admin mới được phép:</b>\n"
            "• Khởi tạo SSHX Tunnel\n"
            "• Truy cập Cloud SSH\n"
            "• Tạo kết nối bảo mật\n"
            "══════════════════════════════\n"
            "⚠️ <i>Yêu cầu bị từ chối!</i>",
            parse_mode="HTML"
        )
        return
    
    # Kiểm tra nếu đang chạy
    if is_running:
        bot.reply_to(message,
            "🔄 <b>SSHX ĐANG CHẠY!</b>\n"
            "══════════════════════════════\n"
            f"⚡ <b>Trạng thái:</b> ĐANG KẾT NỐI {loading_effect()}\n"
            f"⏱️ <b>Thời gian:</b> Đã khởi động\n"
            f"🔗 <b>URL:</b> Đang tạo...\n"
            "══════════════════════════════\n"
            "💡 <i>Vui lòng đợi hoàn tất...</i>",
            parse_mode="HTML"
        )
        return
    
    # Reset data
    sshx_data = {"url": "", "status": "", "start_time": None}
    
    # Gửi thông báo bắt đầu
    start_msg = create_sshx_effect("start")
    sent_msg = bot.reply_to(message, start_msg, parse_mode="HTML")
    
    # Bắt đầu chạy SSHX
    is_running = True
    
    # Chạy trong thread riêng
    sshx_thread = threading.Thread(
        target=run_sshx_command,
        args=(sent_msg.chat.id, sent_msg.message_id)
    )
    sshx_thread.daemon = True
    sshx_thread.start()

@bot.message_handler(commands=['stopsshx'])
def stop_sshx_command(message: Message):
    global sshx_process, is_running
    
    # Kiểm tra admin
    if not is_admin(message.from_user.id):
        return
    
    if not is_running:
        bot.reply_to(message,
            "ℹ️ <b>KHÔNG CÓ SSHX NÀO ĐANG CHẠY</b>\n"
            "══════════════════════════════\n"
            "📊 Hệ thống SSHX đang idle\n"
            "🚀 Dùng <code>/sshx</code> để khởi động\n"
            "══════════════════════════════",
            parse_mode="HTML"
        )
        return
    
    try:
        # Dừng process
        if sshx_process:
            sshx_process.terminate()
            time.sleep(0.5)
            if sshx_process.poll() is None:
                sshx_process.kill()
        
        is_running = False
        sshx_process = None
        
        stop_msg = (
            "🛑 <b>SSHX TUNNEL ĐÃ DỪNG</b>\n"
            "══════════════════════════════\n"
            f"⏰ <b>Thời gian:</b> {datetime.now().strftime('%H:%M:%S')}\n"
            f"✅ <b>Trạng thái:</b> ĐÃ DỪNG HOÀN TOÀN\n"
            "══════════════════════════════\n"
            "🌀 <b>Tunnel đã được đóng</b>\n"
            "🔒 <b>Kết nối đã ngắt</b>\n"
            "⚠️ <b>URL đã hết hiệu lực</b>\n"
            "══════════════════════════════\n"
            "💡 <i>Có thể khởi động lại bằng /sshx</i>"
        )
        
        bot.reply_to(message, stop_msg, parse_mode="HTML")
        
    except Exception as e:
        bot.reply_to(message,
            f"❌ <b>LỖI KHI DỪNG SSHX</b>\n"
            f"══════════════════════════════\n"
            f"⚠️ Chi tiết lỗi: {str(e)[:100]}\n"
            f"══════════════════════════════",
            parse_mode="HTML"
        )

@bot.message_handler(commands=['sshxstatus'])
def sshx_status_command(message: Message):
    # Kiểm tra admin
    if not is_admin(message.from_user.id):
        return
    
    if is_running:
        status_msg = (
            f"🔍 <b>SSHX TUNNEL STATUS</b>\n"
            f"══════════════════════════════\n"
            f"⚡ <b>Trạng thái:</b> ĐANG CHẠY {loading_effect()}\n"
            f"⏰ <b>Thời gian:</b> Đang khởi tạo...\n"
            f"📡 <b>Kết nối:</b> Đang thiết lập\n"
            f"🔗 <b>URL:</b> Đang tạo...\n"
            f"══════════════════════════════\n"
            f"{sshx_progress_bar(random.randint(1, 4))}\n"
            f"══════════════════════════════\n"
            f"🛑 Dừng: <code>/stopsshx</code>"
        )
    elif sshx_data.get("url"):
        # Đã có URL từ lần chạy trước
        status_msg = (
            f"🔍 <b>SSHX TUNNEL STATUS</b>\n"
            f"══════════════════════════════\n"
            f"✅ <b>Trạng thái:</b> READY (cached)\n"
            f"🔗 <b>URL:</b> <code>{sshx_data['url']}</code>\n"
            f"📊 <b>Status:</b> {sshx_data.get('status', 'unknown')}\n"
            f"⏱️ <b>Setup time:</b> {sshx_data.get('elapsed', 0)}s\n"
            f"══════════════════════════════\n"
            f"{sshx_progress_bar(5)}\n"
            f"══════════════════════════════\n"
            f"🚀 Chạy mới: <code>/sshx</code>\n"
            f"🛑 Dừng: <code>/stopsshx</code>"
        )
    else:
        status_msg = (
            f"🔍 <b>SSHX TUNNEL STATUS</b>\n"
            f"══════════════════════════════\n"
            f"⚡ <b>Trạng thái:</b> CHƯA KHỞI ĐỘNG\n"
            f"🔗 <b>URL:</b> Chưa có\n"
            f"📡 <b>Kết nối:</b> Chưa thiết lập\n"
            f"══════════════════════════════\n"
            f"{sshx_progress_bar(0)}\n"
            f"══════════════════════════════\n"
            f"🚀 Bắt đầu: <code>/sshx</code>\n"
            f"💡 <i>Khởi tạo SSHX Cloud Tunnel</i>"
        )
    
    bot.reply_to(message, status_msg, parse_mode="HTML")

# Command hướng dẫn SSHX
@bot.message_handler(commands=['sshxhelp'])
def sshx_help_command(message: Message):
    help_msg = (
        "📚 <b>SSHX CLOUD TUNNEL - HƯỚNG DẪN</b>\n"
        "══════════════════════════════\n"
        "🌐 <b>SSHX là gì?</b>\n"
        "• SSH over HTTPS tunnel\n"
        "• Kết nối SSH qua web\n"
        "• Không cần cấu hình phức tạp\n\n"
        "⚡ <b>Lệnh sử dụng:</b>\n"
        "<code>/sshx</code> - Khởi tạo SSHX tunnel\n"
        "<code>/stopsshx</code> - Dừng SSHX tunnel\n"
        "<code>/sshxstatus</code> - Trạng thái hiện tại\n"
        "<code>/sshxhelp</code> - Hướng dẫn này\n\n"
        "🔗 <b>Cách kết nối:</b>\n"
        "1. Chạy <code>/sshx</code>\n"
        "2. Chờ bot gửi link\n"
        "3. Sao chép link SSHX\n"
        "4. Terminal: <code>ssh link_sshx</code>\n\n"
        "⚠️ <b>Lưu ý:</b>\n"
        "• Tunnel tự động hủy sau 24h\n"
        "• Chỉ admin mới được sử dụng\n"
        "══════════════════════════════\n"
        "💻 <i>Powered by sshx.io</i>"
    )
    
    bot.reply_to(message, help_msg, parse_mode="HTML")