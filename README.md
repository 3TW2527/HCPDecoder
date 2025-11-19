# **HCP Sign Decoder**

A lightweight Python library for decoding UDP packets received from Hanover (HCP) destination signs. This library converts raw packet data into PIL Images or BMP byte arrays, handling the proprietary protocol quirks automatically.

## **Features**

* **Protocol Decoding**: Handles the specific Hex-ASCII payload structure of HCP.  
* **Automatic stripping**: Detects and removes length-byte headers added by some sender implementations.  
* **Vertical Centering Fix**: Automatically handles 14px signs by decoding as 15px and cropping, ensuring text alignment.  
* **Format Agnostic**: Returns a result object containing PIL Image, BMP bytes, and metadata.

## **Installation**

You can install this package directly if you have the .whl file:

pip install hcp\_decoder-1.0.0-py3-none-any.whl

## **Configuration**

To use the decoder, you must provide a SIGN\_CONFIG dictionary. This maps the **Sign Address** (found in the packet header) to the physical **Height** of the sign in pixels.

* **Address**: The integer ID of the sign (usually set via rotary switch on the hardware).  
* **Height**: The pixel height (e.g., 16, 19, 24, 32).

**Example Mapping:**

* Address 0 is a 128x32 sign.  
* Address 4 is a 28x14 sign.

The configuration dictionary would look like this:

```json
sign_mapping = {  
    0: 32,  
    4: 14  
}
```

You should correspond this to the Address being used in Helen / Data Manager.

## **Usage**

Please refer to the example.py file.

## **API Reference**

### **HanoverDecoder**

**\_\_init\_\_(sign\_config: Dict\[int, int\], default\_height: int \= 16\)**

* sign\_config: Dictionary mapping sign addresses to heights.  
* default\_height: Fallback height if address is unknown.

**decode(packet: bytes) \-\> Optional\[DecodedSign\]**

* Decodes a raw byte packet. Returns None if the packet is invalid or protocol checks fail.

### **DecodedSign (Result Object)**

Attributes available on the returned object:

* **image** (PIL.Image.Image): The decoded bitmap as a 1-bit PIL image.  
* **address** (int): The sign address extracted from the header.  
* **dimension** (Tuple\[int, int\]): The (width, height) of the decoded image.  
* **bmp\_array** (bytes): A property that returns the image formatted as a BMP file byte stream.