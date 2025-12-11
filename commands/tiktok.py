import requests
import os
import json
from telebot.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from main import bot
import time
from urllib.parse import quote

# Cache directory
CACHE_DIR = "/home/container/cache/tiktok"
os.makedirs(CACHE_DIR, exist_ok=True)

# User session data (lưu trữ tạm thời)
user_sessions = {}

@bot.message_handler(commands=['tiktok'])
def tiktok_cmd(message: Message):
    try:
        parts = message.text.split()
        
        if len(parts) < 2:
            help_text = (
                "📱 <b>TIKTOK DOWNLOADER</b>\n"
                "━━━━━━━━━━━━━━━━\n"
                "<b>Cách dùng:</b>\n"
                "<code>/tiktok info username</code> - Thông tin user\n"
                "<code>/tiktok video URL</code> - Tải video không logo\n"
                "<code>/tiktok music URL</code> - Tải audio\n"
                "<code>/tiktok search keyword</code> - Tìm kiếm video\n"
                "<code>/tiktok trending</code> - Video trending\n"
                "<code>/tiktok post username</code> - Bài đăng của user\n\n"
                "<b>Ví dụ:</b>\n"
                "<code>/tiktok info dongdev</code>\n"
                "<code>/tiktok video https://vt.tiktok.com/xxx</code>\n"
                "<code>/tiktok search gái xinh</code>"
            )
            bot.reply_to(message, help_text, parse_mode="HTML")
            return
        
        command = parts[1].lower()
        
        if command in ['info', '-i']:
            if len(parts) < 3:
                bot.reply_to(message, "❌ Thiếu username! Dùng: /tiktok info username")
                return
            
            username = parts[2].strip('@')
            get_user_info(message, username)
            
        elif command in ['video', '-v']:
            if len(parts) < 3:
                bot.reply_to(message, "❌ Thiếu URL! Dùng: /tiktok video URL")
                return
            
            url = parts[2]
            download_video(message, url)
            
        elif command in ['music', '-m', 'audio']:
            if len(parts) < 3:
                bot.reply_to(message, "❌ Thiếu URL! Dùng: /tiktok music URL")
                return
            
            url = parts[2]
            download_music(message, url)
            
        elif command in ['search', '-s', 'seach']:
            if len(parts) < 3:
                bot.reply_to(message, "❌ Thiếu từ khóa! Dùng: /tiktok search keyword")
                return
            
            keyword = ' '.join(parts[2:])
            search_videos(message, keyword)
            
        elif command in ['trending', '-tr']:
            get_trending(message)
            
        elif command == 'post':
            if len(parts) < 3:
                bot.reply_to(message, "❌ Thiếu username! Dùng: /tiktok post username")
                return
            
            username = parts[2].strip('@')
            get_user_posts(message, username)
            
        else:
            bot.reply_to(message, "❌ Lệnh không hợp lệ! Xem /tiktok để biết cách dùng")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm lấy thông tin user
