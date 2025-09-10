#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, ContextTypes, filters, CallbackQueryHandler
import asyncio
from typing import Dict

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration - REPLACE WITH YOUR NEW TOKEN!
BOT_TOKEN = "8429043203:AAH6RCdcFhN_5ypQyTxCwDn8noMilV93FyI"

# Admin ID - REPLACE WITH YOUR ACTUAL ADMIN ID!
ADMIN_ID = 7535271718

# Conversation states
WAITING_FOR_MESSAGE = 1

# Store user messages and admin replies
user_messages = {}  # type: Dict[int, Dict]
admin_pending_replies = {}  # type: Dict[int, int]  # admin_id: user_id

async def start_command(update, context):
    """Send welcome message when the command /start is issued."""
    user = update.effective_user
    welcome_text = (
        f"👋 আসসালামু আলাইকুম {user.first_name}!\n\n"
        "আমি একটি অ্যাডমিন চ্যাট বট। আপনি এখানে অ্যাডমিনের সাথে কথা বলতে পারবেন।\n\n"
        "📋 ব্যবহারের 방법:\n"
        "/message - অ্যাডমিনকে মেসেজ পাঠান\n"
        "/help - সাহায্য পান\n\n"
        "আপনার যেকোনো প্রশ্ন বা মেসেজ অ্যাডমিনকে পাঠাতে পারেন।"
    )
    await update.message.reply_text(welcome_text)

async def help_command(update, context):
    """Send help message when the command /help is issued."""
    user = update.effective_user
    help_text = ""
    
    if user.id == ADMIN_ID:
        help_text = (
            "🤖 অ্যাডমিন সাহায্য:\n\n"
            "🔹 ব্যবহারকারীর জন্য:\n"
            "/message - অ্যাডমিনকে মেসেজ পাঠান\n"
            "/start - বট শুরু করুন\n\n"
            "🔹 অ্যাডমিনের জন্য:\n"
            "/users - সমস্ত ব্যবহারকারী দেখুন\n"
            "/broadcast - সবাইকে ব্রডকাস্ট মেসেজ পাঠান\n"
            "/stats - বটের পরিসংখ্যান দেখুন"
        )
    else:
        help_text = (
            "🤖 সাহায্য:\n\n"
            "🔹 ব্যবহারকারীর জন্য:\n"
            "/message - অ্যাডমিনকে মেসেজ পাঠান\n"
            "/start - বট শুরু করুন\n\n"
            "💡 টিপস: সরাসরি মেসেজ লিখে পাঠালেও অ্যাডমিনের কাছে চলে যাবে।"
        )
    
    await update.message.reply_text(help_text)

async def message_command(update, context):
    """Start conversation to send message to admin."""
    user = update.effective_user
    
    await update.message.reply_text(
        "💬 অ্যাডমিনকে কী বলতে চান? আপনার মেসেজটি লিখুন:",
        reply_markup=ReplyKeyboardRemove()
    )
    
    return WAITING_FOR_MESSAGE

