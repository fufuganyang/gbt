import requests, json, base64, time, struct, datetime, re, logging, uuid, os, random, threading
from urllib.parse import urlparse
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from protobuf_decoder.protobuf_decoder import Parser
from typing import Dict, Any, Optional, Tuple, Union, TypedDict, List
from dataclasses import dataclass
from enum import IntEnum
import hashlib

try:
 import httpx
except ImportError:
 httpx = None

log = logging.getLogger("ReQAPI")

OB_VERSION = "OB56"
CLIENT_VERSION = "1.135.4"
CLIENT_VERSION_CODE = "2019121489"
UNITY_VERSION = "2018.4.12f1"
UNITY_USER_AGENT = f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
OB56_KEY = b"4>!?DMF*4U+:T$.4"
OB56_IV = b"tru1*eN!tIC.b}j~"
DEFAULT_LOGIN_URL = "https://loginbp.ppmainecoonghj.com/"
DEFAULT_GOP_URL = "https://ffmconnect.ppmainecoonghj.com"
DEFAULT_CDN_URL = "https://dl.gmc.freefiremobile.com/live/ABHotUpdates/"
DEFAULT_AB_CDN_URL = "https://core-gmc.freefiremobile.com/live/ABHotUpdates/"
DEFAULT_VERCFG_SIGN = "1.4e21d38902f781fc"

_OB56_102 = bytes.fromhex(
    "44061141540d0b064d565d140d054d0a13670c025d040f74040a7750535f6f5c5037"
)
_OB56_108 = bytes.fromhex(
    "47475245010101007a0200005a697027fc7c7c202441e293ae463c8843fb71ed4317fbabaa59bd2f1b239062840cd65c"
    "480953e7cb033b3469c984f2b468ae134abd6483fc90b01b81fecb3af8919ca637bf1a9fbd3b110c6857015148a1f3a6"
    "d6b2b382672ddf81b5a597c9929aff398aa1dcb2071b8aa0cde41d38198eb27991865de9b701b213008d8c413f09bb83"
    "52f2e483a74920edafd1a033cc32b4d24fc26400049542462526d6afb60772c05ec1c812f6a89b48e098f023d437fff9"
    "253538a06c103eafe86450a6af08ab7171eb9115eda98376d2815f3bf32f7c8813c907fd9c5671aa340d1f2f1186eabd"
    "f799baf18ee19dd2b94cfccac70b523e28611024a99b1b32e04ae55594819cde04b69a59ff03692bac374bd433cc4a57"
    "fb216c45cd4768f45f9d73acb0eab8dd346d440d8f7717d1c7b25bc012b9faaf6f53a524085346a52591c2d635a2045a"
    "abdf91125b57034d57f092796e40725743bb17f883af42c55a1b026733f40e3ef4d1c02f3d714990e071fa9d6482ed33"
    "70debf1abd4da1a2d01ae75eee5419b2323e13da1f6ba5ccfbf970005aacf95383a64faad2bd98bf73c472e9e180579e8"
    "9b31bfe4cd8b073908c7e9a15b861ffd7b5d1c6dc181b17d4bb5c8f0c278ee08e499c21a526ed1b21b01722add0be620"
    "12046c719712d77fcc20766faca2987243c04367c8aa393f80294a5e013f8b2264466c20d80620a0d97da1636c20dde1"
    "92d46aec660c1902a98517f3c05d8e0672434cee8986bfd111c5ff096953f2f4713b30118b89ad3322aff05875725fd2"
    "98ad77dfb17f90b6f424d5ccac2bfa6ff07ba5fad2151d5572166b383cf55e65edb0266022537d8c919d311fcb1daf5a"
    "0e3e25167f573496f7172f4bc17af5084e3910c632ff856458797d0f843968b8a2c296252bf391adbe4f8bd00f9b69ab"
    "bdc439ef99c4171bb1337bf0873"
)
_OB56_LOGINDATA_108 = bytes.fromhex(
    "47475245010101007a020000f80650473d1f2f3584a1353a01ca7d6576c5891bac04916e97e5b1365d5c6adfe1ade3a5"
    "0c275af585a391dc0232cb6c39fd009f78ccd2fe0ecae4f6242433fea83c1d235abaa7b31ebcdbb48bb11f70df71a9ae"
    "7db57b33532ff3b730045b7ef7087197924b7228aec8bcce2c359e3eada1e60b0d49163a33a9322123b5676a2b1e344c"
    "444732f5c9b572ed87d6d77391f1828f4af5b27086b4eb36e10ffa7100dcea01178ae5f32d2508b8efaebbff8c80a943"
    "6dab80bc0c7d1c5caa493e672e844f54998447afc6bdaf33dc9fdfc6af6f83833966b255c4b5a487a6e91ce6515d52ce"
    "25635e00da365ff35105d87b07f027c773e9ff279320202449b2731618ebb8a865f2d71bee53c00c055ae1875ccb41e0"
    "f21e44e13ce9cbb061355e0081f623cc581ea4805b276f4251b10be4443e222fd769fbb5ce89bcde6a3bf6a4a0dc8550"
    "7e9a986a7e0406c39e302d24ae0f265c79f6d1d44c37e7fd42a731815998f8ce3f2382989361848aeef7b361b03bbeee"
    "53129c346ab73cb4f3e63ffbc278700936fa4856d7b3aeaa728523fc0dc36532bbb65faacf653cb5ee32236367031a98"
    "abd94225789af8b0e527bbad171edb38f890eb2e16bafb3d4605b93d558b441dcf90351e90966c1002d05257b85432e7"
    "76928eaaa747b74636ab933809fd294609973d3db9aa2bbccc8b6b62c944391214dc8469e42f552e7984d21966e01b34"
    "826652b801b4f4d8241d8becb30d0d418d9046355b459dcd0a25d379e492113dfe2e058c464e92123bff8b91ed8ff111"
    "bb2b4e04622a96fd4b96969a6ae2de89479a9e32eb0eba1538ace5e15fa7a465186376adb89e3a8d089255d7c7ccb681"
    "74874578189220932ddf761b6831a67cc23fbfaa198648c967b2e1b922a2eb5cb46ae448187b67fbdb1405d9b2b6c9ee"
    "c5b4b0bd1299ce6f7f45e61d2456"
)
_PUBLIC_IP_CACHE = None
_DEVICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "devices.json")
_DEVICES_LOCK = threading.Lock()
_BD_AREAS = [("Dhaka", "A"), ("Chittagong", "B"), ("Rajshahi", "C"), ("Sylhet", "E"), ("Khulna", "D")]
_BD_IPS = ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"]

