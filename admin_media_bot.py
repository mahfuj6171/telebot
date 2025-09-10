#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    ConversationHandler, ContextTypes, filters,
    CallbackQueryHandler
)
import asyncio
from typing import Final, Dict
import os

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration - REPLACE WITH YOUR NEW TOKEN!
BOT_TOKEN: Final = "8429043203:AAH6RCdcFhN_5ypQyTxCwDn8noMilV93FyI"

# Admin ID - REPLACE WITH YOUR ACTUAL ADMIN ID!
ADMIN_ID: Final = 7535271718

# Conversation states
WAITING_FOR_MESSAGE = 1

# Store user messages and admin replies
user_messages: Dict[int, Dict] = {}
admin_pending_replies: Dict[int, int] = {}  # admin_id: user_id

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when the command /start is issued."""
    user = update.effective_user
    welcome_text = f"""
👋 আসসালামু আলাইকুম {user.first_name}!

📸 আমি একটি মিডিয়া শেয়ারিং বট। আপনি এখানে অ্যাডমিনের সাথে:
- 📝 মেসেজ
- 🖼️ ছবি 
- 📁 ফাইল
- 🎥 ভিডিও
- 🔊 অডিও
শেয়ার করতে পারবেন!

📋 ব্যবহারের方法:
/message - অ্যাডমিনকে মেসেজ পাঠান
/help - সাহায্য পান

যেকোনো মিডিয়া直接 পাঠালেই অ্যাডমিনের কাছে চলে যাবে。
    """
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send help message when the command /help is issued."""
    user = update.effective_user
    
    if user.id == ADMIN_ID:
        help_text = """
🤖 অ্যাডমিন সাহায্য:

🔹 ব্যবহারকারীর জন্য:
/message - মেসেজ পাঠান
যেকোনো মিডিয়া直接 পাঠান

🔹 অ্যাডমিনের জন্য:
/users - সব ব্যবহারকারী দেখুন
/broadcast - ব্রডকাস্ট করুন
/stats - পরিসংখ্যান দেখুন
/reply - user-কে জবাব দিন

📸 supported media:
- ছবি (Photo)
- ভিডিও (Video) 
- অডিও (Audio)
- ডকুমেন্ট (Document)
- স্টিকার (Sticker)
        """
    else:
        help_text = """
🤖 সাহায্য:

📋 ব্যবহারের方法:
/message - মেসেজ পাঠান
যেকোনো মিডিয়া直接 পাঠান

📸 যা পাঠাতে পারেন:
- 📝 টেক্সট মেসেজ
- 🖼️ ছবি (Photo)
- 🎥 ভিডিও (Video)
- 🔊 অডিও (Audio, Voice)
- 📁 ডকুমেন্ট (PDF, Word, Excel)
- 🎭 স্টিকার (Sticker)

💡直接 মিডিয়া পাঠালেই অ্যাডমিনের কাছে চলে যাবে!
        """
    
    await update.message.reply_text(help_text)

