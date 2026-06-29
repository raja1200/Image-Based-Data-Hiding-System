
from __future__ import annotations

import os                    #to check image exists in os
from pathlib import Path     #to create directories

import numpy as np
from PIL import Image     #pillow module to open and save images


# Number of bits used for the length-prefix header.
HEADER_BITS = 32


class EncoderError(Exception):      #custom error
    """Raised when encoding fails due to invalid inputs or capacity limits."""


def _validate_output_path(output_path: str) -> None:    
    #input - output_path , output - str , return - none
    if not output_path.lower().endswith(".png"):
        raise EncoderError(
            f"Output path must end with '.png' (got '{output_path}'). "
            "JPEG and other lossy formats destroy LSB data."
        )


def _message_to_bits(message: str) -> str:
    #input - message , output - str , return - str
    message_bytes = message.encode("utf-8")  #text into bytes ('A' -> b'A' -> 65)
    #return "".join(format(byte, "08b") for byte in message_bytes)
    message_bits = ""
    for byte in message_bytes:
        message_bits = message_bits + format(byte , "08b")  #formatting representation
    return message_bits


def _build_payload(message: str) -> str:
    #input - message , output - str , return - str
  
    message_bits = _message_to_bits(message)  #calls the previous function
    header = format(len(message_bits), "032b")   #message length converted into 32bit binary 
    return header + message_bits


def encode_image(input_path: str, output_path: str, message: str) -> dict:
    #input - (input_path,output_path,message) , output - (str,str,str) , return - dictionary
 
    _validate_output_path(output_path)  #first function - to ensure PNG format

    if not os.path.isfile(input_path):   #check whether the file exists
        raise FileNotFoundError(f"Cover image not found: '{input_path}'")

    try:
        image = Image.open(input_path).convert("RGB") #opening input image and ensure every pixel contains three values(RGB values)
    except Exception as exc:
        raise EncoderError(f"Could not open image '{input_path}': {exc}") from exc

    pixels = np.array(image).flatten() #matrix array to one-dimensional array 
    capacity_bits = len(pixels)  # one LSB per pixel-channel value , capacity of the image

    payload = _build_payload(message) #call _build_payload function , it create header+message
    bits_needed = len(payload)

    if bits_needed > capacity_bits:
        raise EncoderError(
            f"Message is too large for this image. "
            f"Need {bits_needed} bits but image only has {capacity_bits} LSB slots "
            f"({capacity_bits // 8} bytes). "
            f"Reduce the message or use a larger cover image."
        )
# ----------------------------------------------------------------------------------------------------------------------
    # --- Embed bits into LSBs ---
    for i, bit_char in enumerate(payload):
        bit = int(bit_char)
        pixels[i] = (pixels[i] & 0xFE) | bit  # clear LSB, then set it

    # --- Save stego image ---
    stego_array = pixels.reshape(np.array(image).shape)
    stego_image = Image.fromarray(stego_array.astype(np.uint8), "RGB")

    # Ensure parent directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    stego_image.save(output_path, format="PNG")

    return {
        "capacity_bits": capacity_bits,
        "bits_used": bits_needed,
        "percent_used": round(bits_needed / capacity_bits * 100, 4),
    }
