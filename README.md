# Image Based Data Hiding System

A tool to hide secret text messages inside PNG images using **LSB (Least Significant Bit) steganography** and extract them back. Built with Python and Flask.


## How It Works ?

Every pixel in a PNG image has RGB values stored as 8-bit numbers (0–255). The LSB of each value barely affects the color — changing it shifts the value by at most 1, which is almost invisible to the eye.

## Encoder - converts message into bits and writes each bit into a pixel's LSB
## Decoder - Extracts the bits form given image(if exists) and convert them into to message 

## Encoder Core logic 
 ```python 
>>>pixel_value = (pixel_value & 0xFE) | message_bit
```
## Note : A **32-bit header** is added before the message so the decoder knows how many bits to read.


## Project Structure

```
message_ED/
├── app.py                  # Flask server
├── requirements.txt        # required libraries
├── python/                 # Core logic 
│   ├── __init__.py
│   ├── encoder.py          # Hides messages in images
│   └── decoder.py          # Extracts messages from images
└── templates/              # UI (served by Flask)
    ├── index.html           
    ├── style.css            
    └── script.js            
```

---

## Setup

**Requirements:** Python 3.10+

```bash
cd message_ED
pip install -r requirements.txt
```

---

## Run

```bash
python app.py
```


## Features

| Tab | What it does |
|-----|-------------|
| **Encode** | Upload a PNG image + type a secret message → download the stego image |
| **Decode** | Upload a stego PNG image → see the hidden message |

---

## Python Usage

You can also use the encoder/decoder directly in Python:

```python
from python.encoder import encode_image
from python.decoder import decode_image

# Hide a message
stats = encode_image("cover.png", "stego.png", "Secret message!")
print(stats)  # {'capacity_bits': ..., 'bits_used': ..., 'percent_used': ...}

# Recover the message
message = decode_image("stego.png")
print(message)  # "Secret message!"
```

---

## Requirements

```
Refer requiredments.txt
```

---

## Limitations

- **PNG only** — JPEG and lossy formats destroy hidden data
- **Text only** — encodes UTF-8 text, not binary files
- **No encryption** — the message is hidden but not encrypted
- **Sequential embedding** — bits are stored in pixel order (left to right, top to bottom)

---

## License

This project is provided for learning purposes.