def _get_public_ip():
 global _PUBLIC_IP_CACHE
 if _PUBLIC_IP_CACHE:
  return _PUBLIC_IP_CACHE
 try:
  r = requests.get("https://api.ipify.org", timeout=3)
  if r.status_code == 200 and r.text.strip():
   _PUBLIC_IP_CACHE = r.text.strip()
   return _PUBLIC_IP_CACHE
 except Exception:
  pass
 return random.choice(_BD_IPS)

def _get_persistent_device(uid_key: str) -> Dict[str, str]:
 """Return or persist a per-account Android device ID and IP matching JXE_GLORY_V5."""
 key = str(uid_key)
 with _DEVICES_LOCK:
  devs = {}
  if os.path.exists(_DEVICES_FILE):
   try:
    with open(_DEVICES_FILE, "r", encoding="utf-8") as f:
     loaded = json.load(f)
     if isinstance(loaded, dict):
      devs = loaded
   except Exception:
    devs = {}
  if isinstance(devs.get(key), dict) and devs[key].get("unique_device_id"):
   return devs[key]
  entry = {
   "unique_device_id": f"Google|{uuid.uuid4()}",
   "client_ip": _get_public_ip(),
   "brand": "Xiaomi",
   "model": "Xiaomi 2210132C",
  }
  devs[key] = entry
  try:
   tmp = _DEVICES_FILE + ".tmp"
   with open(tmp, "w", encoding="utf-8") as f:
    json.dump(devs, f, indent=2)
   os.replace(tmp, _DEVICES_FILE)
  except Exception:
   pass
  return entry

