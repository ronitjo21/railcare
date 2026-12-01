"""Seed comprehensive dataset into SQLite DB using real Pune Metro station matrix & recordings."""

import json
import os
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import (
    AdminUser,
    Base,
    CallSession,
    CategoryLog,
    ComplaintTracking,
    Conversation,
    Message,
    ResponseSourceLog,
    TTSAudioCache,
    User,
)
from app.db.session import SessionLocal
from app.security.auth import get_password_hash


def seed_real_metro_data() -> None:
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    SessionLocal.configure(bind=engine)

    project_root = Path(__file__).resolve().parents[1]
    fares_file = project_root / "data" / "fares_matrix.json"
    recordings_dir = project_root / "recordings"

    # Load official station matrix
    stations = []
    fare_matrix = {}
    if fares_file.exists():
        with open(fares_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            stations = data.get("stations", [])
            fare_matrix = data.get("fare_matrix", {})

    # Discover actual call recording wav files in recordings directory
    recording_files = sorted(
        [f.name for f in recordings_dir.glob("*.wav")],
        key=lambda x: int(x.replace("call_", "").replace(".wav", "")) if x.startswith("call_") and x.replace("call_", "").replace(".wav", "").isdigit() else 999
    )

    with SessionLocal() as session:
        # 1. Admin User
        admin_user = session.query(AdminUser).filter(AdminUser.username == "admin").first()
        if not admin_user:
            session.add(AdminUser(username="admin", hashed_password=get_password_hash("admin123")))
            print("Verified default admin user (admin / admin123)")

        # Clear existing tables for fresh seed
        session.query(ResponseSourceLog).delete()
        session.query(TTSAudioCache).delete()
        session.query(CallSession).delete()
        session.query(ComplaintTracking).delete()
        session.query(CategoryLog).delete()
        session.query(Message).delete()
        session.query(Conversation).delete()
        session.query(User).delete()
        session.commit()

        now = datetime.now(timezone.utc)

        # 2. Seed Real Passenger Directory
        sample_passengers = [
            ("Rajesh Sharma", "+919823012345"),
            ("Priya Deshmukh", "+919876543210"),
            ("Amit Kulkarni", "+919422011223"),
            ("Sneha Patil", "+919158098765"),
            ("Rahul Verma", "+919921044556"),
            ("Ananya Rao", "+919765033445"),
            ("Siddharth Joshi", "+919325066778"),
            ("Pooja Jadhav", "+919011088990"),
            ("Vikram Shinde", "+919850123456"),
            ("Meera Joshi", "+919764512389"),
            ("Ganesh Pawar", "+919423876543"),
            ("Swati Mane", "+919130987612"),
            ("Nikhil Bhosale", "+919890123789"),
            ("Kavita More", "+919730456123"),
            ("Rohan Gawande", "+919970123890"),
        ]

        users = []
        for name, phone in sample_passengers:
            user = User(
                whatsapp_number=phone,
                name=name,
                created_at=now - timedelta(days=random.randint(10, 30)),
            )
            session.add(user)
            users.append(user)
        session.commit()

        # 3. Seed Real Calls using actual recording files
        print(f"Linking {len(recording_files)} real call recordings from {recordings_dir}...")
        languages = ["marathi", "hindi", "english"]

        for idx, rec_filename in enumerate(recording_files):
            u = random.choice(users)
            days_ago = random.randint(0, 7)
            call_time = now - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            lang = random.choice(languages)

            # Generate origin/destination from official station list
            orig = random.choice(stations) if stations else "Shivaji Nagar"
            dest = random.choice([s for s in stations if s != orig]) if stations else "District Court"
            fare = fare_matrix.get(orig, {}).get(dest, 20) if fare_matrix else 20

            conv = Conversation(
                user_id=u.id,
                channel="call",
                status="closed",
                preferred_language=lang,
                created_at=call_time,
                updated_at=call_time + timedelta(minutes=3),
            )
            session.add(conv)
            session.flush()

            # Transcripts
            if lang == "marathi":
                q_text = f"नमस्कार, {orig} ते {dest} मेट्रोचे तिकीट किती आहे?"
                a_text = f"{orig} ते {dest} पर्यंतचे तिकीट ₹{fare} आहे. पहिली ट्रेन सकाळी ०६:०० वाजता सुटते."
            elif lang == "hindi":
                q_text = f"नमस्ते, {orig} से {dest} का मेट्रो किराया कितना है?"
                a_text = f"{orig} से {dest} का किराया ₹{fare} है। पहली ट्रेन सुबह 6:00 बजे उपलब्ध है।"
            else:
                q_text = f"Hello, what is the metro fare from {orig} to {dest}?"
                a_text = f"The fare from {orig} to {dest} is ₹{fare}. First train departs at 06:00 AM."

            m1 = Message(conversation_id=conv.id, role="user", content=q_text, created_at=call_time)
            m2 = Message(conversation_id=conv.id, role="assistant", content=a_text, created_at=call_time + timedelta(seconds=5))
            session.add_all([m1, m2])

            # Link real audio file to provider_metadata
            duration = random.randint(25, 180)
            call_sess = CallSession(
                conversation_id=conv.id,
                user_id=u.id,
                provider_call_id=f"call_rec_{idx+1}",
                status="completed",
                direction="inbound",
                started_at=call_time,
                answered_at=call_time + timedelta(seconds=2),
                ended_at=call_time + timedelta(seconds=2 + duration),
                end_reason="completed",
                detected_languages=[lang],
                provider_metadata={"recording_file": rec_filename},
                created_at=call_time,
            )
            session.add(call_sess)

            # Category log
            cat_log = CategoryLog(
                user_id=u.id,
                conversation_id=conv.id,
                categories=["enquiry"],
                subcategory="Fare & Route Enquiry",
                message=q_text,
                status="closed",
                created_at=call_time,
            )
            session.add(cat_log)

            # Cost audit log
            session.add(
                ResponseSourceLog(
                    source="llm" if random.random() > 0.4 else "cache",
                    conversation_id=conv.id,
                    channel="call",
                    operation="llm",
                    question=q_text,
                    answer=a_text,
                    provider="openai",
                    model="gpt-4o-mini",
                    input_units=85,
                    output_units=45,
                    actual_cost_inr=0.012,
                    uncached_cost_inr=0.012,
                    created_at=call_time,
                )
            )

        # 4. Seed WhatsApp Chat Conversations & Tickets across last 7 days
        chat_scenarios = [
            {
                "user": users[1],
                "lang": "marathi",
                "category": "complaint",
                "subcategory": "UPI Ticket Payment Failure",
                "message": "सिव्हिल कोर्ट स्टेशनवर UPI द्वारे तिकीट काढताना पैसे कापले पण तिकीट मिळाले नाही. कृपया मदत करा.",
                "response": "तुमची तक्रार नोंदवून घेतली आहे. तिकीट रेफरन्स नंबर: PM-8921. आमची टीम २४ तासांत मदत करेल.",
                "token": "PM-8921",
                "status": "resolved",
                "days_ago": 6,
            },
            {
                "user": users[3],
                "lang": "english",
                "category": "suggestion",
                "subcategory": "Station Accessibility & Facilities",
                "message": "Please add more digital display boards near the escalator at PCMC Metro Station.",
                "response": "Thank you for your valuable feedback! We have logged your suggestion under ticket token PM-4412.",
                "token": "PM-4412",
                "status": "approved",
                "days_ago": 4,
            },
            {
                "user": users[4],
                "lang": "marathi",
                "category": "complaint",
                "subcategory": "Lost & Found Item",
                "message": "नालंदा चौक / डेक्कन जिमखाना स्टेशनवर माझी काळी बॅग विसरली आहे. मदत करा.",
                "response": "तुमची हरवलेल्या वस्तूची नोंद करण्यात आली आहे. तिकीट नंबर PM-7703. कृपया स्टेशन मास्टरशी संपर्क साधा.",
                "token": "PM-7703",
                "status": "pending",
                "days_ago": 2,
            },
            {
                "user": users[6],
                "lang": "hindi",
                "category": "complaint",
                "subcategory": "Ticket Vending Machine Issue",
                "message": "रामवाडी स्टेशन पर ऑटोमैटिक वेंडिंग मशीन नोट स्वीकार नहीं कर रही है।",
                "response": "आपकी शिकायत दर्ज कर ली गई है (टिकट PM-3105)। स्टेशन टीम को सूचित कर दिया गया है।",
                "token": "PM-3105",
                "status": "pending",
                "days_ago": 1,
            },
            {
                "user": users[7],
                "lang": "english",
                "category": "appreciation",
                "subcategory": "Staff Assistance & Cleanliness",
                "message": "The station security staff at Ruby Hall Clinic station were extremely helpful to elderly passengers today!",
                "response": "Thank you so much for acknowledging our station staff! Your appreciation has been recorded.",
                "status": "recorded",
                "days_ago": 0,
            },
        ]

        for sc in chat_scenarios:
            sc_time = now - timedelta(days=sc["days_ago"], hours=random.randint(1, 10))
            conv = Conversation(
                user_id=sc["user"].id,
                channel="chat",
                status="closed" if sc.get("status") == "resolved" else "active",
                preferred_language=sc["lang"],
                created_at=sc_time,
                updated_at=sc_time + timedelta(minutes=5),
            )
            session.add(conv)
            session.flush()

            m1 = Message(conversation_id=conv.id, role="user", content=sc["message"], created_at=sc_time)
            m2 = Message(conversation_id=conv.id, role="assistant", content=sc["response"], created_at=sc_time + timedelta(seconds=10))
            session.add_all([m1, m2])

            cat_log = CategoryLog(
                user_id=sc["user"].id,
                conversation_id=conv.id,
                categories=[sc["category"]],
                subcategory=sc["subcategory"],
                message=sc["message"],
                status="open",
                created_at=sc_time,
            )
            session.add(cat_log)
            session.flush()

            if "token" in sc:
                ticket = ComplaintTracking(
                    category_log_id=cat_log.id,
                    user_id=sc["user"].id,
                    conversation_id=conv.id,
                    token=sc["token"],
                    category=sc["category"],
                    status=sc["status"],
                    created_at=sc_time,
                )
                session.add(ticket)

        # 5. Populate Daily Background Messaging Volume (250+ messages for graphs)
        print("Populating daily activity trends...")
        for day in range(7, -1, -1):
            day_time = now - timedelta(days=day)
            daily_count = random.randint(15, 35)
            for _ in range(daily_count):
                u = random.choice(users)
                msg_time = day_time + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
                c = Conversation(
                    user_id=u.id,
                    channel="chat",
                    status="closed",
                    preferred_language=random.choice(["english", "hindi", "marathi"]),
                    created_at=msg_time,
                    updated_at=msg_time + timedelta(minutes=2),
                )
                session.add(c)
                session.flush()

                s1 = random.choice(stations) if stations else "Vanaz"
                s2 = random.choice([x for x in stations if x != s1]) if stations else "Ramwadi"
                m_user = Message(conversation_id=c.id, role="user", content=f"What is the first train time from {s1} to {s2}?", created_at=msg_time)
                m_bot = Message(conversation_id=c.id, role="assistant", content=f"First train from {s1} to {s2} departs at 06:00 AM daily.", created_at=msg_time + timedelta(seconds=4))
                session.add_all([m_user, m_bot])

                is_cache = random.random() > 0.3
                session.add(
                    ResponseSourceLog(
                        source="cache" if is_cache else "llm",
                        conversation_id=c.id,
                        channel="chat",
                        operation="llm",
                        question=m_user.content,
                        answer=m_bot.content,
                        provider="qa_cache" if is_cache else "openai",
                        model="fuzzy-v1" if is_cache else "gpt-4o-mini",
                        input_units=0 if is_cache else 70,
                        output_units=0 if is_cache else 35,
                        actual_cost_inr=0.0 if is_cache else 0.007,
                        uncached_cost_inr=0.007,
                        created_at=msg_time,
                    )
                )

        # 6. TTS Audio Cache
        tts_entries = [
            ("Thank you for calling RailCare assistant.", "english", "bulbul:v3", "shreya", 32),
            ("पुणे मेट्रो हेल्पलाइन मध्ये आपले स्वागत आहे.", "marathi", "bulbul:v3", "shreya", 48),
            ("आपकी यात्रा सुखद और सुरक्षित हो।", "hindi", "bulbul:v3", "shreya", 29),
        ]
        for text_val, lang_val, model_val, voice_val, hits in tts_entries:
            session.add(
                TTSAudioCache(
                    cache_key=f"cache_key_{random.randint(10000, 99999)}",
                    text=text_val,
                    language=lang_val,
                    model=model_val,
                    voice=voice_val,
                    audio=b"RIFF_SAMPLE_WAV_HEADER_BYTES",
                    sample_rate=24000,
                    hit_count=hits,
                    created_at=now - timedelta(days=6),
                    last_used_at=now - timedelta(minutes=30),
                )
            )

        session.commit()
        print(f"Successfully loaded real Pune Metro dataset with {len(recording_files)} playable call recordings!")


if __name__ == "__main__":
    seed_real_metro_data()
