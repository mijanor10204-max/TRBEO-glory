import http.client, sys, os, random, ssl, json, time, struct, hashlib, gzip, io, urllib.parse, uuid
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Pb2"))
# BRX-UDP (updated source) schema — byte-verified against the 1.132.1 / OB55
# MajorLogin capture. Aliased to the old module names so every existing call
# site (bot.py, main()) keeps working unchanged.
import majorlogin_pb2 as MajoRLoGinrEq_pb2
import majorlogin_pb2 as MajoRLoGinrEs_pb2
import PorTs_pb2

MAJOR_AES_KEY = bytes([0x59,0x67,0x26,0x74,0x63,0x25,0x44,0x45,0x75,0x68,0x36,0x25,0x5A,0x63,0x5E,0x38])
MAJOR_AES_IV  = bytes([0x36,0x6F,0x79,0x5A,0x44,0x72,0x32,0x32,0x45,0x33,0x79,0x63,0x68,0x6A,0x4D,0x25])

GARENA_URL = "https://100067.connect.garena.com/oauth/guest/token/grant"
GARENA_CLIENT_ID = "100067"
GARENA_CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

# MajorLogin host + client profile — synced from BRX-UDP (updated source).
MAJOR_LOGIN_URL = "https://loginbp.ppmainecoonghj.com/MajorLogin"
MAJOR_LOGIN_HOST = "loginbp.ppmainecoonghj.com"
GETLOGIN_FALLBACK_HOST = "clientbp.ppmainecoonghj.com"

MAJORLOGIN_CLIENT_VERSION = "1.132.1"
MAJORLOGIN_CLIENT_VERSION_CODE = "2019121227"
MAJORLOGIN_RELEASE_CHANNEL = "OB55"
MAJORLOGIN_ENGINE_HASH = "1ac4b80ecf0478a44203bf8fac6120f5"
MAJORLOGIN_GPU_VERSION = ("OpenGL ES 3.2 "
                          "v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8")
MAJORLOGIN_EXTRA_INFO = ("KqsHT3r+fXQIu/dyZrEa8fJBhbJ5uqDES7YsAUfu+Mck9A+Bly6lFfYk7Q7"
                         "Nj68pqI8I3g4Oz3gLxWef6Eh/jKyzHug=")
MAJORLOGIN_HOT_UPDATE_URLS = (
    "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/"
    "|https://core-bs.ggpolarbear.com/live/ABHotUpdates/"
    "|1c2462939e53942fc995400436a3dc7b")
MAJORLOGIN_HOT_UPDATE_SIGN = "c8e41b7a93f02d56e1a94c7b8203f5d1"
MAJORLOGIN_UNKNOWN_102 = bytes([0x42, 0x54, 0x4C, 0x10, 0x53, 0x0E, 0x5B, 0x04, 0x30])
MAJORLOGIN_EXTRA_JSON = '{"cur_rate":null,"support_etc2":false}'
# The server accepts ONLY 1600x720 (verified live) — every other canvas is
# rejected with BR_AUTH_ABNORMAL_GAME_CLIENT.
MAJORLOGIN_SCREEN_WIDTH = 1600
MAJORLOGIN_SCREEN_HEIGHT = 720
# The obfuscated response is prefixed with this many bytes before the body.
MAJORLOGIN_RES_HEADER_LEN = 64
MAJORLOGIN_PKG = "com.dts.freefireth"


def current_xga_sv():
    """X-GA-SV must be the CURRENT Unix timestamp — stale values are rejected
    with 'SignError1'."""
    return str(int(time.time()))


def _majorlogin_pkg_dir():
    """Reproduce Android's /data/app/<pkg>-<random>== directory naming."""
    alphabet = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                "0123456789+/")
    return MAJORLOGIN_PKG + "-" + "".join(random.choice(alphabet) for _ in range(11)) + "=="


def _majorlogin_md5(nchars=32):
    return "".join(random.choice("0123456789abcdef") for _ in range(nchars))