class ProtoBuf:
 def __init__(self, data):
  self.data = data

 def varint(self, buffer: bytes, pos: int = 0) -> Tuple[int, int]:
  result, shift = 0, 0
  while shift < 64 and pos < len(buffer):
   byte = buffer[pos]
   pos += 1
   result |= (byte & 0x7F) << shift
   if not (byte & 0x80):
    return result, pos
   shift += 7
  return result, pos

 def repeated(self, data: bytes) -> List[int]:
  pos, out = 0, []
  while pos < len(data):
   val, pos = self.varint(data, pos)
   out.append(val)
  return out

 def string(self, buffer: bytes, pos: int) -> Tuple[str, int]:
  length, pos = self.varint(buffer, pos)
  newpos = min(pos + length, len(buffer))
  value = buffer[pos:newpos]
  try: value = value.decode("utf-8")
  except: pass
  return value, newpos

 def fixed32(self, buffer: bytes, pos: int) -> Tuple[int, int]:
  return (struct.unpack("<I", buffer[pos:pos + 4])[0], pos + 4) if pos + 4 <= len(buffer) else (0, pos)

 def fixed64(self, buffer: bytes, pos: int) -> Tuple[int, int]:
  return (struct.unpack("<Q", buffer[pos:pos + 8])[0], pos + 8) if pos + 8 <= len(buffer) else (0, pos)

 def parse_field(self, buffer: bytes, pos: int) -> Tuple[int, Any, int]:
  if pos >= len(buffer): return 0, None, pos
  key, pos = self.varint(buffer, pos)
  field_number, wire_type = key >> 3, key & 0x7
  try:
   if wire_type == 0: value, pos = self.varint(buffer, pos)
   elif wire_type == 1: value, pos = self.fixed64(buffer, pos)
   elif wire_type == 2: value, pos = self.string(buffer, pos)
   elif wire_type == 5: value, pos = self.fixed32(buffer, pos)
   else: return field_number, None, pos
  except (struct.error, IndexError):
   return field_number, None, pos
  return field_number, value, pos

 def protobuf(self, buffer: Optional[bytes] = None, offset: int = 0) -> Dict[str, Any]:
  if buffer is None:
   buffer = self.data
  result = {}
  while offset < len(buffer):
   field_number, value, offset = self.parse_field(buffer, offset)
   if isinstance(value, bytes) and value:
    try:
     nested = self.protobuf(value)
     if nested: value = nested
    except: pass
   key = str(field_number)
   result.setdefault(key, []).append(value)
  return {k: v[0] if len(v) == 1 else v for k, v in result.items()}

 def fieldsRaw(self, buf: bytes, pos: int) -> Tuple[int, int, bytes, int, int]:
  start = pos
  key, pos = self.varint(buf, pos)
  num, wt = key >> 3, key & 0x7
  if wt == 0: _, end = self.varint(buf, pos)
  elif wt == 1: end = pos + 8
  elif wt == 2:
   length, lp = self.varint(buf, pos)
   end = lp + length
  elif wt == 5: end = pos + 4
  else: return num, wt, b'', pos, pos
  return num, wt, buf[start:end], pos, end

 def EXTRACT_FIELDS(self, fields: List[int], mode: str = "repeated") -> List:
  cur = self.data
  for depth, target in enumerate(fields):
   pos = 0; found = False
   if depth == len(fields) - 1:
    results = []
    while pos < len(cur):
     num, wt, raw, val_start, val_end = self.fieldsRaw(cur, pos)
     if num == target:
      if mode == "repeated":
       if wt == 0:
        val, _ = self.varint(cur, val_start)
        results.append(val)
       elif wt == 2:
        _, lp = self.varint(cur, val_start)
        packed = cur[lp:val_end]
        results += self.repeated(packed)
      elif mode == "bytes":
       if wt == 2:
        _, lp = self.varint(cur, val_start)
        results.append(cur[lp:val_end])
       else:
        results.append(cur[val_start:val_end])
     pos = val_end
    if len(results) == 0: return []
    if len(results) == 1: return results[0]
    return results
   else:
    while pos < len(cur):
     num, wt, raw, val_start, val_end = self.fieldsRaw(cur, pos)
     if num == target and wt == 2:
      _, lp = self.varint(cur, val_start)
      cur = cur[lp:val_end]
      found = True; break
     pos = val_end
    if not found: return []
  return []


def Encrypt(value):
 value = int(value)
 result = []
 while value > 0x7F:
  result.append((value & 0x7F) | 0x80)
  value >>= 7
 result.append(value)
 return bytes(result)

def Decrypt(value):
 result, shift = 0, 0
 for byte in bytes.fromhex(value):
  result |= (byte & 0x7F) << shift
  if not (byte & 0x80):
   break
  shift += 7
 return result

def parse_results(parsed_results):
 result_dict = {}
 for result in parsed_results:
  if result.field not in result_dict:
   result_dict[result.field] = []
  field_data = {}
  if result.wire_type in ["varint", "string", "bytes"]:
   field_data = result.data
  elif result.wire_type == "length_delimited":
   field_data = parse_results(result.data.results)
  result_dict[result.field].append(field_data)
 return {
  key: value[0] if len(value) == 1
  else value for key, value in result_dict.items()
  }

protobuf_dec = lambda data: json.dumps(parse_results(
 Parser().parse(data)
 ), ensure_ascii=False)

def AES_CBC128(data, key, iv):
 cipher = AES.new(key, AES.MODE_CBC, iv)
 return cipher.encrypt(pad(data, 0x10))

def create_varint_field(field_number, value):
 field_header = (field_number << 3) | 0
 return Encrypt(field_header) + Encrypt(value)

def create_length_delimited_field(field_number, value):
 field_header = (field_number << 3) | 2
 encoded_value = value.encode() if isinstance(value, str) else value
 return Encrypt(field_header) + Encrypt(len(encoded_value)) + encoded_value

def pb_encode(fields):
 packet = bytearray()
 for field in sorted((int(k) for k in fields.keys())):
  value = fields[field] if field in fields else fields.get(str(field))
  if value is None:
   continue
  if isinstance(value, list):
   for item in value:
    if isinstance(item, dict):
     packet.extend(create_length_delimited_field(field, pb_encode(item)))
  elif isinstance(value, dict):
   nested_packet = pb_encode(value)
   packet.extend(create_length_delimited_field(field, nested_packet))
  elif isinstance(value, int):
   packet.extend(create_varint_field(field, value))
  elif isinstance(value, str) or isinstance(value, bytes):
   packet.extend(create_length_delimited_field(field, value))
 return bytes(packet)




class gayerr(Exception): pass
@dataclass
class account_data:
 access_token = ""
 open_id = ""
 platform = 0x4
 login_platform = 0x4
 main_active_platform = 0x4
 chat_ip = chat_port = online_ip = online_port  = ""
 create_time = None
 expiry_time = None
 guild_id = None
 guild_code = None
 login_token  = None
 account_id = None
 base_url = None
 login_time = None
 key = None
 iv = None


