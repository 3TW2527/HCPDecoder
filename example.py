import socket
from HCPDecoder import HanoverDecoder

# --- Configuration ---
UDP_IP = "0.0.0.0"
UDP_PORT = 1386
BUFFER_SIZE = 65535

# Map your Address IDs to Heights here
SIGN_CONFIG = {
    0: 32,  # 128x32 Sign
    1: 24,  # 160x24 Sign
    2: 24,  # 160x24 Sign
    3: 17,  # 36x17 Sign
    4: 14,  # 28x14 Sign << 16 is needed for 14px signs
    5: 21,  # 42x21 Sign
    6: 24,  # 128x24 Sign
}

def main():
    # 1. Initialize the Decoder
    decoder = HanoverDecoder(sign_config=SIGN_CONFIG)
    
    print(f"--- HCP Decoder Running ---")
    print(f"Listening on {UDP_IP}:{UDP_PORT}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        sock.bind((UDP_IP, UDP_PORT))
        sock.settimeout(1.0) 
    except OSError as e:
        print(f"Error: {e}")
        return

    try:
        while True:
            try:
                # 2. Receive Packet
                data, addr = sock.recvfrom(BUFFER_SIZE)
                
                # 3. Decode Packet
                # Returns a DecodedSign object (or None)
                sign = decoder.decode(data)
                
                if sign:
                    print(f"Received packet from {addr}")
                    print(f"  Address:   {sign.address}")
                    print(f"  Dimension: {sign.dimension} (WxH)")
                    
                    # Access the PIL Image directly
                    # sign.image.show() 
                    sign.image.save(f"output/sign_addr{sign.address}_{sign.dimension[0]}x{sign.dimension[1]}.png")
                    print(f"  Saved 'output/sign_addr{sign.address}_{sign.dimension[0]}x{sign.dimension[1]}.png'")

                    # Access the BMP Byte Array directly
                    bmp_size = len(sign.bmp_array)
                    print(f"  BMP Bytes: {bmp_size} bytes generated")

            except socket.timeout:
                continue
            except Exception as e:
                print(f"Error processing: {e}")
                
    except KeyboardInterrupt:
        print("\nStopped.")

if __name__ == "__main__":
    main()