async def message_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start conversation to send message to admin."""
    user = update.effective_user
    
    await update.message.reply_text(
        "💬 অ্যাডমিনকে কী বলতে চান? আপনার মেসেজটি লিখুন:",
        reply_markup=ReplyKeyboardRemove()
    )
    
    return WAITING_FOR_MESSAGE

async def receive_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive message from user and forward to admin."""
    user = update.effective_user
    message_text = update.message.text
    
    # Store the message
    user_messages[user.id] = {
        'name': user.first_name,
        'username': user.username,
        'message': message_text
    }
    
    # Forward to admin with inline keyboard for reply
    keyboard = [
        [InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")],
        [InlineKeyboardButton("👁️ প্রোফাইল দেখুন", callback_data=f"view_{user.id}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    admin_message = f"""
📩 নতুন টেক্সট মেসেজ from {user.first_name}

👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}

💬 মেসেজ: 
{message_text}
    """
    
    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_message,
            reply_markup=reply_markup
        )
        
        await update.message.reply_text(
            "✅ আপনার মেসেজ অ্যাডমিনের কাছে পাঠানো হয়েছে! অ্যাডমিন শীঘ্রই জবাব দেবেন।"
        )
    except Exception as e:
        logger.error(f"Error sending message to admin: {e}")
        await update.message.reply_text("❌ মেসেজ পাঠানো যায়নি। পরে আবার চেষ্টা করুন。")
    
    return ConversationHandler.END

async def handle_user_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle photos from users and forward to admin."""
    user = update.effective_user
    photo = update.message.photo[-1]  # Get highest resolution photo
    
    # Forward to admin with caption
    caption = f"""
🖼️ নতুন ছবি from {user.first_name}

👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}
    """
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=photo.file_id,
            caption=caption,
            reply_markup=reply_markup
        )
        
        await update.message.reply_text("✅ আপনার ছবি অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending photo to admin: {e}")
        await update.message.reply_text("❌ ছবি পাঠানো যায়নি।")

async def handle_user_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle videos from users and forward to admin."""
    user = update.effective_user
    video = update.message.video
    
    caption = f"""
🎥 নতুন ভিডিও from {user.first_name}

👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}
    """
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await context.bot.send_video(
            chat_id=ADMIN_ID,
            video=video.file_id,
            caption=caption,
            reply_markup=reply_markup
        )
        
        await update.message.reply_text("✅ আপনার ভিডিও অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending video to admin: {e}")

async def handle_user_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle documents from users and forward to admin."""
    user = update.effective_user
    document = update.message.document
    
    caption = f"""
📁 নতুন ফাইল from {user.first_name}

📄 File: {document.file_name}
👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}
    """
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await context.bot.send_document(
            chat_id=ADMIN_ID,
            document=document.file_id,
            caption=caption,
            reply_markup=reply_markup
        )
        
        await update.message.reply_text("✅ আপনার ফাইল অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending document to admin: {e}")

async def handle_user_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle audio files from users and forward to admin."""
    user = update.effective_user
    audio = update.message.audio or update.message.voice
    
    caption = f"""
🔊 নতুন অডিও from {user.first_name}

👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}
    """
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        if update.message.audio:
            await context.bot.send_audio(
                chat_id=ADMIN_ID,
                audio=audio.file_id,
                caption=caption,
                reply_markup=reply_markup
            )
        else:  # voice message
            await context.bot.send_voice(
                chat_id=ADMIN_ID,
                voice=audio.file_id,
                caption=caption,
                reply_markup=reply_markup
            )
        
        await update.message.reply_text("✅ আপনার অডিও অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending audio to admin: {e}")

async def handle_user_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle stickers from users and forward to admin."""
    user = update.effective_user
    sticker = update.message.sticker
    
    caption = f"""
🎭 নতুন স্টিকার from {user.first_name}

👤 User: @{user.username if user.username else 'no_username'}
🆔 ID: {user.id}
    """
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await context.bot.send_sticker(
            chat_id=ADMIN_ID,
            sticker=sticker.file_id,
            reply_markup=reply_markup
        )
        
        # Send caption as separate message
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=caption
        )
        
        await update.message.reply_text("✅ আপনার স্টিকার অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending sticker to admin: {e}")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button callbacks."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = int(data.split('_')[1])
    
    if data.startswith('reply_'):
        # Store that admin wants to reply to this user
        admin_pending_replies[query.from_user.id] = user_id
        
        user_info = user_messages.get(user_id, {})
        user_name = user_info.get('name', 'Unknown')
        
        await query.edit_message_text(
            f"📨 আপনি {user_name}-কে জবাব দিতে চান। আপনার জবাবটি লিখুন বা মিডিয়া পাঠান:"
        )
        
    elif data.startswith('view_'):
        user_info = user_messages.get(user_id, {})
        user_name = user_info.get('name', 'Unknown')
        user_message = user_info.get('message', 'No message')
        
        await query.edit_message_text(
            f"👤 User: {user_name}\n💬 Last Message: {user_message}\n🆔 ID: {user_id}"
        )

async def handle_admin_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle media messages from admin to forward to users."""
    user = update.effective_user
    
    # Only process if user is admin
    if user.id != ADMIN_ID:
        return
    
    # Check if admin is replying to a user
    if user.id in admin_pending_replies:
        user_id = admin_pending_replies[user.id]
        
        try:
            # Forward different types of media
            if update.message.photo:
                photo = update.message.photo[-1]
                await context.bot.send_photo(
                    chat_id=user_id,
                    photo=photo.file_id,
                    caption=update.message.caption or "📨 অ্যাডমিনের থেকে ছবি"
                )
                
            elif update.message.video:
                await context.bot.send_video(
                    chat_id=user_id,
                    video=update.message.video.file_id,
                    caption=update.message.caption or "📨 অ্যাডমিনের থেকে ভিডিও"
                )
                
            elif update.message.document:
                await context.bot.send_document(
                    chat_id=user_id,
                    document=update.message.document.file_id,
                    caption=update.message.caption or "📨 অ্যাডমিনের থেকে ফাইল"
                )
                
            elif update.message.audio:
                await context.bot.send_audio(
                    chat_id=user_id,
                    audio=update.message.audio.file_id,
                    caption=update.message.caption or "📨 অ্যাডমিনের থেকে অডিও"
                )
                
            elif update.message.voice:
                await context.bot.send_voice(
                    chat_id=user_id,
                    voice=update.message.voice.file_id,
                    caption="📨 অ্যাডমিনের থেকে ভয়েস মেসেজ"
                )
                
            elif update.message.sticker:
                await context.bot.send_sticker(
                    chat_id=user_id,
                    sticker=update.message.sticker.file_id
                )
                # Send separate text message for sticker
                await context.bot.send_message(
                    chat_id=user_id,
                    text="📨 অ্যাডমিনের থেকে স্টিকার"
                )
                
            elif update.message.text:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=f"📨 অ্যাডমিনের জবাব:\n\n{update.message.text}"
                )
            
            # Confirm to admin
            await update.message.reply_text("✅ মিডিয়া ব্যবহারকারীর কাছে পাঠানো হয়েছে!")
            
            # Remove from pending replies
            del admin_pending_replies[user.id]
            
        except Exception as e:
            logger.error(f"Error sending media to user {user_id}: {e}")
            await update.message.reply_text("❌ পাঠানো যায়নি। ব্যবহারকারী বটকে শুরু না করলে পাঠানো যায় না。")
        
        return
    
    # If not replying to anyone, just acknowledge
    await update.message.reply_text("💬 আপনার মিডিয়া। কারোকে জবাব দিতে চাইলে先 'জবাব দিন' বাটনে ক্লিক করুন。")

async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all users to admin."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    if not user_messages:
        await update.message.reply_text("📝 এখনও কোনো ব্যবহারকারী মেসেজ পাঠায়নি。")
        return
    
    users_list = []
    for user_id, info in user_messages.items():
        users_list.append(f"👤 {info['name']} (@{info.get('username', 'no_username')}) - ID: {user_id}")
    
    users_text = "\n".join(users_list[:10])
    if len(user_messages) > 10:
        users_text += f"\n\n... এবং আরও {len(user_messages) - 10} জন ব্যবহারকারী"
    
    await update.message.reply_text(f"📊 মোট ব্যবহারকারী: {len(user_messages)}\n\n{users_text}")

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Broadcast message to all users (admin only)."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    if not context.args:
        await update.message.reply_text("❌ ব্যবহার: /broadcast <message>\n\nউদাহরণ: /broadcast Hello everyone!")
        return
    
    broadcast_text = " ".join(context.args)
    success_count = 0
    fail_count = 0
    
    await update.message.reply_text("📢 ব্রডকাস্ট শুরু হচ্ছে...")
    
    for user_id in user_messages.keys():
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"📢 অ্যাডমিনের ব্রডকাস্ট:\n\n{broadcast_text}"
            )
            success_count += 1
        except Exception as e:
            logger.error(f"Error broadcasting to user {user_id}: {e}")
            fail_count += 1
    
    await update.message.reply_text(
        f"✅ ব্রডকাস্ট সম্পূর্ণ!\n\n✅ সফল: {success_count}\n❌ ব্যর্থ: {fail_count}"
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot statistics (admin only)."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    stats_text = f"""
📊 বট পরিসংখ্যান:

👥 মোট ব্যবহারকারী: {len(user_messages)}
📩 মোট মেসেজ: {sum(1 for _ in user_messages.values())}
🔄 pending replies: {len(admin_pending_replies)}

💡 supported media types:
- 📝 Text messages
- 🖼️ Photos 
- 🎥 Videos
- 🔊 Audio/Voice
- 📁 Documents
- 🎭 Stickers
    """
    
    await update.message.reply_text(stats_text)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel the conversation."""
    await update.message.reply_text(
        "❌ অপারেশন বাতিল করা হয়েছে。",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors and send a friendly message."""
    logger.error("Exception while handling an update:", exc_info=context.error)
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ দুঃখিত, কিছু সমস্যা হয়েছে। পরে আবার চেষ্টা করুন。"
        )

def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers first
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("users", users_command))
    application.add_handler(CommandHandler("broadcast", broadcast_command))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("message", message_command)],
        states={
            WAITING_FOR_MESSAGE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_user_message)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    application.add_handler(conv_handler)
    
    # Add callback query handler
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Create custom filters for different media types
    photo_filter = filters.PHOTO & ~filters.User(ADMIN_ID)
    video_filter = filters.VIDEO & ~filters.User(ADMIN_ID)
    attachment_filter = filters.ATTACHMENT & ~filters.User(ADMIN_ID)
    audio_filter = (filters.AUDIO | filters.VOICE) & ~filters.User(ADMIN_ID)
    text_filter = filters.TEXT & ~filters.COMMAND & ~filters.User(ADMIN_ID)
    
    # Media handlers for users
    application.add_handler(MessageHandler(photo_filter, handle_user_photo))
    application.add_handler(MessageHandler(video_filter, handle_user_video))
    application.add_handler(MessageHandler(attachment_filter, handle_user_document))
    application.add_handler(MessageHandler(audio_filter, handle_user_audio))
    application.add_handler(MessageHandler(text_filter, receive_user_message))
    
    # Handle stickers separately by checking message content
    application.add_handler(MessageHandler(
        filters.ALL & ~filters.User(ADMIN_ID) & ~filters.COMMAND,
        lambda update, context: handle_user_sticker(update, context) if update.message.sticker else None
    ))
    
    # Media handler for admin (must be last)
    application.add_handler(MessageHandler(
        (filters.PHOTO | filters.VIDEO | filters.ATTACHMENT | filters.AUDIO | 
         filters.VOICE | filters.TEXT) & filters.User(ADMIN_ID),
        handle_admin_media
    ))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the Bot
    print("🤖 Media Sharing Bot is running... Press Ctrl+C to stop.")
    print(f"👑 Admin ID: {ADMIN_ID}")
    print("📸 Supported media types:")
    print("   - Photos, Videos, Audio, Documents, Stickers")
    print("📋 Admin commands:")
    print("   /users - Show all users")
    print("   /broadcast - Broadcast to all users") 
    print("   /stats - Show statistics")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()