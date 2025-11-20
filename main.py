# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import google.generativeai as genai
from base64 import b64decode
from typing import Optional

# --- 1. الإعدادات الأساسية ---
# إعداد تطبيق FastAPI
app = FastAPI()

# إعداد CORS للسماح بالوصول من Lumina Studio
# (نستخدم "*" للسماح بالوصول من أي مصدر مؤقتاً للتبسيط)
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تهيئة Gemini API باستخدام المفتاح السري الموجود على Fly.io
# المفتاح هو: GEMINI_API_KEY
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    # تأكد من أن مكتبة جوجل مهيئة
    genai.configure(api_key=GEMINI_API_KEY) 
else:
    print("Warning: GEMINI_API_KEY not found in environment variables. Analysis will fail.")

# --- 2. تعريف نماذج البيانات (Schema) ---
# النموذج الذي سيتم استقباله من الـ Frontend (geminiService.ts)
class VideoAnalyzeRequest(BaseModel):
    videoBase64: str
    mimeType: str
    prompt: str

# --- 3. الـ Endpoints ---
@app.get("/")
def read_root():
    """تحقق بسيط للتأكد من أن السيرفر يعمل."""
    return {"status": "ok", "message": "Lumina Backend is running on Fly.io!"}

# Endpoint لمعالجة طلب تحليل الفيديو
@app.post("/analyze-video")
async def analyze_video_endpoint(request: VideoAnalyzeRequest):
    """
    يتلقى طلب تحليل فيديو من الـ Frontend، ويحلله باستخدام Gemini.
    """
    try:
        # تأكد من وجود مفتاح API قبل المتابعة
        if not GEMINI_API_KEY:
             raise Exception("API Key is missing on the server.")
             
        # إزالة بادئة Base64 (مثلاً: data:video/mp4;base64,)
        clean_base64 = request.videoBase64.split(",")[1] if "," in request.videoBase64 else request.videoBase64
        
        # تحويل Base64 إلى بايتات
        video_bytes = b64decode(clean_base64)

        # 1. رفع الفيديو لـ Gemini
        video_file = genai.upload_file(file=video_bytes, display_name="uploaded_video", mime_type=request.mimeType)

        # 2. إنشاء المحتوى (التحليل)
        # نستخدم gemini-2.5-flash لسرعة وكفاءة التحليل
        response = genai.GenerativeModel('gemini-2.5-flash').generate_content([
            video_file, 
            request.prompt
        ])
        
        # 3. حذف الملف المرفوع بعد التحليل (مهم جداً!)
        genai.delete_file(video_file.name)
        
        # إرجاع النص الذي قام Gemini بتحليله
        return {"analysis": response.text or "No analysis provided from Gemini."}
    
    except Exception as e:
        print(f"Error during video analysis: {e}")
        return {"error": f"Internal server error: {str(e)}"}