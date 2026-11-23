import json
import base64

header = {
    "alg": "HS256",
    "typ": "JWT"
}

payload = {
    "user_id": 101,
    "usename": "Darshan",
    "role": "Admin"
}

def encode(data):

    json_data = json.dumps(data, separators=(",",":"))

    encode = base64.urlsafe_b64encode(json_data.encode("UTF-8"))

    return encode.rstrip(b"=").decode("ascii")


encoded_header = encode(header)

encoded_payload = encode(payload)

print("Header: ",encoded_header)

print("Payload: ",encoded_payload)

signature = encoded_header + "." + encoded_payload

print("Signature: ", signature)