def get_user_info(message, username):
    try:
        bot.reply_to(message, f"🔍 Đang lấy thông tin user: @{username}")
        
        # API lấy thông tin user
        api_url = f"https://api-tinhyeu.ochoan2.repl.co/tiktok?info={username}"
        response = requests.get(api_url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'data' in data and 'user' in data['data']:
                user = data['data']['user']
                stats = data['data']['userStats']
                
                # Lấy avatar
                avatar_url = user.get('avatarLarger', '')
                avatar_path = os.path.join(CACHE_DIR, f"avatar_{username}.jpg")
                
                if avatar_url:
                    img_response = requests.get(avatar_url)
                    if img_response.status_code == 200:
                        with open(avatar_path, 'wb') as f:
                            f.write(img_response.content)
                
                # Tạo message
                info_msg = (
                    f"👤 <b>THÔNG TIN TIKTOK USER</b>\n"
                    f"━━━━━━━━━━━━━━━━\n"
                    f"🏷️ <b>Username:</b> @{user.get('uniqueId', 'N/A')}\n"
                    f"📛 <b>Tên:</b> {user.get('nickname', 'N/A')}\n"
                    f"🆔 <b>ID:</b> {user.get('id', 'N/A')}\n"
                    f"🌍 <b>Quốc gia:</b> {user.get('region', 'N/A')}\n"
                    f"📝 <b>Bio:</b> {user.get('signature', 'Không có')}\n"
                    f"🔗 <b>URL:</b> https://tiktok.com/@{user.get('uniqueId', '')}\n\n"
                    f"📊 <b>THỐNG KÊ</b>\n"
                    f"├ 👥 <b>Followers:</b> {stats.get('followerCount', 0):,}\n"
                    f"├ 👁️ <b>Following:</b> {stats.get('followingCount', 0):,}\n"
                    f"├ ❤️ <b>Likes:</b> {stats.get('heartCount', 0):,}\n"
                    f"└ 🎬 <b>Videos:</b> {stats.get('videoCount', 0):,}\n"
                    f"━━━━━━━━━━━━━━━━"
                )
                
                # Gửi thông tin
                if os.path.exists(avatar_path):
                    with open(avatar_path, 'rb') as photo:
                        bot.send_photo(
                            message.chat.id,
                            photo,
                            caption=info_msg,
                            parse_mode="HTML"
                        )
                    os.remove(avatar_path)
                else:
                    bot.reply_to(message, info_msg, parse_mode="HTML")
            else:
                bot.reply_to(message, "❌ Không tìm thấy user!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm tải video
def download_video(message, url):
    try:
        bot.reply_to(message, "⏬ Đang tải video...")
        
        # API tải video
        api_url = f"https://api-tinhyeu.ochoan2.repl.co/tiktok?url={quote(url)}"
        response = requests.get(api_url, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success') and 'video' in data.get('data', {}):
                video_url = data['data']['video']
                video_info = data['data'].get('info', {})
                
                # Tải video
                video_response = requests.get(video_url, stream=True, timeout=60)
                
                if video_response.status_code == 200:
                    video_path = os.path.join(CACHE_DIR, f"video_{int(time.time())}.mp4")
                    
                    with open(video_path, 'wb') as f:
                        for chunk in video_response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    # Tạo caption
                    caption = (
                        f"🎬 <b>TIKTOK VIDEO</b>\n"
                        f"━━━━━━━━━━━━━━━━\n"
                        f"📝 <b>Mô tả:</b> {video_info.get('title', 'Không có')[:100]}...\n"
                        f"👤 <b>Tác giả:</b> {video_info.get('author', {}).get('nickname', 'N/A')}\n"
                        f"❤️ <b>Likes:</b> {video_info.get('stats', {}).get('diggCount', 0):,}\n"
                        f"💬 <b>Comments:</b> {video_info.get('stats', {}).get('commentCount', 0):,}\n"
                        f"🔁 <b>Shares:</b> {video_info.get('stats', {}).get('shareCount', 0):,}\n"
                        f"⏱️ <b>Thời gian:</b> {video_info.get('duration', 0)}s"
                    )
                    
                    # Gửi video
                    with open(video_path, 'rb') as video:
                        bot.send_video(
                            message.chat.id,
                            video,
                            caption=caption,
                            parse_mode="HTML"
                        )
                    
                    # Xóa cache
                    os.remove(video_path)
                else:
                    bot.reply_to(message, "❌ Không thể tải video!")
            else:
                bot.reply_to(message, "❌ Không thể lấy link video!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm tải music
def download_music(message, url):
    try:
        bot.reply_to(message, "🎵 Đang tải audio...")
        
        # API tải audio
        api_url = f"https://api-tinhyeu.ochoan2.repl.co/tiktok?url={quote(url)}"
        response = requests.get(api_url, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success') and 'music' in data.get('data', {}):
                music_url = data['data']['music']
                music_info = data['data'].get('music_info', {})
                
                # Tải audio
                audio_response = requests.get(music_url, stream=True, timeout=60)
                
                if audio_response.status_code == 200:
                    audio_path = os.path.join(CACHE_DIR, f"audio_{int(time.time())}.mp3")
                    
                    with open(audio_path, 'wb') as f:
                        for chunk in audio_response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    # Tạo caption
                    caption = (
                        f"🎵 <b>TIKTOK AUDIO</b>\n"
                        f"━━━━━━━━━━━━━━━━\n"
                        f"📀 <b>Tên:</b> {music_info.get('title', 'N/A')}\n"
                        f"🎤 <b>Tác giả:</b> {music_info.get('author', 'N/A')}\n"
                        f"💿 <b>Album:</b> {music_info.get('album', 'N/A')}\n"
                        f"⏱️ <b>Thời gian:</b> {music_info.get('duration', 0)}s"
                    )
                    
                    # Gửi audio
                    with open(audio_path, 'rb') as audio:
                        bot.send_audio(
                            message.chat.id,
                            audio,
                            caption=caption,
                            parse_mode="HTML",
                            title=music_info.get('title', 'TikTok Audio'),
                            performer=music_info.get('author', 'Unknown')
                        )
                    
                    # Xóa cache
                    os.remove(audio_path)
                else:
                    bot.reply_to(message, "❌ Không thể tải audio!")
            else:
                bot.reply_to(message, "❌ Không thể lấy link audio!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm tìm kiếm video
def search_videos(message, keyword):
    try:
        bot.reply_to(message, f"🔎 Đang tìm kiếm: {keyword}")
        
        # API tìm kiếm
        api_url = f"https://api-tinhyeu.ochoan2.repl.co/tiktok/search?q={quote(keyword)}"
        response = requests.get(api_url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success') and 'videos' in data.get('data', []):
                videos = data['data']['videos'][:9]  # Lấy 9 video đầu
                
                if not videos:
                    bot.reply_to(message, "❌ Không tìm thấy video!")
                    return
                
                # Tạo message với inline keyboard
                keyboard = InlineKeyboardMarkup(row_width=3)
                buttons = []
                
                search_msg = (
                    f"🔍 <b>TÌM KIẾM: {keyword}</b>\n"
                    f"━━━━━━━━━━━━━━━━\n"
                    f"📊 Tìm thấy {len(videos)} video\n\n"
                    f"📋 <b>DANH SÁCH VIDEO:</b>\n"
                )
                
                # Lưu session data
                session_id = f"{message.chat.id}_{message.message_id}"
                user_sessions[session_id] = {
                    'videos': videos,
                    'keyword': keyword,
                    'timestamp': time.time()
                }
                
                # Clean up old sessions
                cleanup_sessions()
                
                for idx, video in enumerate(videos, 1):
                    author = video.get('author', {}).get('nickname', 'Unknown')
                    title = video.get('title', 'No title')[:50]
                    duration = video.get('duration', 0)
                    
                    search_msg += f"\n{idx}. <b>{author}</b>\n   {title}...\n   ⏱️ {duration}s\n"
                    
                    # Thêm button
                    buttons.append(
                        InlineKeyboardButton(
                            f"{idx}",
                            callback_data=f"tiktok_search_{session_id}_{idx}"
                        )
                    )
                
                search_msg += f"\n━━━━━━━━━━━━━━━━\n📌 Chọn số để tải video"
                
                # Thêm buttons vào keyboard (3 cột)
                for i in range(0, len(buttons), 3):
                    row = buttons[i:i+3]
                    keyboard.add(*row)
                
                bot.reply_to(message, search_msg, parse_mode="HTML", reply_markup=keyboard)
            else:
                bot.reply_to(message, "❌ Không tìm thấy kết quả!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm lấy trending
def get_trending(message):
    try:
        bot.reply_to(message, "🔥 Đang lấy video trending...")
        
        # API trending
        api_url = "https://api-tinhyeu.ochoan2.repl.co/tiktok/trending"
        response = requests.get(api_url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success') and 'videos' in data.get('data', []):
                videos = data['data']['videos'][:6]  # Lấy 6 video trending
                
                if not videos:
                    bot.reply_to(message, "❌ Không có video trending!")
                    return
                
                # Lấy video đầu tiên để preview
                first_video = videos[0]
                video_url = first_video.get('video', '')
                video_info = first_video.get('info', {})
                
                if video_url:
                    # Tải video
                    video_response = requests.get(video_url, stream=True, timeout=60)
                    
                    if video_response.status_code == 200:
                        video_path = os.path.join(CACHE_DIR, f"trending_{int(time.time())}.mp4")
                        
                        with open(video_path, 'wb') as f:
                            for chunk in video_response.iter_content(chunk_size=8192):
                                f.write(chunk)
                        
                        # Tạo caption với danh sách
                        caption = (
                            f"🔥 <b>TIKTOK TRENDING</b>\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"📊 Top {len(videos)} video hot nhất\n\n"
                            f"🎬 <b>VIDEO #1:</b>\n"
                            f"📝 {video_info.get('title', 'Không có')[:100]}...\n"
                            f"👤 {video_info.get('author', {}).get('nickname', 'N/A')}\n"
                            f"❤️ {video_info.get('stats', {}).get('diggCount', 0):,} likes\n\n"
                            f"📋 <b>DANH SÁCH TRENDING:</b>\n"
                        )
                        
                        for idx, video in enumerate(videos[:5], 1):
                            author = video.get('info', {}).get('author', {}).get('nickname', 'Unknown')
                            caption += f"\n{idx}. {author}"
                        
                        caption += f"\n\n━━━━━━━━━━━━━━━━\n💡 Dùng /tiktok search để tìm video cụ thể"
                        
                        # Gửi video
                        with open(video_path, 'rb') as video:
                            bot.send_video(
                                message.chat.id,
                                video,
                                caption=caption,
                                parse_mode="HTML"
                            )
                        
                        # Xóa cache
                        os.remove(video_path)
                    else:
                        # Nếu không tải được video, gửi danh sách text
                        trending_msg = (
                            f"🔥 <b>TIKTOK TRENDING</b>\n"
                            f"━━━━━━━━━━━━━━━━\n"
                            f"📊 Top {len(videos)} video hot nhất\n\n"
                        )
                        
                        for idx, video in enumerate(videos, 1):
                            author = video.get('info', {}).get('author', {}).get('nickname', 'Unknown')
                            title = video.get('info', {}).get('title', 'No title')[:50]
                            likes = video.get('info', {}).get('stats', {}).get('diggCount', 0)
                            
                            trending_msg += f"{idx}. <b>{author}</b>\n   {title}...\n   ❤️ {likes:,}\n\n"
                        
                        bot.reply_to(message, trending_msg, parse_mode="HTML")
                else:
                    bot.reply_to(message, "❌ Không thể lấy video trending!")
            else:
                bot.reply_to(message, "❌ API lỗi!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Hàm lấy bài đăng của user
def get_user_posts(message, username):
    try:
        bot.reply_to(message, f"📁 Đang lấy bài đăng của: @{username}")
        
        # API lấy bài đăng
        api_url = f"https://api-tinhyeu.ochoan2.repl.co/tiktok/posts?user={username}"
        response = requests.get(api_url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success') and 'videos' in data.get('data', []):
                videos = data['data']['videos'][:10]  # Lấy 10 video đầu
                
                if not videos:
                    bot.reply_to(message, f"❌ @{username} chưa có bài đăng nào!")
                    return
                
                # Tạo message
                posts_msg = (
                    f"📁 <b>BÀI ĐĂNG CỦA @{username}</b>\n"
                    f"━━━━━━━━━━━━━━━━\n"
                    f"📊 Tổng: {len(videos)} video\n\n"
                )
                
                for idx, video in enumerate(videos[:5], 1):
                    title = video.get('title', 'No title')[:80]
                    likes = video.get('stats', {}).get('diggCount', 0)
                    comments = video.get('stats', {}).get('commentCount', 0)
                    
                    posts_msg += (
                        f"{idx}. <b>{title}</b>\n"
                        f"   ❤️ {likes:,} | 💬 {comments:,}\n\n"
                    )
                
                posts_msg += f"━━━━━━━━━━━━━━━━\n💡 Dùng /tiktok video URL để tải video cụ thể"
                
                bot.reply_to(message, posts_msg, parse_mode="HTML")
            else:
                bot.reply_to(message, f"❌ Không thể lấy bài đăng của @{username}!")
        else:
            bot.reply_to(message, f"❌ API lỗi: {response.status_code}")
            
    except Exception as e:
        bot.reply_to(message, f"❌ Lỗi: {str(e)}")

# Callback handler cho search
@bot.callback_query_handler(func=lambda call: call.data.startswith('tiktok_search_'))
def handle_search_callback(call):
    try:
        # Parse callback data: tiktok_search_sessionId_index
        parts = call.data.split('_')
        if len(parts) >= 4:
            session_id = parts[2]
            video_index = int(parts[3]) - 1  # Chuyển về 0-based index
            
            # Lấy session data
            session_data = user_sessions.get(session_id)
            
            if session_data and time.time() - session_data['timestamp'] < 300:  # Session còn hiệu lực trong 5 phút
                videos = session_data['videos']
                
                if 0 <= video_index < len(videos):
                    video = videos[video_index]
                    video_url = video.get('video', '')
                    
                    if video_url:
                        # Tải và gửi video
                        bot.answer_callback_query(call.id, "⏬ Đang tải video...")
                        
                        video_response = requests.get(video_url, stream=True, timeout=60)
                        
                        if video_response.status_code == 200:
                            video_path = os.path.join(CACHE_DIR, f"search_{int(time.time())}.mp4")
                            
                            with open(video_path, 'wb') as f:
                                for chunk in video_response.iter_content(chunk_size=8192):
                                    f.write(chunk)
                            
                            # Gửi video
                            with open(video_path, 'rb') as v:
                                bot.send_video(
                                    call.message.chat.id,
                                    v,
                                    caption=f"🎬 Video từ tìm kiếm\n🔍 Keyword: {session_data['keyword']}"
                                )
                            
                            # Xóa cache
                            os.remove(video_path)
                        else:
                            bot.answer_callback_query(call.id, "❌ Không thể tải video!")
                    else:
                        bot.answer_callback_query(call.id, "❌ Không có link video!")
                else:
                    bot.answer_callback_query(call.id, "❌ Video không tồn tại!")
            else:
                bot.answer_callback_query(call.id, "❌ Session hết hạn!")
                
        else:
            bot.answer_callback_query(call.id, "❌ Lỗi callback!")
            
    except Exception as e:
        bot.answer_callback_query(call.id, f"❌ Lỗi: {str(e)[:50]}")

# Cleanup old sessions
def cleanup_sessions():
    try:
        current_time = time.time()
        expired_keys = [k for k, v in user_sessions.items() if current_time - v['timestamp'] > 300]
        
        for key in expired_keys:
            del user_sessions[key]
    except:
        pass