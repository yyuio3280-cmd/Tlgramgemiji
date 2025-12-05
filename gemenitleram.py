import os
import logging
import json
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. إعداد المتغيرات والمفاتيح السرية
# تم وضع المفاتيح مباشرة هنا للعمل في بيئة Pydroid 3.
# تذكر، هذه الممارسة غير آمنة!
TELEGRAM_TOKEN = "7526650349:AAHNqUQ1W9gG7X68afZBQhM40WerPVHcbKc"
GEMINI_API_KEY = "AIzaSyAX2L3SNyux7Q8Dp8h2GweeaQ-EA3PrmHY"

# إعداد السجلات (Log)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# عنوان واجهة برمجة تطبيقات Gemini
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

# 2. الدوال الأساسية للبوت

# دالة الاستجابة لأمر /start
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ترسل رسالة ترحيب عندما يستخدم المستخدم أمر /start."""
    await update.message.reply_text('مرحباً! أنا بوت مساعد، أسألني أي شيء وسأجيبك باستخدام Gemini.')


# دالة معالجة جميع رسائل المستخدم
async def gemini_response(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """تعالج رسالة المستخدم وترسلها إلى Gemini للحصول على رد باستخدام requests."""
    
    if not GEMINI_API_KEY:
        await update.message.reply_text('عذراً، المفتاح السري (GEMINI_API_KEY) غير مُعيّن.')
        return

    # نص رسالة المستخدم
    user_query = update.message.text
    
    # رسالة مؤقتة لتوضيح أن البوت يعمل
    typing_message = await update.message.reply_text('جاري التفكير والبحث عن إجابة...')

    # بناء حمولة (Payload) الطلب
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "contents": [
            {"role": "user", "parts": [{"text": user_query}]}
        ]
    }
    
    # بناء عنوان URL الكامل مع المفتاح
    full_url = f"{GEMINI_API_URL}?key={GEMINI_API_KEY}"

    try:
        # إرسال طلب POST إلى Gemini API
        response = requests.post(full_url, headers=headers, data=json.dumps(payload))
        response.raise_for_status() # إطلاق خطأ إذا كان الرد غير ناجح (4xx أو 5xx)

        response_json = response.json()
        
        # استخراج النص من الرد
        # التأكد من هيكل الرد وعدم وجود أخطاء حجب (block safety)
        generated_text = response_json.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'تعذر الحصول على إجابة، قد يكون السؤال خارج نطاق إمكانياتي أو محجوبًا.')

        # الرد على المستخدم
        await typing_message.delete()
        await update.message.reply_text(generated_text)

    except requests.exceptions.RequestException as e:
        logger.error(f"HTTP Request Error: {e}")
        await typing_message.delete()
        await update.message.reply_text(f'عذراً، حدث خطأ في الاتصال بالإنترنت أو واجهة API. يرجى التحقق من المفتاح.')
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        await typing_message.delete()
        await update.message.reply_text('عذراً، حدث خطأ غير متوقع في معالجة الرد.')


# 3. دالة تشغيل البوت الرئيسية
def main() -> None:
    """دالة التشغيل الرئيسية."""
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN مفقود، فشل في البناء.")
        return

    # إنشاء التطبيق وتمرير التوكن
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # إضافة المعالجات (Handlers)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, gemini_response))

    # تشغيل البوت
    print("Bot is running...")
    # استخدام run_polling لبدء الاستماع إلى الرسائل
    application.run_polling(poll_interval=3)

if __name__ == '__main__':
    main()