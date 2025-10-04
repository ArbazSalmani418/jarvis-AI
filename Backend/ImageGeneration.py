import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
import json

# Set API URL and headers
# Using a more reliable model from Hugging Face
API_URL =  "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-dev"
try:
    _api_key = get_key('.env', 'HuggingFaceAPIKey')
except Exception:
    _api_key = os.getenv('HuggingFaceAPIKey')

if not _api_key:
    print("Warning: HuggingFaceAPIKey not found in .env or environment. Image generation will fail until set.")
headers = {"Authorization": f"Bearer {_api_key}"} if _api_key else {}

# Ensure the Data folder exists
if not os.path.exists("Data"):
    os.makedirs("Data")

def open_images(prompt):
    folder_path = r"Data"
    safe_prompt = prompt.replace(" ", "_")
    extensions = ["jpg", "jpeg", "png", "webp", "bmp"]

    for i in range(1, 3):
        opened = False
        for ext in extensions:
            candidate = f"{safe_prompt}{i}.{ext}"
            image_path = os.path.join(folder_path, candidate)
            if os.path.exists(image_path):
                try:
                    img = Image.open(image_path)
                    print(f"Opening image: {image_path}")
                    img.show()
                    sleep(1)
                    opened = True
                    break
                except IOError:
                    print(f"Unable to open {image_path}. Ensure the image file exists and is valid.")
        if not opened:
            print(f"No generated image found for index {i} with base name '{safe_prompt}'.")

async def query(payload):
    try:
        # Hugging Face image endpoints typically return raw image bytes.
        # We return the full response so callers can inspect headers/status.
        response = await asyncio.to_thread(
            requests.post,
            API_URL,
            headers={**headers, "Accept": "image/png"},
            json=payload,
            timeout=180,  # Increased timeout for more reliable response
        )
        
        # Check for 503 status which indicates the model is still loading
        if response.status_code == 503:
            print("Model is still loading, waiting 10 seconds before retry...")
            await asyncio.sleep(10)
            return await query(payload)  # Retry the request
            
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        print(f"Error querying API: {e}")
        return None

async def generate_images(prompt: str):
    tasks = []
    for i in range(2):
        seed = randint(0, 1000000)
        # Improved prompt formatting for better results
        enhanced_prompt = f"{prompt}, high quality, detailed, sharp, 4k resolution, seed={seed}"
        payload = {
            "inputs": enhanced_prompt,
            "parameters": {
                "num_inference_steps": 30,  # More steps for better quality
                "guidance_scale": 7.5      # Standard guidance scale for good results
            }
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    responses = await asyncio.gather(*tasks)

    safe_prompt = prompt.replace(' ', '_')

    for i, resp in enumerate(responses):
        if not resp:
            print(f"No response for image {i + 1}.")
            continue

        try:
            content_type = resp.headers.get("content-type", "").lower()
            ext = "jpg"
            if "png" in content_type:
                ext = "png"
            elif "jpeg" in content_type or "jpg" in content_type:
                ext = "jpg"
            elif content_type.startswith("image/"):
                ext = content_type.split("/", 1)[-1]
            
            # Ensure Data directory exists
            if not os.path.exists("Data"):
                os.makedirs("Data", exist_ok=True)
                
            file_path = fr"Data\{safe_prompt}{i + 1}.{ext}"

            if content_type.startswith("image/") or content_type == "application/octet-stream":
                # Check if we actually got image data
                if len(resp.content) > 100:  # Minimal size check for valid image
                    with open(file_path, "wb") as f:
                        f.write(resp.content)
                    print(f"Successfully saved image {i + 1} to {file_path}")
                else:
                    print(f"Received too small response for image {i + 1}, likely not a valid image")
            else:
                # Likely an error JSON from the API
                try:
                    err = resp.json()
                except ValueError:
                    err = {"error": resp.text[:500]}
                print(f"Unexpected API response for image {i + 1}: {err}")
        except Exception as e:
            print(f"Error saving image {i + 1}: {e}")

def save_image_info_for_gui(prompt: str):
    """Save image information for GUI display"""
    folder_path = r"Data"
    safe_prompt = prompt.replace(" ", "_")
    extensions = ["jpg", "jpeg", "png", "webp", "bmp"]
    
    image_paths = []
    for i in range(1, 5):
        for ext in extensions:
            candidate = f"{safe_prompt}{i}.{ext}"
            image_path = os.path.join(folder_path, candidate)
            if os.path.exists(image_path):
                # Store absolute path so the GUI's HTML <img src> resolves correctly
                image_paths.append(os.path.abspath(image_path))
                break
    
    # Save image paths to a file that GUI can read
    image_info = {
        "prompt": prompt,
        "image_paths": image_paths,
        "count": len(image_paths)
    }
    
    # Ensure output directory exists
    output_dir = os.path.join("Frontend", "Files")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    with open(r"Frontend\Files\GeneratedImages.data", "w", encoding='utf-8') as f:
        f.write(json.dumps(image_info))

def GenerateImages(prompt: str):
    try:
        print(f"Starting image generation for prompt: '{prompt}'")
        asyncio.run(generate_images(prompt))
        # Save image info for GUI display instead of opening externally
        save_image_info_for_gui(prompt)
        open_images(prompt)  # Keep this for backward compatibility
        print("Image generation completed successfully")
        return True
    except Exception as e:
        print(f"Error in GenerateImages: {e}")
        # Create a fallback message for the GUI
        error_info = {
            "prompt": prompt,
            "image_paths": [],
            "count": 0,
            "error": str(e)
        }
        os.makedirs(os.path.join("Frontend", "Files"), exist_ok=True)
        with open(r"Frontend\Files\GeneratedImages.data", "w", encoding='utf-8') as f:
            f.write(json.dumps(error_info))
        return False

# Main execution loop
max_retries = 3
retry_count = 0

while True:
    try:
        # Ensure the control file directory exists
        os.makedirs(os.path.join("Frontend", "Files"), exist_ok=True)
        
        # Check if control file exists, create if not
        control_file = r"Frontend\Files\ImageGeneration.data"
        if not os.path.exists(control_file):
            with open(control_file, "w") as f:
                f.write("False, False")
                
        with open(control_file, "r") as f:
            data = str(f.read())

        parts = [p.strip() for p in data.split(",")]
        if len(parts) != 2:
            # Malformed control file; reset and retry.
            print("Malformed control file, resetting...")
            with open(control_file, "w") as f:
                f.write("False, False")
            sleep(1)
            continue

        prompt, status = parts

        if status.lower() == "true":
            print(f"Generating Images for prompt: '{prompt}'...")
            success = GenerateImages(prompt=prompt)

            with open(control_file, "w") as f:
                # Reset trigger after generation
                f.write("False, False")
                
            if success:
                print("Image generation completed successfully.")
            else:
                print("Image generation failed.")
                
            break
        else:
            sleep(1)

    except Exception as e:
        # Avoid tight loop on errors
        print(f"Image generation loop error: {e}")
        retry_count += 1
        
        if retry_count >= max_retries:
            print(f"Maximum retries ({max_retries}) reached. Exiting.")
            # Create error message for GUI
            error_info = {
                "prompt": prompt if 'prompt' in locals() else "unknown",
                "image_paths": [],
                "count": 0,
                "error": f"Failed after {max_retries} attempts: {str(e)}"
            }
            os.makedirs(os.path.join("Frontend", "Files"), exist_ok=True)
            with open(r"Frontend\Files\GeneratedImages.data", "w", encoding='utf-8') as f:
                f.write(json.dumps(error_info))
            break
            
        sleep(2)  # Longer sleep between retries