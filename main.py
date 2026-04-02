import os
import json
import random
import asyncio
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from brain import analyze_intent
from integrations.notion_bot import add_task, archive_task_by_name, archive_all_by_category, get_tasks

async def background_worker(intent, tasks, category, update: Update):
    success = True
    if intent == "ADD":
        for t in tasks:
            if not add_task(t, category): success = False
    elif intent == "CLEAR":
        success = archive_all_by_category(category)
    elif intent == "DONE":
        for t in tasks:
            if not archive_task_by_name(t): success = False
    
    if not success:
        await update.message.reply_text(f"Navré Monsieur, mais une erreur est survenue lors de l'enregistrement pour '{category}'.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    user_text = update.message.text

    waiting_msg = await update.message.reply_text("J'analyse cela, Monsieur...")

    is_sarcastic = random.random() < 0.20
    analysis = json.loads(analyze_intent(user_text, sarcastic=is_sarcastic))
    
    intent = analysis.get("intent")
    category = analysis.get("category", "Général")
    tasks = analysis.get("tasks", [])
    reply = analysis.get("reply")

    if intent == "LIST":
        # On attend Notion pour la liste
        res = get_tasks(category_filter=category)
        msg = f"Voici vos notes pour {category}, Monsieur :\n- " + "\n- ".join(res) if res else f"Vos registres '{category}' sont vides, Monsieur."
        await waiting_msg.edit_text(msg)
    elif intent in ["ADD", "DONE", "CLEAR"]:
        # On valide tout de suite et on bosse derrière
        await waiting_msg.edit_text(reply)
        asyncio.create_task(background_worker(intent, tasks, category, update))
    else:
        await waiting_msg.edit_text(reply)

if __name__ == '__main__':
    app = ApplicationBuilder().token(os.getenv("TELEGRAM_TOKEN")).build()
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    app.run_polling()