from flask import Flask, request, jsonify
import os
import base64
import io
import google.generativeai as genai
from PIL import Image

app = Flask(__name__)

# Cấu hình API Key (lấy từ biến môi trường trên Render)
API_KEY = os.environ.get("GOOGLE_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash')

# Endpoint kiểm tra server hoạt động (dùng cho UptimeRobot)
@app.route('/')
def home():
    return "CAT Server is running!", 200

# Endpoint xử lý tạo ảnh AI cho Locket
@app.route('/generateFilteredImage', methods=['POST'])
def generate_filter():
    if not model:
        return jsonify({"error": "Chưa cấu hình API Key"}), 500
    try:
        data = request.json
        image_base64 = data.get('image')
        if not image_base64:
            return jsonify({"error": "Không có dữ liệu ảnh"}), 400
        
        # Giải mã ảnh
        image_bytes = base64.b64decode(image_base64)
        img = Image.open(io.BytesIO(image_bytes))
        
        # Gọi AI để phân tích/xử lý ảnh
        prompt = "Hãy phân tích bức ảnh này và trả về một câu mô tả ngắn gọn."
        response = model.generate_content([prompt, img])
        
        return jsonify({
            "status": "success",
            "message": response.text,
            "filteredImage": image_base64 # Trả lại ảnh gốc để Locket không bị lỗi
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