def get_user_agent():
    versions = ["4.0.18P6","4.0.19P7","4.0.20P1","4.1.0P3","4.1.5P2","5.0.1B2","5.0.2P4","5.1.0P1"]
    models = ["SM-A125F","SM-A225F","Redmi 9A","Redmi 9C","POCO M3","RMX2185","moto g(9) play"]
    androids = ["9","10","11","12","13","14"]
    langs = ["en-US","es-MX","pt-BR","id-ID"]
    countries = ["USA","MEX","BRA","IDN"]
    return f"GarenaMSDK/{random.choice(versions)}({random.choice(models)};Android {random.choice(androids)};{random.choice(langs)};{random.choice(countries)};)"


def aes_encrypt(plaintext):
    cipher = AES.new(MAJOR_AES_KEY, AES.MODE_CBC, MAJOR_AES_IV)
    return cipher.encrypt(pad(plaintext, AES.block_size))


def aes_decrypt(ciphertext):
    ct = ciphertext[:len(ciphertext) // 16 * 16]
    cipher = AES.new(MAJOR_AES_KEY, AES.MODE_CBC, MAJOR_AES_IV)
    return unpad(cipher.decrypt(ct), AES.block_size)


def varint_decode(data, pos):
    result = 0
    shift = 0
    while pos < len(data):
        b = data[pos]
        result |= (b & 0x7F) << shift
        pos += 1
        if not (b & 0x80):
            return result, pos
        shift += 7
    return None, pos


def parse_protobuf(data):
    fields = {}
    pos = 0
    while pos < len(data):
        tag, pos = varint_decode(data, pos)
        if tag is None:
            break
        field_num = tag >> 3
        wire_type = tag & 7
        if wire_type == 0:
            val, pos = varint_decode(data, pos)
            fields.setdefault(field_num, []).append(("varint", val))
        elif wire_type == 2:
            length, pos = varint_decode(data, pos)
            if pos + length > len(data):
                break
            val = data[pos:pos + length]
            fields.setdefault(field_num, []).append(("bytes", val))
            pos += length
        elif wire_type == 1:
            if pos + 8 > len(data):
                break
            val = struct.unpack("<Q", data[pos:pos + 8])[0]
            fields.setdefault(field_num, []).append(("fixed64", val))
            pos += 8
        elif wire_type == 5:
            if pos + 4 > len(data):
                break
            val = struct.unpack("<I", data[pos:pos + 4])[0]
            fields.setdefault(field_num, []).append(("fixed32", val))
            pos += 4
        else:
            break
    return fields


def build_major_login(open_id, access_token):
    """Build the MajorLogin request — mirrors the updated BRX-UDP client
    profile (Free Fire 1.132.1 / OB55, region IND). Every field below matches
    the byte-verified capture in the reference source."""
    m = MajoRLoGinrEq_pb2.MajorLogin()
    m.event_time = str(int(time.time()))
    m.game_name = "free fire"
    m.platform_id = 1
    m.client_version = MAJORLOGIN_CLIENT_VERSION
    m.client_version_code = MAJORLOGIN_CLIENT_VERSION_CODE

    # --- device identity ---
    pkg_dir = _majorlogin_pkg_dir()
    m.system_software = "Android OS 10 / API-29 (QP1A.190711.020/V12.0.26.0.QCDINXM)"
    m.system_hardware = "Handheld"
    m.device_type = "Handheld"
    m.device_model = "Redmi 1912375Y"
    # Fixed render canvas — 1600x720 only (see MAJORLOGIN_SCREEN_*).
    m.screen_width = MAJORLOGIN_SCREEN_WIDTH
    m.screen_height = MAJORLOGIN_SCREEN_HEIGHT
    m.screen_dpi = "320"
    m.processor_details = "ARMv7 VFPv3 NEON | 2001 | 8"
    m.memory = 3960
    m.gpu_renderer = "Mali-G52"
    m.gpu_version = MAJORLOGIN_GPU_VERSION
    m.unique_device_id = f"Google|{uuid.uuid4()}"
    m.client_ip = "106.202.108.146"
    m.language = "en"
    m.region = "IN"

    # --- account / carrier (guest flow → platform 4) ---
    m.open_id = open_id
    m.open_id_type = "4"
    m.access_token = access_token
    m.platform_sdk_id = 1
    m.telecom_operator = "JIO"
    m.network_operator_a = "JIO"
    m.network_type = "WIFI"
    m.network_type_a = "WIFI"
    m.client_using_version = MAJORLOGIN_ENGINE_HASH

    # --- storage (values must be mutually consistent) ---
    ext_total = 53041
    disk_avail = 7395
    m.external_storage_total = ext_total
    m.external_storage_available = 7291
    m.internal_storage_total = 2176
    m.internal_storage_available = 2176
    m.game_disk_storage_total = ext_total
    m.game_disk_storage_available = disk_avail
    m.external_sdcard_total_storage = ext_total
    m.external_sdcard_avail_storage = disk_avail

    m.field_70 = 4
    m.login_by = 2
    m.library_path = f"/data/app/{pkg_dir}/lib/arm"
    m.reg_avatar = 1
    m.library_token = f"{_majorlogin_md5()}|/data/app/{pkg_dir}/base.apk"
    m.channel_type = 6
    m.cpu_type = 1
    m.cpu_architecture = "32"
    m.field_85 = 3
    m.graphics_api = "OpenGLES2"
    m.supported_astc_bitset = 3071
    m.login_open_id_type = 4
    m.loading_time = 9329
    m.release_channel = "3rd_party"
    m.extra_info = MAJORLOGIN_EXTRA_INFO
    m.android_engine_init_flag = 111207
    m.extra_json = MAJORLOGIN_EXTRA_JSON
    m.if_push = 1
    m.is_vpn = 0
    m.origin_platform_type = "4"
    m.primary_platform_type = "4"
    m.unknown_bytes_102 = MAJORLOGIN_UNKNOWN_102
    m.field_104 = 47591
    m.field_105 = 1
    m.field_106 = MAJORLOGIN_HOT_UPDATE_URLS
    m.field_107 = MAJORLOGIN_HOT_UPDATE_SIGN
    return m.SerializeToString()


def raw_post(host, path, body, headers, timeout=30):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    conn = http.client.HTTPSConnection(host, timeout=timeout, context=ctx)
    conn.request("POST", path, body=body, headers=headers)
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    enc = resp.getheader("Content-Encoding", "")
    if enc == "gzip" or data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return resp.status, data


def get_access_token(uid, password):
    body = urllib.parse.urlencode({
        "uid": uid,
        "password": password,
        "response_type": "token",
        "client_type": "2",
        "client_secret": GARENA_CLIENT_SECRET,
        "client_id": GARENA_CLIENT_ID,
    }).encode()
    headers = {
        "User-Agent": get_user_agent(),
        "Host": "100067.connect.garena.com",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "close",
        "X-GA-SV": current_xga_sv(),  # fresh timestamp (BRX-UDP reference)
    }
    status, data = raw_post("100067.connect.garena.com", "/oauth/guest/token/grant", body, headers)
    if status != 200:
        return None, None
    j = json.loads(data)
    return j.get("open_id"), j.get("access_token")


def major_login(open_id, access_token):
    payload = build_major_login(open_id, access_token)
    encrypted = aes_encrypt(payload)
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "X-GA-SV": current_xga_sv(),   # fresh timestamp per request (BRX-UDP)
        "ReleaseVersion": MAJORLOGIN_RELEASE_CHANNEL,
        "Host": MAJOR_LOGIN_HOST,
    }
    status, data = raw_post(MAJOR_LOGIN_HOST, "/MajorLogin", encrypted, headers)
    if status != 200:
        return None
    return data


