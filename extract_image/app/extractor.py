import cv2
import base64
from openai import AsyncOpenAI

def image_to_base64(img_np):
    _, buffer = cv2.imencode('.jpg', img_np)
    return base64.b64encode(buffer).decode('utf-8')

async def extract_profile_async(base64_image, openai_key):
    client = AsyncOpenAI(api_key=openai_key)
    prompt = """
        Bạn là một trợ lý AI chuyên trích xuất thông tin từ hình ảnh.
        Nhiệm vụ của bạn là thực hiện các bước sau:
        
        1. Xác minh thông tin trong ảnh

            Kiểm tra xem ảnh có chứa tên shop, tên người gửi, địa chỉ, hoặc số điện thoại hay không.

        2. Trích xuất và trả kết quả

            Nếu ảnh có chứa địa chỉ hoặc số điện thoại, hãy tạo kết quả dưới dạng JSON sau:

            {
            "name": "",
            "address": "",
            "phone": ""
            }

            Nếu thông tin nào không có trong ảnh, giữ nguyên giá trị rỗng "".

        3. Yêu cầu bắt buộc

            - Chỉ trả về một JSON hoàn chỉnh, không kèm bất kỳ lời giải thích, nhận xét hoặc dữ liệu bổ sung nào.
            - Tuyệt đối không được bịa đặt hay suy diễn thông tin.
            - Chỉ ghi nhận thông tin thấy rõ ràng từ ảnh.
            
        4. Định dạng đầu ra
        
            Đầu ra phải là một đoạn JSON duy nhất, sẵn sàng để sử dụng.
        """
    try:
        response = await client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": [{
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                    }]
                }
            ],
            temperature=0.0,
            top_p=1.0,
            max_tokens=100,
            response_format={ "type": "json_object" }
        )
        return response.choices[0].message.content
    except Exception as e:
        return {"error": "OpenAI API failed", "detail": str(e)}
