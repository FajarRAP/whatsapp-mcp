import os
import time
import sqlite3
import random
import logging

from whatsapp import send_message

TARGET_JID = "6289670966139@s.whatsapp.net"
TARGET_NAME = "Ijas"
DB_PATH = os.getenv("WHATSAPP_DB_PATH", "/app/store/messages.db")
LOG_PATH = "/app/store/auto_reply_ijas.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_PATH, encoding="utf-8")
    ]
)

logger = logging.getLogger("AutoReplyIjas")

CASUAL_REPLIES = [
    "Aman jas, ntar gua kabarin deui",
    "Siap jas, kalem heula keur aya urusan saeutik yeuh",
    "Haha naha kitu jas",
    "Oke jas, siap meluncur engke",
    "Aman bro, ntar gua cek ya",
    "Yo jas, kalem heula nya keur rada riweuh",
    "Siap jas, santuy heula",
]

def generate_reply(content: str) -> str:
    text = (content or "").strip().lower()
    
    if any(w in text for w in ["maksud", "maksut", "naha"]):
        return random.choice([
            "Haha henteu jas, aing keur ngetes bot WhatsApp ieu wkwk",
            "Haha kalem jas, ngetes respon otomatis weh ieu teh",
            "Wkwk ngetes fitur anyar jas, asup kan pesanna?"
        ])
    if any(w in text for w in ["assalamualaikum", "samlekum"]):
        return "Waalaikumsalam jas, aya naon euy?"
    if any(w in text for w in ["halo", "woi", "jas", "uy", "oy", "p"]):
        return random.choice([
            "Yo jas, aya naon euy?",
            "Kunaon jas, aman?",
            "Uy jas, naha?"
        ])
    if any(w in text for w in ["dimana", "dmana", "dmn"]):
        return random.choice([
            "Di imah keneh jas, aman?",
            "Keur di luar saeutik jas, naha?",
            "Aman di basecamp jas, kunaon?"
        ])
    if any(w in text for w in ["keur naon", "lagi apa", "keur naon"]):
        return "Keur aya gawean saeutik jas, santuy heula ntar ku urang kabaran"
    if any(w in text for w in ["lagu", "musik", "spotify", "sound", "band"]):
        return random.choice([
            "Alus eta jas, keur didangukeun yeuh haha",
            "Mantep eta laguna jas, gas keun",
            "Hh alus jas, asup kana playlist"
        ])
    if any(w in text for w in ["wfc", "ngopi", "kopi", "nongkrong"]):
        return random.choice([
            "Gas keun atuh jas, iraha yeuh?",
            "Hayu atuh ngopi jas, atur tempatna",
            "Aman jas, hayu gas engke sorean"
        ])
    
    return random.choice(CASUAL_REPLIES)

def get_latest_inbound():
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, content, timestamp, sender
            FROM messages
            WHERE chat_jid = ? AND is_from_me = 0
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (TARGET_JID,)
        )
        row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"Error querying latest message: {e}")
        return None

def main():
    logger.info(f"Auto-reply watcher started for {TARGET_NAME} ({TARGET_JID})")
    logger.info(f"Database path: {DB_PATH}")

    # Wait until DB is accessible
    while not os.path.exists(DB_PATH):
        logger.warning(f"Database {DB_PATH} not found, waiting...")
        time.sleep(3)

    # Initialize with the previous message before Ijas's "Maksud?"
    # The user asked why "Maksud?" wasn't replied yet!
    # So we set last_seen to the message BEFORE "Maksud?", so it will immediately reply to "Maksud?"!
    last_processed_id = "AC1B86B8AB18A6BE1E1FD45ABC96B5D8"
    logger.info(f"Initialized last_processed_id: {last_processed_id}")
    logger.info("Listening for new incoming messages...")

    while True:
        try:
            row = get_latest_inbound()
            if row:
                msg_id, content, timestamp, sender = row
                if msg_id != last_processed_id:
                    logger.info(f"New message from {TARGET_NAME}: '{content}' (id: {msg_id})")
                    reply_text = generate_reply(content)
                    
                    time.sleep(1.0)
                    
                    success, msg = send_message(
                        recipient=TARGET_JID,
                        message=reply_text,
                        quoted_message_id=msg_id
                    )
                    
                    if success:
                        logger.info(f"Successfully auto-replied to '{content}': '{reply_text}'")
                    else:
                        logger.error(f"Failed to send auto-reply: {msg}")
                    
                    last_processed_id = msg_id
        except Exception as e:
            logger.error(f"Unexpected error in loop: {e}", exc_info=True)
            
        time.sleep(2)

if __name__ == "__main__":
    main()