class gringay:
 @staticmethod
 def tokendecode(token):
  try:
   parts = token.split(".")
   if len(parts) != 3: raise gayerr("Invalid token format")
   payload = parts[1]
   payload += "=" * (0x4 - len(payload) % 0x4)
   return json.loads(base64.urlsafe_b64decode(payload).decode('utf-8'))
  except (ValueError, json.JSONDecodeError) as e: pass
 
 @staticmethod
 def format_timestamp(timestamp):
  if timestamp is None: return ""
  return time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(timestamp))

def storeApps(package):
 try:
  I = requests.get(f"https://play.google.com/store/apps/%s" % package, timeout=8)
  I = re.search(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', I.text)
  if I: return I.group(1)
 except Exception as e:
  log.warning("storeApps timeout/error: %s", e)
 return None

def bdversion(ver: str = None):
 requests.packages.urllib3.disable_warnings()
 fallback = {
  "server_url": DEFAULT_LOGIN_URL,
  "gop_url": DEFAULT_GOP_URL,
  "remote_version": CLIENT_VERSION,
  "latest_release_version": OB_VERSION,
  "cdn_url": DEFAULT_CDN_URL,
  "abhotupdate_cdn_url": DEFAULT_AB_CDN_URL,
  "vercfg_sign": DEFAULT_VERCFG_SIGN,
 }
 try:
  log.info("[bdversion] Fetching OB56 login config (ggwhitehawk) ...")
  url = (
   f"https://version.ggwhitehawk.com/live/ver.php"
   f"?version={CLIENT_VERSION}&lang=en&device=android&channel=android"
   "&appstore=googleplay&region=ID&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
  )
  res = requests.get(url, verify=False, timeout=10)
  if res.status_code == 200:
   data = res.json()
   # Keep client_version=1.135.4 & vercfg_sign=1.4e21d38902f781fc paired with _OB56_102/_OB56_108
   data["remote_version"] = CLIENT_VERSION
   data["vercfg_sign"] = DEFAULT_VERCFG_SIGN
   data["cdn_url"] = DEFAULT_CDN_URL
   data["abhotupdate_cdn_url"] = DEFAULT_AB_CDN_URL
   log.info("[bdversion] OK — server_url=%s release=%s client=%s",
            data.get("server_url", "?"), data.get("latest_release_version", OB_VERSION), CLIENT_VERSION)
   return data
  log.error("[bdversion] HTTP %d — using OB56 fallback", res.status_code)
  return fallback
 except Exception as e:
  log.error("[bdversion] Error: %s — using OB56 fallback", e)
  return fallback

class APIClient:
 def __init__(self):
  self._data = account_data()
  detail_vers = bdversion() or {}
  self.is_emulator = False
  self.language = "en"
  self.base_url = detail_vers.get("server_url") or DEFAULT_LOGIN_URL
  gop_raw = str(detail_vers.get("gop_url") or "")
  gop_list = [u.strip().rstrip("/") for u in gop_raw.split(";") if u.strip()]
  self.gop_url = gop_list[0] if gop_list else DEFAULT_GOP_URL
  self.client_version = CLIENT_VERSION
  self.release_version = detail_vers.get("latest_release_version") or OB_VERSION
  self.cdn_url = DEFAULT_CDN_URL
  self.abhotupdate_cdn_url = DEFAULT_AB_CDN_URL
  self.vercfg_sign = DEFAULT_VERCFG_SIGN
  self.key = OB56_KEY
  self.iv = OB56_IV
  self.session = requests.Session()
  self.session.headers.update({
  "User-Agent": UNITY_USER_AGENT,
  "X-GA": "v1 1",
  "Content-Type": "application/x-www-form-urlencoded",
  "Accept-Encoding": "deflate, gzip",
  "Accept": "*/*",
  "X-Unity-Version": UNITY_VERSION,
  "ReleaseVersion": self.release_version,
  })

 def auth_guest_token(self, uid, password):
  uid_str = str(uid).strip()
  pw_str = str(password).strip()
  log.info("[1/4] Garena Guest Token: uid=%s ...", uid_str)
  if not uid_str.isdigit() or not pw_str:
   self._data.auth_error_reason = "invalid guest credential format (expected numeric guest_uid:guest_password)"
   log.error("[1/4] Failed — invalid uid/password format for uid=%r", uid_str)
   return "auth_error"

  client_secret = bytes([
   50, 101, 101, 52, 52, 56, 49, 57, 101, 57, 98, 52, 53, 57, 56, 56,
   52, 53, 49, 52, 49, 48, 54, 55, 98, 50, 56, 49, 54, 50, 49, 56,
   55, 52, 100, 48, 100, 53, 100, 55, 97, 102, 57, 100, 56, 102, 55, 101,
   48, 48, 99, 49, 101, 53, 52, 55, 49, 53, 98, 55, 100, 49, 101, 51
  ]).decode()
  msdk_ua = f"GarenaMSDK/4.0.42(SM-E135F ;Android 14;en;GB;app {self.client_version} 2019118332;)"
  v2_payload = {
   "uid": int(uid_str),
   "password": pw_str,
   "client_id": 100067,
   "client_secret": client_secret,
   "client_type": 2,
   "response_type": "token",
  }
  v1_payload = {
   "uid": uid_str,
   "password": pw_str,
   "response_type": "token",
   "client_type": "2",
   "client_id": "100067",
   "client_secret": client_secret,
  }
  _ban_codes = {1013, 1014, 1015, 10013, 10014, 10015, 4026531857}
  _ban_words = ("ban", "suspend", "frozen", "freeze", "terminated", "blocked", "disabled", "restricted")

  endpoints = [
   ("v2", f"{self.gop_url.rstrip('/')}/api/v2/oauth/guest/token:grant"),
   ("v1", "https://100067.connect.garena.com/oauth/guest/token/grant"),
   ("v1", "https://ffmconnect.live.gop.garenanow.com/oauth/guest/token/grant"),
   ("v1", "https://auth.garena.com/oauth/guest/token/grant"),
  ]

  token_data = None
  last_data = None
  auth_err_count = 0

  for mode, grant_url in endpoints:
   hdrs = {
    "Host": urlparse(grant_url).netloc,
    "User-Agent": msdk_ua,
    "Content-Type": "application/json; charset=utf-8" if mode == "v2" else "application/x-www-form-urlencoded",
    "Accept": "application/json" if mode == "v2" else "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "close",
   }
   try:
    if httpx is not None:
     with httpx.Client(verify=False, timeout=10.0) as hx:
      resp = hx.post(grant_url, headers=hdrs, json=v2_payload) if mode == "v2" else hx.post(grant_url, headers=hdrs, data=v1_payload)
    else:
     resp = (
      requests.post(grant_url, headers=hdrs, json=v2_payload, verify=False, timeout=10)
      if mode == "v2"
      else requests.post(grant_url, headers=hdrs, data=v1_payload, verify=False, timeout=10)
     )

    if resp.status_code == 403:
     log.warning("[1/4] HTTP 403 on %s (possible WAF/IP block, trying next endpoint)...", grant_url)
     last_data = {"http_status": 403, "url": grant_url, "body": resp.text[:160]}
     continue
    if resp.status_code == 429:
     self._data.auth_error_reason = "Garena OAuth rate limited (HTTP 429 / error_too_many_requests)"
     log.error("[1/4] Rate limited (HTTP 429) on %s — wait before retrying", grant_url)
     return "rate_limited"

    raw_json = resp.json()
    last_data = raw_json
    candidate = raw_json.get("data") if isinstance(raw_json.get("data"), dict) else raw_json
    if isinstance(candidate, dict) and "access_token" in candidate:
     token_data = candidate
     break

    err_str = str(raw_json.get("error") or "").lower()
    ec = raw_json.get("error_code") or raw_json.get("code") or raw_json.get("errno")
    em = str(raw_json.get("error_message") or raw_json.get("msg") or err_str).lower()
    if ec == 1006 or err_str == "error_too_many_requests":
     self._data.auth_error_reason = "Garena OAuth rate limited (error_too_many_requests)"
     log.error("[1/4] Rate limited on %s. Response: %s", grant_url, raw_json)
     return "rate_limited"
    if (ec in _ban_codes) or any(w in em for w in _ban_words):
     self._data.banned_reason = f"Garena OAuth banned (code={ec})"
     return "banned"
    if err_str == "auth_error":
     auth_err_count += 1
     # Try at most one v1 fallback after v2 to avoid triggering HTTP 429 rate limits on invalid credentials
     if auth_err_count >= 2:
      break
   except Exception as e:
    log.warning("[1/4] %s error: %s", grant_url, e)

  try:
   if not token_data or "access_token" not in token_data:
    err_str = str((last_data or {}).get("error") or "").lower() if isinstance(last_data, dict) else ""
    if err_str == "auth_error":
     self._data.auth_error_reason = (
      "auth_error — Garena menolak guest_uid:guest_password. "
      "Pastikan kredensial berasal dari guest100067.dat (bukan UID in-game), password benar, dan akun guest belum di-bind/dihapus."
     )
     log.error("[1/4] Failed — %s Response: %s", self._data.auth_error_reason, last_data)
     return "auth_error"
    log.error("[1/4] Failed — no access_token returned. Response: %s", last_data)
    return "account not found"
   self._data.access_token = token_data["access_token"]
   self._data.open_id = token_data["open_id"]
   self._data.platform = token_data.get("platform", 0x4)
   self._data.login_platform = token_data.get("login_platform", 0x4)
   self._data.main_active_platform = token_data.get("main_active_platform")
   self._data.create_time = token_data.get("create_time")
   self._data.expiry_time = token_data.get("expiry_time")
   self._data.auth_uid = uid_str
   log.info("[1/4] OK — open_id=%s", self._data.open_id)
  except Exception as e:
   log.error("[1/4] Failed — %s: %s", type(e).__name__, e)
   return "account not found"

 def auth_token_inspect(self, access_token):
  log.info("[1/4] Garena Token Inspect: token=%s...", access_token[:16])
  data = None
  for inspect_url in (
   "https://100067.connect.garena.com/oauth/token/inspect",
   "https://auth.garena.com/oauth/token/inspect",
  ):
   try:
    data = requests.get(
     inspect_url,
     params={"token": access_token},
     timeout=10,
    ).json()
    if "open_id" in data:
     break
   except Exception as e:
    log.warning("[1/4] %s error: %s", inspect_url, e)
  try:
   if not data or "open_id" not in data:
    log.error("[1/4] Failed — invalid token. Response: %s", data)
    raise gayerr("Invalid access token")
   self._data.access_token = access_token
   self._data.open_id = data["open_id"]
   self._data.platform = data.get("platform", 0x4)
   self._data.login_platform = data.get("login_platform", 0x4)
   self._data.main_active_platform = data.get("main_active_platform")
   self._data.create_time = data.get("create_time")
   self._data.expiry_time = data.get("expiry_time")
   self._data.auth_uid = str(data.get("uid") or self._data.open_id)
   log.info("[1/4] OK — open_id=%s", self._data.open_id)
  except gayerr: raise
  except Exception as e:
   log.error("[1/4] Failed — %s: %s", type(e).__name__, e)

 def _unity_headers(self, host_hdr: str, auth_token: str = "") -> Dict[str, str]:
  hdrs = {
   "Host": host_hdr,
   "Accept": "*/*",
   "Accept-Encoding": "deflate, gzip",
   "Content-Type": "application/x-www-form-urlencoded",
   "ReleaseVersion": self.release_version,
   "User-Agent": UNITY_USER_AGENT,
   "X-GA": "v1 1",
   "X-GA-SV": str(int(time.time())),
   "X-Unity-Version": UNITY_VERSION,
  }
  if auth_token:
   hdrs["Authorization"] = f"Bearer {auth_token}"
  return hdrs

 def _build_common_login_fields(self):
  uid_key = getattr(self._data, "auth_uid", None) or self._data.open_id
  dev = _get_persistent_device(uid_key)
  dev_id = dev.get("unique_device_id") or f"Google|{uuid.uuid4()}"
  ip = dev.get("client_ip") or _get_public_ip()
  field_106 = f"{self.cdn_url}|{self.abhotupdate_cdn_url}|6a424c8e961f5b2ca2bb70259b5a2685"
  return {
   3: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
   4: "free fire",
   5: 1,
   7: CLIENT_VERSION,
   8: "Android OS 9 / API-28 (PQ3A.190605.09022056/3793265)",
   9: "Handheld",
   10: "Verizon",
   11: "WIFI",
   12: 1280,
   13: 720,
   14: "240",
   15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 4",
   16: 7971,
   17: "Adreno (TM) 750",
   18: "OpenGL ES 3.1 v1",
   19: dev_id,
   20: ip,
   21: "en",
   22: str(self._data.open_id),
   23: "4",
   24: "Handheld",
   25: "Xiaomi 2210132C",
   26: "ID",
   29: str(self._data.access_token),
   30: 1,
   41: "Verizon",
   42: "WIFI",
   57: "7428b253defc164018c604a1ebbfebdf",
   60: 52692,
   61: 47181,
   62: 2519,
   63: 726,
   64: 24041,
   65: 28234,
   66: 49505,
   67: 52692,
   73: 2,
   74: "/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/lib/arm64",
   76: 1,
   77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-IvlePL3CBy1rVOMJGfd-wA==/base.apk",
   78: 3,
   79: 2,
   81: "64",
   83: CLIENT_VERSION_CODE,
   85: 3,
   86: "OpenGLES2",
   87: 4095,
   88: 4,
   92: 9889,
   93: "android",
   94: "KqsHT1m12gXw39I5SpFZOfGWIfwno/o4hdm7Qgn1vZRO4zhLN13TRgoFV4AtlhuyhQ+bnv1ZPTAM3duJuW/Vr5nlK7U=",
   95: 51111207,
   96: '{"cur_rate":null,"support_etc2":false}',
   97: 1,
   99: "4",
   100: "4",
   102: _OB56_102,
   104: 16793,
   105: 1,
   106: field_106,
   107: DEFAULT_VERCFG_SIGN,
   108: _OB56_108,
  }

 def MajorLogin(self):
  login_url = self.base_url.rstrip("/")
  log.info("[2/4] MajorLogin: open_id=%s -> %s/MajorLogin ...", self._data.open_id, login_url)
  try:
   fields = self._build_common_login_fields()
   payload = AES_CBC128(pb_encode(fields), self.key, self.iv)
   host_hdr = urlparse(login_url).netloc or "loginbp.ppmainecoonghj.com"
   hdrs = self._unity_headers(host_hdr)
   if httpx is not None:
    with httpx.Client(verify=False, follow_redirects=True, timeout=10.0) as hx:
     response = hx.post(f"{login_url}/MajorLogin", headers=hdrs, content=payload)
   else:
    response = self.session.post(f"{login_url}/MajorLogin", headers=hdrs, data=payload, verify=False, timeout=10)
   raw_bytes = response.content
   res, pb = {}, None
   best_score = -1
   for off in (0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4):
    if off >= len(raw_bytes):
     continue
    try:
     cand_pb = ProtoBuf(raw_bytes[off:])
     cand_res = cand_pb.protobuf()
    except Exception:
     continue
    if not isinstance(cand_res, dict) or not cand_res:
     continue
    tok = cand_res.get("8")
    has_jwt = bool(cand_res.get("1") and isinstance(tok, str) and "." in tok)
    has_url = bool(cand_res.get("10"))
    score = len(cand_res) + (100 if has_jwt else 0) + (50 if has_url else 0)
    if score > best_score:
     best_score, pb, res = score, cand_pb, cand_res
    if has_jwt and has_url:
     break
   self._data.account_id = res.get("1")
   self._data.server = res.get("3") or res.get("2")
   self._data.login_token = res.get("8")
   srv_url = res.get("10") or ""
   if srv_url and not srv_url.startswith(("http://", "https://")):
    srv_url = "https://" + srv_url
   self._data.base_url = srv_url.rstrip("/")
   self._data.login_time = res.get("21")
   k_ext = pb.EXTRACT_FIELDS([22], mode="bytes") if pb else None
   iv_ext = pb.EXTRACT_FIELDS([23], mode="bytes") if pb else None
   self._data.key = k_ext if isinstance(k_ext, (bytes, bytearray)) and len(k_ext) == 16 else self.key
   self._data.iv = iv_ext if isinstance(iv_ext, (bytes, bytearray)) and len(iv_ext) == 16 else self.iv
   if not self._data.login_token:
    err_detail = ""
    f13 = None
    if len(raw_bytes) > 64:
     try:
      err_pb = ProtoBuf(raw_bytes[64:]).protobuf()
      f13 = err_pb.get("13")
     except Exception:
      f13 = None
    if isinstance(f13, dict) and (f13.get("4") or f13.get("1") == 1):
     reason = str(f13.get("4") or "banned")
     ban_ts = f", banned_at={gringay.format_timestamp(f13['3'])} UTC" if isinstance(f13.get("3"), int) and f13["3"] > 0 else ""
     self._data.banned_reason = f"ACCOUNT BANNED (reason={reason}{ban_ts})"
     err_detail = f" ({self._data.banned_reason})"
    else:
     low_raw = raw_bytes.decode("latin1", errors="ignore").lower()
     for bw in ("protection bypass", "account banned", "suspended", "frozen", "modifiers", "abnormal data", "abnormal_game_client"):
      if bw in low_raw:
       self._data.banned_reason = bw
       err_detail = f" ({bw})"
       break
    log.error("[2/4] Failed — no login_token%s. HTTP %d, body hex: %s", err_detail, response.status_code, raw_bytes.hex()[:120])
   else:
    log.info("[2/4] OK — account_id=%s server=%s", self._data.account_id, self._data.server)
  except Exception as e:
   log.error("[2/4] Failed — %s: %s", type(e).__name__, e)

 def GetLoginData(self):
  if not self._data.login_token or not self._data.base_url:
   log.error("[3/4] Skipped GetLoginData — MajorLogin did not return token/base_url")
   return
  log.info("[3/4] GetLoginData: %s/GetLoginData ...", self._data.base_url)
  try:
   fields = self._build_common_login_fields()
   fields[90] = "Jakarta"
   fields[91] = "JK"
   fields[99] = "0"
   fields[103] = 1
   fields[108] = _OB56_LOGINDATA_108
   payload = AES_CBC128(pb_encode(fields), self.key, self.iv)
   host_hdr = urlparse(self._data.base_url).netloc or "clientbp.ppmainecoonghj.com"
   hdrs = self._unity_headers(host_hdr, self._data.login_token)
   if httpx is not None:
    with httpx.Client(verify=False, follow_redirects=True, timeout=10.0) as hx:
     response = hx.post(f"{self._data.base_url}/GetLoginData", headers=hdrs, content=payload)
   else:
    response = self.session.post(f"{self._data.base_url}/GetLoginData", headers=hdrs, data=payload, verify=False, timeout=10)
   raw_bytes = response.content
   data = {}
   for off in (0, 64, 48, 32, 80, 16, 128, 8, 96):
    if off >= len(raw_bytes):
     continue
    try:
     cand = json.loads(protobuf_dec(raw_bytes[off:].hex()))
     if isinstance(cand, dict) and len(cand) >= 3:
      data = cand
      break
    except Exception:
     continue
   self.logindata = data
   self._data.guild_id = data.get("20")
   self._data.guild_code = data.get("55")
   sv, chat = str(data.get("14") or ""), str(data.get("32") or "")
   if ":" in chat:
    self._data.chat_ip, self._data.chat_port = chat.rsplit(":", 1)
   if ":" in sv:
    self._data.online_ip, self._data.online_port = sv.rsplit(":", 1)
   log.info("[3/4] OK — chat=%s:%s | online=%s:%s | guild=%s",
    self._data.chat_ip, self._data.chat_port,
    self._data.online_ip, self._data.online_port,
    self._data.guild_id or "none")
  except Exception as e:
   log.error("[3/4] Failed — %s: %s", type(e).__name__, e)

 def TAO_PACKET_XT(self) -> bytes:
  log.info("[4/4] Build UserAuthPacket ...")
  try:
   if not self._data.login_token or not self._data.key or not self._data.iv:
    return b""
   esid = lambda rec: (
    lambda s: s.get(str(rec).upper(), 25))(
     {x["2"].upper(): x["1"] for x in self.logindata.get("19", [])}
    )
   reg_code = int(esid(self._data.server))
   self._data.esid = reg_code
   ct_bytes = AES_CBC128(self._data.login_token.encode(), self._data.key, self._data.iv)
   uid_hex = f"{int(self._data.account_id):016x}"
   ts_hex = f"{int(self._data.login_time):08x}"
   enc_len = f"{len(ct_bytes):08x}"
   result = bytes.fromhex(f"73{reg_code:02X}{uid_hex}{ts_hex}00000000{ts_hex}{enc_len}{ct_bytes.hex()}")
   log.info("[4/4] OK — AuthPacket %d bytes | Login complete", len(result))
   return result
  except Exception as e:
   log.error("[4/4] Failed — %s: %s", type(e).__name__, e)
   return b""

 def TAO_CHAT_PACKET_XT(self) -> bytes:
  try:
   if not self._data.login_token or not self._data.key or not self._data.iv:
    return b""
   reg_code = int(getattr(self._data, "esid", 25) or 25)
   ct_bytes = AES_CBC128(self._data.login_token.encode(), self._data.key, self._data.iv)
   uid_hex = f"{int(self._data.account_id):016x}"
   ts_hex = f"{int(self._data.login_time):08x}"
   enc_len = f"{len(ct_bytes):08x}"
   return bytes.fromhex(f"92{reg_code:02X}{uid_hex}{ts_hex}{enc_len}{ct_bytes.hex()}")
  except Exception as e:
   log.error("[4/4] ChatAuthPacket Failed — %s: %s", type(e).__name__, e)
   return b""

 def auth(self, access_token, is_emulator = False):
  try:
   self.is_emulator = is_emulator
   target = str(access_token or "").strip().lstrip("\ufeff")
   if ":" in target:
    uid, password = target.split(":", 1)
    res_auth = self.auth_guest_token(uid.strip(), password.strip())
    if res_auth == "banned":
     return {"error": getattr(self._data, "banned_reason", "") or "banned", "permanent": True}
    if res_auth == "auth_error":
     return {"error": getattr(self._data, "auth_error_reason", "") or "auth_error", "permanent": True}
    if res_auth == "rate_limited":
     return {"error": getattr(self._data, "auth_error_reason", "") or "rate_limited", "permanent": False}
    if res_auth == "account not found":
     return "account not found"
   else:
    self.auth_token_inspect(target)
   self.MajorLogin()
   if not self._data.login_token:
    return {"error": getattr(self._data, "banned_reason", "") or "account not found", "permanent": True} if getattr(self._data, "banned_reason", None) else "account not found"
   self.GetLoginData()
   auth_pkt = self.TAO_PACKET_XT()
   if not auth_pkt:
    return "account not found"
   return self._build_api_response(auth_pkt)
  except Exception as e:
   log.error("[AUTH] Unexpected error — %s: %s", type(e).__name__, e)
 
 def _build_api_response(self, authpacket):
  if not self._data.login_token: return "account not found"
  data = gringay.tokendecode(self._data.login_token)
  if self._data.guild_id:
   guild = {}
   guild["id"] = self._data.guild_id
   guild["secret_code"] = self._data.guild_code
  else: guild = False

  saddress = {}
  saddress["chatip"] = self._data.chat_ip
  saddress["chatport"] = self._data.chat_port
  saddress["onlineip"] = self._data.online_ip
  saddress["onlineport"] = self._data.online_port  
  response = {}
  response["CreateTime"] = gringay.format_timestamp(self._data.create_time)
  response["ExpiryTime"] = gringay.format_timestamp(self._data.expiry_time)
  response["UserAuthPacket"] = list(authpacket)
  response["UserChatAuthPacket"] = list(self.TAO_CHAT_PACKET_XT())
  response["UserAuthToken"] = self._data.login_token
  response["UserNickName"] = data.get("nickname")
  response["UserAccountUID"] = data.get("account_id")
  response["LockRegion"] = data.get("lock_region")
  response["RegionCode"] = getattr(self._data, "esid", 25)
  response["ClientVersion"] = data.get("client_version")
  response["IsEmulator"] = data.get("is_emulator")
  response["GuildData"] = guild
  response["BaseUrl"] = self._data.base_url or ""
  response["key"] = list(self._data.key)
  response["iv"] = list(self._data.iv)
  response["logindata"] = self.logindata
  response["GameServerAddress"] = saddress
  return response

class FreeFireAPI: 
 def __init__(self):
  self.client = APIClient()
 def get(self, target: str, is_emulator: bool = False):
  return self.client.auth(target, is_emulator)