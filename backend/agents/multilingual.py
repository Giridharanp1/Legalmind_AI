import urllib.request
import urllib.parse
import json
import os

class MultilingualAgent:
    def __init__(self):
        # Mappings from user languages to standard codes
        self.lang_codes = {
            "english": "en",
            "hindi": "hi",
            "tamil": "ta",
            "telugu": "te",
            "kannada": "kn",
            "marathi": "mr"
        }

    def translate(self, text: str, target_lang: str, source_lang: str = "auto") -> str:
        """
        Translates text using Google's free translation endpoint.
        """
        target_code = self.lang_codes.get(target_lang.lower(), target_lang)
        source_code = self.lang_codes.get(source_lang.lower(), source_lang)
        
        if target_code == source_code:
            return text

        try:
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={source_code}&tl={target_code}&dt=t&q={urllib.parse.quote(text)}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                res_data = json.loads(response.read().decode())
                translated_text = "".join([sentence[0] for sentence in res_data[0]])
                return translated_text
        except Exception as e:
            print(f"[Translation Error] Failed to translate to {target_lang}: {e}")
            return text  # Fallback to original text

    def transcribe_voice(self, audio_bytes: bytes, lang: str = "english") -> str:
        """
        Transcribes voice input. In a local environment without Whisper installed,
        simulates transcription of typical legal questions.
        """
        print(f"[Speech-to-Text] Transcribing {len(audio_bytes)} bytes of audio in {lang}...")
        
        # Simulate Whisper result based on language
        lang_lower = lang.lower()
        if lang_lower == "hindi":
            return "मेरे क्या अधिकार हैं और मुझे क्या करना चाहिए?" # What are my rights and what should I do?
        elif lang_lower == "tamil":
            return "எனது உரிமைகள் என்ன, நான் என்ன செய்ய வேண்டும்?"
        elif lang_lower == "telugu":
            return "నా హక్కులు ఏమిటి మరియు నేను ఏమి చేయాలి?"
        elif lang_lower == "kannada":
            # What are my rights and what should I do?
            return "ನನ್ನ ಹಕ್ಕುಗಳು ಯಾವುವು ಮತ್ತು ನಾನು ಏನು ಮಾಡಬೇಕು?"
        elif lang_lower == "marathi":
            return "माझे अधिकार काय आहेत आणि मी काय केले पाहिजे?"
        else:
            return "What are my legal rights and what should my next actions be?"

    def text_to_speech(self, text: str, lang: str = "english") -> str:
        """
        Generates text-to-speech output.
        Returns a mock filepath representing the audio stream.
        """
        print(f"[Text-to-Speech] Generating audio output for text: '{text[:40]}...' in {lang}")
        # In production this generates an audio file. Returning a mock path here:
        return "/api/static/audio/response_audio.mp3"

    def process_multilingual_qa(self, user_query: str, user_lang: str, rag_engine_callback) -> dict:
        """
        1. Translates user query to English.
        2. Queries RAG engine.
        3. Translates RAG answer back to user language.
        """
        user_lang = user_lang.lower()
        
        # Step 1: Translate to English if needed
        english_query = user_query
        if user_lang != "english":
            english_query = self.translate(user_query, target_lang="english", source_lang=user_lang)
            print(f"[Multilingual] Translated Query: '{user_query}' -> '{english_query}'")

        # Step 2: Query RAG
        english_answer = rag_engine_callback(english_query)

        # Step 3: Translate back to user language
        final_answer = english_answer
        if user_lang != "english":
            final_answer = self.translate(english_answer, target_lang=user_lang, source_lang="english")
            print(f"[Multilingual] Translated Response: '{english_answer[:30]}...' -> '{final_answer[:30]}...'")

        audio_url = self.text_to_speech(final_answer, lang=user_lang)

        return {
            "query_original": user_query,
            "query_english": english_query,
            "response_english": english_answer,
            "response_translated": final_answer,
            "audio_url": audio_url
        }
