import binascii
import io
from typing import Optional, Dict, Tuple
from dataclasses import dataclass
from PIL import Image

@dataclass
class DecodedSign:
    """
    A result object containing all information about the decoded sign packet.
    """
    image: Image.Image
    address: int
    dimension: Tuple[int, int]

    @property
    def bmp_array(self) -> bytes:
        """
        Returns the image as a BMP byte array.
        Generated on-demand when accessed.
        """
        output = io.BytesIO()
        self.image.save(output, format="BMP")
        return output.getvalue()

class HanoverDecoder:
    """
    A decoder for Hanover/HCP UDP packets.
    """

    def __init__(self, sign_config: Dict[int, int], default_height: int = 16):
        """
        Initialize the decoder.
        :param sign_config: Dictionary mapping Sign Address (int) to Sign Height (int).
        :param default_height: Fallback height if address is not in config.
        """
        self.sign_config = sign_config
        self.default_height = default_height

    def decode(self, packet: bytes) -> Optional[DecodedSign]:
        """
        Decodes a raw UDP packet into a DecodedSign object.

        :param packet: Raw bytes received from the network.
        :return: DecodedSign object containing image, address, dimensions, etc., 
                 or None if decoding fails.
        """
        if len(packet) < 8 or packet[0] != 0x02:
            return None
        
        try:
            if 0x03 not in packet:
                return None
            etx_index = packet.index(0x03)

            header_bytes = packet[1:3]
            try:
                header_hex_str = header_bytes.decode('ascii')
                header_val = int(header_hex_str, 16)
                sign_address = header_val - 17
            except ValueError:
                return None 

            payload_ascii = packet[3:etx_index]
            try:
                payload_raw = binascii.unhexlify(payload_ascii)
            except binascii.Error:
                return None 

            if len(payload_raw) > 0:
                img_data = payload_raw[1:]
            else:
                return None

            target_height = self.sign_config.get(sign_address, self.default_height)
            
            # --- FIX FOR 14PX SIGNS ---
            decode_height = target_height
            if target_height == 14:
                decode_height = 15
            
            bytes_per_col = (decode_height + 7) // 8
            if bytes_per_col == 0:
                return None

            total_bytes = len(img_data)
            width = total_bytes // bytes_per_col
            
            if width == 0:
                return None

            img = self._render_bitmap(img_data, width, decode_height, bytes_per_col)

            if target_height == 14:
                img = img.crop((0, 1, width, decode_height))

            return DecodedSign(
                image=img,
                address=sign_address,
                dimension=(width, target_height)
            )

        except Exception:
            return None

    def _render_bitmap(self, raw_bytes: bytes, width: int, height: int, bytes_per_column: int) -> Image.Image:
        """
        Internal helper to convert column-major bit data to PIL Image.
        """
        expected_size = width * bytes_per_column
        if len(raw_bytes) < expected_size:
            raw_bytes += b'\x00' * (expected_size - len(raw_bytes))
            
        img = Image.new('1', (width, height), 0) 
        pixels = img.load()

        for x in range(width):
            for j in range(bytes_per_column):
                p = x * bytes_per_column + j
                if p >= len(raw_bytes):
                    break
                
                byte_val = raw_bytes[p]
                
                for k in range(7, -1, -1):
                    y = j * 8 + k 
                    if 0 <= y < height:
                        if (byte_val >> k) & 1:
                            pixels[x, y] = 1 
        return img