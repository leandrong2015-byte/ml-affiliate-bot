import os
import re
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# =============================================
# CONFIGURAÇÕES
# =============================================

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "SEU_TOKEN_AQUI")
AFF_ID = "leandrong"

# =============================================
# FLASK - Mantém o Replit ativo
# =============================================

app_flask = Flask(__name__)

@app_flask.route("/")
def home():
    return "Bot rodando!", 200

def run_flask():
    app_flask.run(host="0.0.0.0", port=8080)

# =============================================
# FUNÇÕES DO BOT
# =============================================

def detectar_link_ml(texto):
    """Detecta links do Mercado Livre no texto."""
    padrao = r'https?://[^\s]*(?:mercadolivre\.com\.br|mercadopago\.com\.br|meli\.la|mercadoshops\.com\.br|mlb\.me)[^\s]*'
    links = re.findall(padrao, texto)
    return links

def adicionar_aff_id(url, aff_id):
    """Adiciona o aff_id na URL corretamente."""
    # Remove aff_id existente se houver
    url = re.sub(r'[?&]aff_id=[^&]*', '', url)
    url = re.sub(r'[?&]matt_tool=[^&]*', '', url)

    # Adiciona o aff_id
    if '?' in url:
        url = f"{url}&aff_id={aff_id}"
    else:
        url = f"{url}?aff_id={aff_id}"

    return url

# =============================================
# HANDLERS DO TELEGRAM
# =============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Olá! Sou seu conversor de links de afiliado do Mercado Livre.\n\n"
        "📌 Me manda qualquer link do ML e eu devolvo com seu aff_id já embutido!\n\n"
        "Funciona com:\n"
        "• meli.la/XXXXX\n"
        "• mercadolivre.com.br/...\n"
        "• Qualquer link do ML"
    )

async def processar_mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text

    links = detectar_link_ml(texto)

    if not links:
        await update.message.reply_text(
            "⚠️ Não encontrei nenhum link do Mercado Livre na sua mensagem.\n"
            "Me manda um link do ML e eu converto pra você!"
        )
        return

    resposta = "✅ Link(s) convertido(s) com seu aff_id:\n\n"
    for link in links:
        link_convertido = adicionar_aff_id(link, AFF_ID)
        resposta += f"🔗 {link_convertido}\n\n"

    await update.message.reply_text(resposta.strip())

# =============================================
# MAIN
# =============================================

def main():
    # Inicia Flask em thread separada
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()

    # Inicia o bot
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, processar_mensagem))

    print("🤖 Bot iniciado!")
    app.run_polling()

if __name__ == "__main__":
    main()
