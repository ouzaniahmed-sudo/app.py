import streamlit as st
import cv2
import numpy as np
import os

# إعدادات الصفحة
st.set_page_config(page_title="صانع الفيديو الناعم", layout="wide")
st.title("🎬 تطبيق دمج الصور إلى فيديو بتأثير ناعم")
st.write("قم برفع الصور المتسلسلة وسنقوم بدمجها بفلاتر Cross-Fade.")

# رفع الصور
uploaded_files = st.file_uploader(
    "اختر الصور (يفضل ترتيب الأسماء عددياً: 1.jpg, 2.jpg...)", 
    type=['png', 'jpg', 'jpeg'], 
    accept_multiple_files=True
)

# زر التشغيل
if st.button("إنشاء الفيديو"):
    if not uploaded_files:
        st.error("الرجاء رفع صور أولاً!")
    else:
        with st.spinner('جاري معالجة الصور وإنشاء الفيديو...'):
            # تحضير القوائم
            frames = []
            
            # قراءة الصور المرفقة وتحويلها لصيغة OpenCV
            for file in uploaded_files:
                file_bytes = np.asarray(bytearray(file.read()), dtype=np.uint8)
                img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                if img is not None:
                    frames.append(img)
            
            if len(frames) < 2:
                st.error("يجب رفع صورتين على الأقل لعمل فيديو!")
            else:
                # إعدادات الفيديو
                height, width, layers = frames[0].shape
                fps = 30
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                output_path = "output_video.mp4"
                video = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
                
                transition_duration = 15 # مدة التلاشي
                
                # معالجة الفريمات (نفس منطق الكود السابق)
                for i in range(len(frames) - 1):
                    img1 = frames[i]
                    img2 = cv2.resize(frames[i+1], (width, height))
                    
                    # تكرار الفريم الواحد لمدة بسيطة قبل التلاشي
                    for _ in range(5): 
                        video.write(img1)
                    
                    # تأثير التلاشي
                    for j in range(1, transition_duration + 1):
                        alpha = j / transition_duration
                        beta = 1.0 - alpha
                        blended_frame = cv2.addWeighted(img1, alpha, img2, beta, 0.0)
                        video.write(blended_frame)
                
                # كتابة آخر فريم
                for _ in range(10):
                    video.write(frames[-1])
                
                video.release()
                
                # عرض النتيجة
                st.success("تم إنشاء الفيديو بنجاح!")
                with open(output_path, 'rb') as video_file:
                    video_bytes = video_file.read()
                st.video(video_bytes)
                
                # زر تحميل
                st.download_button(
                    label="تحميل الفيديو",
                    data=video_bytes,
                    file_name="final_smooth_video.mp4",
                    mime="video/mp4"
                )