def get_login_data(url, payload, token):
    from urllib.parse import urlparse
    parsed = urlparse(url)
    host = parsed.hostname or GETLOGIN_FALLBACK_HOST
    path = "/GetLoginData"
    headers = {
        "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Content-Type": "application/x-www-form-urlencoded",
        "Expect": "100-continue",
        "X-Unity-Version": "2018.4.12f1",
        "X-GA": "v1 1",
        "X-GA-SV": current_xga_sv(),   # fresh timestamp per request (BRX-UDP)
        "ReleaseVersion": MAJORLOGIN_RELEASE_CHANNEL,
        "Host": host,
        "Authorization": f"Bearer {token}",
    }
    status, data = raw_post(host, path, payload, headers)
    print(f"    GetLoginData: host={host} status={status} size={len(data)}")
    if status != 200:
        return None
    return data


def raw_decrypt_major_response(raw_bytes):
    print(f"\n{'='*60}")
    print(f"  RAW MajorLogin Response Decryption")
    print(f"{'='*60}")
    print(f"  Raw size: {len(raw_bytes)} bytes")

    raw_hex = raw_bytes.hex()
    print(f"  Raw hex: {raw_hex[:80]}...")

    printable_ratio = sum(1 for b in raw_bytes if 32 <= b < 127) / len(raw_bytes)
    print(f"  Printable ratio: {printable_ratio:.2f}")

    if printable_ratio > 0.5:
        print(f"  Looks like already decoded protobuf (no AES needed)")

    try:
        fields = parse_protobuf(raw_bytes)
        print(f"\n  Protobuf fields found: {sorted(fields.keys())}")
        for fn in sorted(fields.keys()):
            for wire_type, val in fields[fn]:
                if wire_type == "varint":
                    print(f"    #{fn} (varint) = {val}")
                elif wire_type == "bytes":
                    if len(val) == 16:
                        print(f"    #{fn} (bytes,16) = {val.hex()}")
                    elif all(32 <= b < 127 for b in val[:50]):
                        print(f"    #{fn} (bytes,{len(val)}) = {val.decode('utf-8','replace')[:80]}")
                    else:
                        print(f"    #{fn} (bytes,{len(val)}) = {val.hex()[:80]}...")
    except Exception as e:
        print(f"  Parse failed: {e}")

    return raw_bytes