async def receive_user_message(update, context):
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
        [InlineKeyboardButton("👁️ দেখুন", callback_data=f"view_{user.id}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    username = user.username if user.username else 'no_username'
    admin_message = (
        f"📩 নতুন মেসেজ from {user.first_name} (@{username})\n\n"
        f"💬 মেসেজ: {message_text}\n\n"
        f"🆔 User ID: {user.id}"
    )
    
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
        await update.message.reply_text("❌ মেসেজ পাঠানো যায়নি। পরে আবার চেষ্টা করুন।")
    
    return ConversationHandler.END

async def handle_direct_message(update, context):
    """Handle direct messages from users and forward to admin."""
    user = update.effective_user
    
    # Don't process if user is admin
    if user.id == ADMIN_ID:
        return
    
    message_text = update.message.text or "📷 Photo/File received"
    
    # Forward to admin
    username = user.username if user.username else 'no_username'
    admin_message = (
        f"📩 Direct message from {user.first_name} (@{username})\n\n"
        f"💬 মেসেজ: {message_text}\n\n"
        f"🆔 User ID: {user.id}"
    )
    
    keyboard = [[InlineKeyboardButton("📨 জবাব দিন", callback_data=f"reply_{user.id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_message,
            reply_markup=reply_markup
        )
        
        await update.message.reply_text("✅ আপনার মেসেজ অ্যাডমিনের কাছে পাঠানো হয়েছে!")
    except Exception as e:
        logger.error(f"Error sending direct message to admin: {e}")

async def button_callback(update, context):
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
            f"📨 আপনি {user_name}-কে জবাব দিতে চান। আপনার জবাবটি লিখুন:"
        )
        
    elif data.startswith('view_'):
        user_info = user_messages.get(user_id, {})
        user_name = user_info.get('name', 'Unknown')
        user_message = user_info.get('message', 'No message')
        
        await query.edit_message_text(
            f"👤 User: {user_name}\n💬 Message: {user_message}\n🆔 ID: {user_id}"
        )

async def handle_admin_message(update, context):
    """Handle messages from admin - either replies to users or normal messages."""
    user = update.effective_user
    
    # Only process if user is admin
    if user.id != ADMIN_ID:
        return
    
    # Check if admin is replying to a user
    if user.id in admin_pending_replies:
        user_id = admin_pending_replies[user.id]
        reply_text = update.message.text
        
        try:
            # Send reply to user
            await context.bot.send_message(
                chat_id=user_id,
                text=f"📨 অ্যাডমিনের জবাব:\n\n{reply_text}"
            )
            
            # Confirm to admin
            await update.message.reply_text("✅ জবাব ব্যবহারকারীর কাছে পাঠানো হয়েছে!")
            
            # Remove from pending replies
            del admin_pending_replies[user.id]
            
        except Exception as e:
            logger.error(f"Error sending reply to user {user_id}: {e}")
            await update.message.reply_text(
                "❌ জবাব পাঠানো যায়নি। ব্যবহারকারী বটকে শুরু না করলে জবাব পাঠানো যায় না।"
            )
        
        return
    
    # If not replying, handle as normal admin message (don't forward to admin)
    await update.message.reply_text(
        "💬 আপনার মেসেজটি লিখেছেন। যদি কারোকে জবাব দিতে চান, "
        "তাহলে সেই user-এর মেসেজে 'জবাব দিন' বাটনে ক্লিক করুন।"
    )

async def users_command(update, context):
    """Show all users to admin."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    if not user_messages:
        await update.message.reply_text("📝 এখনও কোনো ব্যবহারকারী মেসেজ পাঠায়নি।")
        return
    
    users_list = []
    for user_id, info in user_messages.items():
        username = info.get('username', 'no_username')
        users_list.append(f"👤 {info['name']} (@{username}) - ID: {user_id}")
    
    users_text = "\n".join(users_list[:10])  # Show first 10 users only
    if len(user_messages) > 10:
        users_text += f"\n\n... এবং আরও {len(user_messages) - 10} জন ব্যবহারকারী"
    
    await update.message.reply_text(f"📊 মোট ব্যবহারকারী: {len(user_messages)}\n\n{users_text}")

async def broadcast_command(update, context):
    """Broadcast message to all users (admin only)."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ ব্যবহার: /broadcast <message>\n\nউদাহরণ: /broadcast Hello everyone!"
        )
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
            await asyncio.sleep(0.1)  # Rate limiting
        except Exception as e:
            logger.error(f"Error broadcasting to user {user_id}: {e}")
            fail_count += 1
    
    await update.message.reply_text(
        f"✅ ব্রডকাস্ট সম্পূর্ণ!\n\n✅ সফল: {success_count}\n❌ ব্যর্থ: {fail_count}"
    )

async def stats_command(update, context):
    """Show bot statistics (admin only)."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ শুধুমাত্র অ্যাডমিন এই কমান্ড ব্যবহার করতে পারেন!")
        return
    
    total_messages = sum(1 for _ in user_messages.values())
    stats_text = (
        f"📊 বট পরিসংখ্যান:\n\n"
        f"👥 মোট ব্যবহারকারী: {len(user_messages)}\n"
        f"📩 মোট মেসেজ: {total_messages}\n"
        f"🔄 pending replies: {len(admin_pending_replies)}\n\n"
        f"💡 টিপস: শুধুমাত্র /message ব্যবহারকারীরাই গণনা করা হয়েছে।"
    )
    
    await update.message.reply_text(stats_text)

async def cancel(update, context):
    """Cancel the conversation."""
    await update.message.reply_text(
        "❌ অপারেশন বাতিল করা হয়েছে।",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

async def error_handler(update, context):
    """Log errors and send a friendly message."""
    logger.error("Exception while handling an update:", exc_info=context.error)
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ দুঃখিত, কিছু সমস্যা হয়েছে। পরে আবার চেষ্টা করুন।"
        )

def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("users", users_command))
    application.add_handler(CommandHandler("broadcast", broadcast_command))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # Conversation handler for sending messages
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
    
    # Add callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Message handlers
    # Admin message handler
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.User(ADMIN_ID), 
        handle_admin_message
    ))
    
    # User message handler
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & ~filters.User(ADMIN_ID), 
        handle_direct_message
    ))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the Bot
    print("🤖 Admin Chat Bot is running... Press Ctrl+C to stop.")
    print(f"👑 Admin ID: {ADMIN_ID}")
    print("📋 Available admin commands:")
    print("   /users - Show all users")
    print("   /broadcast - Broadcast message to all users")
    print("   /stats - Show bot statistics")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()