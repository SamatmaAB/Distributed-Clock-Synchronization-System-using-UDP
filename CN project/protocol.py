import struct

REQUEST_FORMAT = '!Q'
RESPONSE_FORMAT = '!QQQ'
REQUEST_SIZE = struct.calcsize(REQUEST_FORMAT)
RESPONSE_SIZE = struct.calcsize(RESPONSE_FORMAT)

def encode_request(t1):
    return struct.pack(REQUEST_FORMAT, t1)

def decode_request(data):
    if len(data) == REQUEST_SIZE:
        try:
            return struct.unpack(REQUEST_FORMAT, data)[0]
        except struct.error:
            pass
    raise ValueError(f"Invalid request format or length: {len(data)}")

def encode_response(t1, t2, t3):
    return struct.pack(RESPONSE_FORMAT, t1, t2, t3)

def decode_response(data):
    if len(data) == RESPONSE_SIZE:
        try:
            return struct.unpack(RESPONSE_FORMAT, data)
        except struct.error:
            pass
    raise ValueError(f"Invalid response format or length: {len(data)}")
