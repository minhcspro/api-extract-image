import cv2
import numpy as np
import aiohttp
import asyncio
import onnxruntime as ort
from app.extractor import extract_profile_async, image_to_base64

# Load ONNX model
session = ort.InferenceSession("model/detect_bill.onnx", providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name

# Preprocessing function
def preprocess(image, input_size=(640, 640)):
    image_resized = cv2.resize(image, input_size)
    image_rgb = cv2.cvtColor(image_resized, cv2.COLOR_BGR2RGB)
    image_input = image_rgb.transpose(2, 0, 1).astype(np.float32) / 255.0  # CHW
    image_input = np.expand_dims(image_input, axis=0)  # BCHW
    return image_input, image_resized.shape[:2]

# Postprocessing to extract bounding boxes
def postprocess(output, original_shape, input_shape, conf_thres=0.25):
    boxes = []
    scores = []
    class_ids = []

    pred = output[0]  # shape: [1, num_boxes, 85] -> [batch, x1, y1, x2, y2, conf, class scores...]

    for det in pred[0]:
        score = det[4]
        if score < conf_thres:
            continue
        x1, y1, x2, y2 = det[:4]
        boxes.append([x1, y1, x2, y2])
        scores.append(score)
        class_ids.append(int(det[5:].argmax()))

    # Scale boxes back to original size
    scale_y, scale_x = original_shape[0] / input_shape[0], original_shape[1] / input_shape[1]
    scaled_boxes = []
    for box in boxes:
        x1, y1, x2, y2 = box
        scaled_boxes.append([
            int(x1 * scale_x),
            int(y1 * scale_y),
            int(x2 * scale_x),
            int(y2 * scale_y),
        ])
    return scaled_boxes, scores, class_ids

async def fetch_image_from_url(url: str) -> np.ndarray:
    proxy = "http://127.0.0.1:9090"
    connector = aiohttp.TCPConnector(ssl=False)

    async with aiohttp.ClientSession(connector=connector) as session:
        try:
            async with session.get(url, proxy=proxy, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    raise Exception(f"Lỗi tải ảnh từ URL: HTTP {resp.status} - {resp.reason}")
                
                img_bytes = await resp.read()
                if not img_bytes:
                    raise ValueError("Ảnh tải về rỗng.")

                img_array = np.frombuffer(img_bytes, dtype=np.uint8)
                image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                
                if image is None:
                    raise ValueError("Không thể giải mã ảnh (cv2.imdecode trả về None).")

                return image

        except aiohttp.ClientProxyConnectionError as e:
            raise RuntimeError(f"Lỗi kết nối proxy: {str(e)}")
        except aiohttp.ClientConnectionError as e:
            raise RuntimeError(f"Lỗi kết nối mạng: {str(e)}")
        except aiohttp.ClientError as e:
            raise RuntimeError(f"Lỗi HTTP: {str(e)}")
        except asyncio.TimeoutError:
            raise RuntimeError("Quá thời gian khi tải ảnh.")
        except Exception as e:
            raise RuntimeError(f"Lỗi không xác định: {str(e)}")

async def detect_and_extract(image_url: str, openai_key: str):
    try:
        image = await fetch_image_from_url(image_url)
    except Exception as e:
        return {"error": "Không tải được ảnh từ URL", "detail": str(e)}

    input_tensor, input_shape = preprocess(image)
    output = session.run(None, {input_name: input_tensor})
    boxes, scores, class_ids = postprocess(output, image.shape[:2], input_shape)

    tasks = []
    for (x1, y1, x2, y2) in boxes:
        cropped = image[y1:y2, x1:x2]
        base64_img = image_to_base64(cropped)
        tasks.append(extract_profile_async(base64_img, openai_key))

    return await asyncio.gather(*tasks)
