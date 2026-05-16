import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep


print("Program Started...")

# -------------------- PATH SETUP --------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.abspath(os.path.join(os.getcwd(), "..", "Frontend", "Files", "ImageGeneration.data"))
print("Reading from:", DATA_FILE)
DATA_FOLDER = os.path.join(BASE_DIR, "Data")

os.makedirs(DATA_FOLDER, exist_ok=True)

print("Data file path:", DATA_FILE)


# -------------------- OPEN IMAGES --------------------

def open_images(prompt):
    prompt = prompt.replace(" ", "_")
    files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in files:
        image_path = os.path.join(DATA_FOLDER, jpg_file)

        try:
            img = Image.open(image_path)
            print("Opening:", image_path)
            img.show()
            sleep(1)

        except Exception as e:
            print("Image open error:", e)


# -------------------- HUGGINGFACE --------------------

API_URL = "https://api-inference.huggingface.co/hf-inference/models/stabilityai/sdxl-turbo"

headers = {
    "Authorization": f"Bearer {get_key(os.path.join(BASE_DIR,'.env'), 'HuggingFaceAPIKey')}"
}


async def query(payload):
    response = await asyncio.to_thread(
        requests.post,
        API_URL,
        headers=headers,
        json=payload
    )

    if response.headers.get("content-type") != "image/jpeg":
        print("HuggingFace Error:", response.text)
        return None

    return response.content


async def generate_images(prompt: str):
    tasks = []

    for _ in range(4):
        payload = {
            "inputs": f"{prompt}, ultra detailed, 4k, seed={randint(0,1000000)}",
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    image_bytes_list = await asyncio.gather(*tasks)

    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes:
            file_path = os.path.join(
                DATA_FOLDER,
                f"{prompt.replace(' ','_')}{i+1}.jpg"
            )

            with open(file_path, "wb") as f:
                f.write(image_bytes)

            print("Saved:", file_path)


def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)


# -------------------- MAIN LOOP --------------------

while True:
    try:
        print("\nChecking ImageGeneration.data...")

        if not os.path.exists(DATA_FILE):
            print("File not found:", DATA_FILE)
            sleep(2)
            continue

        with open(DATA_FILE, "r") as f:
            Data = f.read().strip()

        print("File Content:", Data)

        if not Data:
            print("File is empty.")
            sleep(2)
            continue

        if "," not in Data:
            print("Wrong format. Use: Prompt,True")
            sleep(2)
            continue

        Prompt, Status = Data.split(",", 1)

        print("Prompt:", Prompt)
        print("Status:", Status)

        if "True" in Status:
            print("\nGenerating Images ...")
            GenerateImages(prompt=Prompt.strip())

            with open(DATA_FILE, "w") as f:
                f.write("False,False")

            print("Finished Successfully ✅")
            break

        else:
            print("Status not True. Waiting...")
            sleep(2)

    except Exception as e:
        print("ERROR:", e)
        sleep(2)