def decrypt_aes_response(raw_bytes):
    print(f"\n{'='*60}")
    print(f"  AES-CBC Decrypted Response")
    print(f"{'='*60}")
    print(f"  Encrypted size: {len(raw_bytes)} bytes")

    for offset in range(min(6, len(raw_bytes))):
        try:
            pt = aes_decrypt(raw_bytes[offset:])
            printable = sum(1 for b in pt if 32 <= b < 127) / len(pt) if pt else 0
            print(f"  offset={offset}: printable={printable:.2f} head={pt[:24].hex()}")
            if printable > 0.3:
                print(f"\n  >>> BEST OFFSET: {offset} <<<")
                return pt
        except:
            pass

    return None


def _major_candidates(raw_bytes):
    """The server prefixes the MajorLogin body with a 64-byte obfuscated
    header (BRX-UDP reference: MAJORLOGIN_RES_HEADER_LEN). Yield the stripped
    body first, then the raw bytes as a fallback."""
    if raw_bytes and len(raw_bytes) > MAJORLOGIN_RES_HEADER_LEN:
        yield raw_bytes[MAJORLOGIN_RES_HEADER_LEN:]
    if raw_bytes:
        yield raw_bytes


def extract_major_fields(proto_bytes):
    fallback = None
    last_err = None
    for blob in _major_candidates(proto_bytes):
        m = MajoRLoGinrEs_pb2.MajorLoginRes()
        try:
            m.ParseFromString(blob)
        except Exception as e:
            last_err = e
            continue
        if m.token:
            return m
        if fallback is None:
            fallback = m
    if fallback is not None:
        return fallback
    m = MajoRLoGinrEs_pb2.MajorLoginRes()
    if last_err is not None and proto_bytes:
        m.ParseFromString(proto_bytes)
    return m


def extract_login_data_fields(proto_bytes):
    p = PorTs_pb2.GetLoginData()
    p.ParseFromString(proto_bytes)
    return p


