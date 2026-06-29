
from __future__ import annotations  #allow modern type hints - optional

import os    #to check whether img exists

import numpy as np
from PIL import Image  #Pyhton Imaging Library - to open png images


# Must match the header size used by the encoder.
HEADER_BITS = 32


class DecoderError(Exception):  #custom error
    """Raised when decoding fails due to invalid or corrupted stego data."""


def decode_image(stego_path: str) -> str:
    #input - stego_path , output - str , retrun - str
   
    
    if not os.path.isfile(stego_path):
        raise FileNotFoundError(f"Stego image not found: '{stego_path}'")

    if not stego_path.lower().endswith(".png"):
        raise DecoderError(
            f"Expected a PNG file but got '{stego_path}'. "
            "Non-PNG formats may have destroyed the hidden data via lossy compression."
        )

    try:
        image = Image.open(stego_path).convert("RGB")
    except Exception as exc:
        raise DecoderError(f"Could not open image '{stego_path}': {exc}") from exc

    pixels = np.array(image).flatten()
    total_values = len(pixels)

    if total_values < HEADER_BITS:
        raise DecoderError(
            f"Image is too small to contain a valid header "
            f"(need at least {HEADER_BITS} pixel values, got {total_values})."
        )

    #Read header (first 32 LSBs → message bit-length
    header_bits = "".join(str(pixels[i] & 1) for i in range(HEADER_BITS))
    message_bit_length = int(header_bits, 2)  #binary to decimal

    # Sanity-check the declared length
    if message_bit_length == 0:
        return ""

    if message_bit_length % 8 != 0:
        raise DecoderError(
            f"Corrupted header: declared message length ({message_bit_length} bits) "
            "is not a multiple of 8. The image may not contain valid hidden data."
        )

    total_bits_needed = HEADER_BITS + message_bit_length
    if total_bits_needed > total_values:
        raise DecoderError(
            f"Corrupted header: declared message length ({message_bit_length} bits) "
            f"exceeds available pixel values ({total_values - HEADER_BITS} after header). "
            "The image may not contain valid hidden data."
        )

    #Extracting message bits
    message_bits = "".join(
        str(pixels[HEADER_BITS + i] & 1) for i in range(message_bit_length)
    )
    
    """     message_bits = ""
            for i in range(messsage_bit_length):
                   message_bits += str(pixels[HEADER_BITS + i] & 1)
    """

    # --- Convert bits → bytes → UTF-8 string ---
    #splitting a string of binary bits (i.e "0100100001001001" into a list of 8-bit pieces (bytes), i.e ["01001000", "01001001"].
    """     byte_chunks = []
            for i in range (0 , len(message_bits) , 8):
                    byte_chunks = message_bits[i:i+8]
    """
    
    byte_chunks = [message_bits[i : i + 8] for i in range(0, len(message_bits), 8)]
    
    """bytes_list = []
       for chunk in byte_chunks :
           byte_chunk_list.append(byte(int(chunk ,2)))   #binary(chunks) to decimal 
       message_bytes = bytes(bytes_list)
    """

    message_bytes = bytes(int(chunk, 2) for chunk in byte_chunks)

    try:
        return message_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DecoderError(
            "Failed to decode extracted bytes as UTF-8. "
            "The image may not contain a valid hidden message, or the data is corrupted."
        ) from exc
