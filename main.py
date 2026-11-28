import os
import asyncio
import feedparser
import requests
from telegram import Bot
from groq import Groq

# --- الإعدادات ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

groq_client = Groq(api_key=GROQ_API_KEY)

def get_news():
    feeds = [
        "https://www.mining.com/feed/",
        "https://www.fxstreet.com/rss/news",
        "https://www.investing.com/rss/news_25.rss",
        "https://www.kitco.com/rss/KitcoNews.xml"
    ]
    # الكلمات المفتاحية: الذهب، الفضة، النحاس، الدولار، الفيدرالي، التضخم
    keywords = ["gold", "xau", "silver", "copper", "metal", "mining", "dollar", "fed", "inflation", "usd", "treasury", "yield"]
    news_list = []
    
    for url in feeds:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:15]:
                title = entry.get('title', '')
                summary = entry.get('summary', '')
                text = (title + " " + summary).lower()
                if any(kw in text for kw in keywords):
                    clean_title = requests.utils.unquote(title).replace('<b>', '').replace('</b>', '')
                    news_list.append(f"- {clean_title}")
        except:
            continue
            
    news_list = list(dict.fromkeys(news_list))
    return "\n".join(news_list[:12]) # ناخدو 12 خبر

def summarize_news(news_text):
    prompt = f"""
    أنت محلل اقتصادي خبير في أسواق المعادن والعملات. لديك هذه الأخبار:
    {news_text}
    
    لخصها في 4 نقاط أساسية، واشرح العلاقة بينها وبين الذهب:
    1. تأثير الأخبار على الذهب (إيجابي/سلبي) وعلاش.
    2. تأثيرها على الدولار (DXY) وعوائد السندات.
    3. تأثيرها على الفضة (كملاذ آمن وصناعي) والنحاس (كاقتصاد).
    4. خلاصة: واش الأخبار كتدعم الصعود ولا الهبوط ديال الذهب دابا؟
    استعمل لغة عربية واضحة ومباشرة.
    """
    try:
        res = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        return res.choices[0].message.content
    except Exception as e:
        return f"⚠️ تعذر تلخيص الأخبار: {str(e)[:50]}"

async def main():
    bot = Bot(token=TELEGRAM_TOKEN)
    news = get_news()
    
    if not news:
        print("لا توجد أخبار جديدة.")
        return
        
    summary = summarize_news(news)
    
    message = f"""
📰 **تقرير الأخبار الشامل (الذهب، الدولار، المعادن)** 📰

{summary}

---
📋 **عناوين الأخبار:**
{news}
    """
    
    await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode='Markdown')
    print("تم إرسال التقرير بنجاح.")

if __name__ == "__main__":
    asyncio.run(main())