def c(text, color):
    colors = {
        "red": "\033[91m", "green": "\033[92m", "yellow": "\033[93m",
        "blue": "\033[94m", "magenta": "\033[95m", "cyan": "\033[96m",
        "white": "\033[97m", "gold": "\033[33m", "reset": "\033[0m",
    }
    return f"{colors.get(color, '')}{text}{colors['reset']}"


def main():
    print(c("=" * 60, "cyan"))
    print(c("   MAJORLOGIN DECODER - Standalone", "cyan"))
    print(c("   Session Key + AIV + Server IP/Port", "cyan"))
    print(c("=" * 60, "cyan"))

    if len(sys.argv) >= 3:
        uid = sys.argv[1]
        password = sys.argv[2]
    else:
        print()
        uid = input("  UID: ").strip()
        password = input("  Password: ").strip()

    if not uid or not password:
        print(c("  ❌ UID and Password are required!", "red"))
        return

    print(f"\n  {c('Step 1:', 'yellow')} Getting access token...")
    open_id, access_token = get_access_token(uid, password)
    if not open_id or not access_token:
        print(c("  ❌ Failed to get access token - Check UID/Password!", "red"))
        return
    print(c(f"  ✅ open_id: {open_id}", "green"))
    print(c(f"  ✅ access_token: {access_token[:30]}...", "green"))

    print(f"\n  {c('Step 2:', 'yellow')} Building MajorLogin protobuf + AES encrypt...")
    payload = build_major_login(open_id, access_token)
    encrypted = aes_encrypt(payload)
    print(c(f"  ✅ Plaintext: {len(payload)} bytes → Encrypted: {len(encrypted)} bytes", "green"))

    print(f"\n  {c('Step 3:', 'yellow')} Sending MajorLogin request...")
    response = major_login(open_id, access_token)
    if not response:
        print(c("  ❌ MajorLogin failed - Account banned or not registered!", "red"))
        return
    print(c(f"  ✅ Response received: {len(response)} bytes", "green"))

    print(f"\n  {c('Step 4:', 'yellow')} Analyzing response...")

    proto_data = response
    # The response body is prefixed with a 64-byte obfuscated header
    # (BRX-UDP reference) — probe the stripped body first, then raw bytes.
    probe = response[MAJORLOGIN_RES_HEADER_LEN:] if len(response) > MAJORLOGIN_RES_HEADER_LEN else response
    fields_check = parse_protobuf(probe)
    has_key_field = any(fn in (22, 23) for fn in fields_check)
    if has_key_field:
        proto_data = probe

    if not has_key_field and len(response) > 16:
        print(c("  Response not raw MajorLoginRes - trying AES decrypt...", "yellow"))
        decrypted = None
        for off in range(min(8, len(response))):
            try:
                pt = aes_decrypt(response[off:])
                pr = sum(1 for b in pt if 32 <= b < 127) / len(pt) if pt else 0
                if pr > 0.3:
                    inner = parse_protobuf(pt)
                    if 22 in inner or 23 in inner:
                        decrypted = pt
                        print(c(f"  ✅ AES decrypted at offset={off}, printable={pr:.2f}", "green"))
                        break
            except:
                pass
        if decrypted:
            proto_data = decrypted
        else:
            print(c("  AES decrypt failed - trying raw proto as-is", "yellow"))
            err_text = ""
            for fn in fields_check:
                for wt, val in fields_check[fn]:
                    if wt == "bytes" and len(val) > 5:
                        inner = parse_protobuf(val)
                        for ifn in inner:
                            for iwt, ival in inner[ifn]:
                                if iwt == "bytes" and len(ival) > 3:
                                    try:
                                        t = ival.decode("utf-8", "replace")
                                        if any(c.isalpha() for c in t):
                                            err_text += t + " "
                                    except:
                                        pass
            if err_text:
                print(c(f"  Server message: \"{err_text.strip()}\"", "red"))

    raw_decrypt_major_response(proto_data)

    print(f"\n  {c('Step 5:', 'yellow')} Extracting fields via protobuf...")
    major = extract_major_fields(proto_data)

    sess_key = major.ak.hex() if major.ak else "N/A"
    aiv = major.aiv.hex() if major.aiv else "N/A"
    account_uid = major.account_id
    region = (major.lock_region or major.noti_region or major.ip_region) or "N/A"
    token = major.token or "N/A"
    srv_url = major.server_url or ""
    ts = major.kts

    if sess_key == "N/A" and account_uid == 0:
        print(c("  ❌ Failed to extract MajorLogin data", "red"))
        print(c("  Raw response hex:", "yellow"))
        print(f"  {response.hex()}")
        print(c("  This usually means:", "yellow"))
        print(c("    1. Account is banned", "yellow"))
        print(c("    2. Server protection blocked the request", "yellow"))
        print(c("    3. Headers need updating", "yellow"))
        print(c("  Try updating ReleaseVersion in HEADERS if game updated", "yellow"))
        return

    print()
    print(c("  " + "=" * 50, "gold"))
    print(c("       MAJORLOGIN RESULT", "gold"))
    print(c("  " + "=" * 50, "gold"))
    print(f"  {c('Account UID:', 'white')}  {c(str(account_uid), 'green')}")
    print(f"  {c('Region:', 'white')}        {c(region, 'green')}")
    print(f"  {c('Timestamp:', 'white')}     {c(str(ts), 'green')}")
    print()
    print(c("  --- KEYS ---", "magenta"))
    print(f"  {c('Session Key:', 'white')}   {c(sess_key, 'magenta')}")
    print(f"  {c('AIV (IV):', 'white')}      {c(aiv, 'magenta')}")
    print()
    print(c("  --- SERVER ---", "blue"))
    print(f"  {c('URL:', 'white')}           {c(srv_url, 'blue')}")
    print(f"  {c('Token:', 'white')}         {c(token[:50] + '...', 'blue') if len(token) > 50 else c(token, 'blue')}")

    if sess_key != "N/A":
        with open("session_key.hex", "w") as f:
            f.write(sess_key)
    if aiv != "N/A":
        with open("aiv.hex", "w") as f:
            f.write(aiv)
    print(c("\n  ✅ Saved: session_key.hex, aiv.hex", "green"))

    if not srv_url:
        print(c("  ⚠️ No server URL in response - GetLoginData skipped", "yellow"))
    else:
        print(f"\n  {c('Step 6:', 'yellow')} Getting LoginData (Server IP/Port)...")
        login_data = get_login_data(srv_url, encrypted, token)
        if not login_data:
            print(c("  ⚠️ GetLoginData failed", "yellow"))
        else:
            ld = extract_login_data_fields(login_data)
            online_ip_port = ld.Online_IP_Port or "N/A"
            chat_ip_port = ld.AccountIP_Port or "N/A"
            acc_name = ld.AccountName or "N/A"
            clan_id = ld.Clan_ID or "N/A"

            print()
            print(c("  " + "=" * 50, "gold"))
            print(c("       LOGIN DATA RESULT", "gold"))
            print(c("  " + "=" * 50, "gold"))
            print(f"  {c('Account Name:', 'white')}  {c(acc_name, 'green')}")
            print(f"  {c('Clan ID:', 'white')}       {c(str(clan_id), 'green')}")
            print()
            print(c("  --- SERVERS ---", "blue"))
            print(f"  {c('Online:', 'white')}        {c(online_ip_port, 'cyan')}")
            print(f"  {c('Chat:', 'white')}          {c(chat_ip_port, 'cyan')}")

            result = {
                "account_uid": account_uid, "region": region, "timestamp": ts,
                "session_key": sess_key, "aiv": aiv, "url": srv_url, "token": token,
                "online_server": online_ip_port, "chat_server": chat_ip_port,
                "account_name": acc_name, "clan_id": clan_id,
            }
            with open("majorlogin_result.json", "w") as f:
                json.dump(result, f, indent=2)
            print(c("  ✅ Saved: majorlogin_result.json", "green"))

    print(c("=" * 60, "cyan"))
    print(c("  DONE", "green"))
    print(c("=" * 60, "cyan"))


if __name__ == "__main__":
    main()
