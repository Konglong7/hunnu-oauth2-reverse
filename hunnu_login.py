"""
湖南师范大学统一认证平台模拟登录
目标: https://oauth2.hunnu.edu.cn/login
加密方式: JSON → Base64 编码 → POST form 参数 e
"""

import requests
import base64
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class HunnuLogin:
    """湖南师范大学统一认证登录"""

    SVC_URL = "https://oauth2.hunnu.edu.cn"
    DEFAULT_CLIENT_ID = "65faa994-e78c-466e-be10-583795ed261d"
    DEFAULT_REDIRECT_URI = "https://front.hunnu.edu.cn/oauth2/callback?redirect=%2Findex"
    DEFAULT_STATE = "portal"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/146.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Origin": "https://login.hunnu.edu.cn",
            "Referer": "https://login.hunnu.edu.cn/",
        })
        self.token = None

    def _get_token(self):
        """获取 JWT Bearer token"""
        resp = self.session.get(f"{self.SVC_URL}/token", verify=False)
        data = resp.json()
        if not data.get("state"):
            raise Exception(f"获取token失败: {data.get('message')}")
        self.token = data["data"]["token"]
        print(f"[+] Token: {self.token[:50]}...")

    def _encode(self, identity, password,
                client_id=None, redirect_uri=None, state=None):
        """
        核心: 构造登录参数并 Base64 编码
        前端 JS 源码还原:
          const obj = { client_id, redirect_uri, state, mode:"password",
                        identity, password };
          const e = Base64.encode(JSON.stringify(obj));
        """
        obj = {
            "client_id": client_id or self.DEFAULT_CLIENT_ID,
            "redirect_uri": redirect_uri or self.DEFAULT_REDIRECT_URI,
            "state": state or self.DEFAULT_STATE,
            "mode": "password",
            "identity": identity,
            "password": password,
        }
        return base64.b64encode(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
        ).decode()

    def login(self, identity, password, **kwargs):
        """执行登录, 返回响应 dict"""
        if not self.token:
            self._get_token()

        encoded = self._encode(identity, password, **kwargs)
        print(f"[+] Encoded: {encoded[:60]}...")

        resp = self.session.post(
            f"{self.SVC_URL}/login",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"e": encoded},
            verify=False,
        )
        return resp.json()


# ===================== 快速验证 =====================
def verify():
    """验证本地编码与抓包数据一致"""
    cases = [
        {
            "identity": "123123", "password": "123123",
            "expected": "eyJjbGllbnRfaWQiOiI2NWZhYTk5NC1lNzhjLTQ2NmUtYmUxMC01ODM3OTVlZDI2MWQi"
                        "LCJyZWRpcmVjdF91cmkiOiJodHRwczovL2Zyb250Lmh1bm51LmVkdS5jbi9vYXV0aDIv"
                        "Y2FsbGJhY2s/cmVkaXJlY3Q9JTJGaW5kZXgiLCJzdGF0ZSI6InBvcnRhbCIsIm1vZGUi"
                        "OiJwYXNzd29yZCIsImlkZW50aXR5IjoiMTIzMTIzIiwicGFzc3dvcmQiOiIxMjMxMjMifQ==",
        },
        {
            "identity": "123456789", "password": "123456789",
            "expected": "eyJjbGllbnRfaWQiOiI2NWZhYTk5NC1lNzhjLTQ2NmUtYmUxMC01ODM3OTVlZDI2MWQi"
                        "LCJyZWRpcmVjdF91cmkiOiJodHRwczovL2Zyb250Lmh1bm51LmVkdS5jbi9vYXV0aDIv"
                        "Y2FsbGJhY2s/cmVkaXJlY3Q9JTJGaW5kZXgiLCJzdGF0ZSI6InBvcnRhbCIsIm1vZGUi"
                        "OiJwYXNzd29yZCIsImlkZW50aXR5IjoiMTIzNDU2Nzg5IiwicGFzc3dvcmQiOiIxMjM0NTY3ODkifQ==",
        },
    ]

    client = HunnuLogin()
    all_pass = True
    for i, case in enumerate(cases, 1):
        actual = client._encode(case["identity"], case["password"])
        ok = actual == case["expected"]
        all_pass = all_pass and ok
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] Case {i}: identity={case['identity']}")

    return all_pass


if __name__ == "__main__":
    print("=" * 50)
    print("  湖南师范大学统一认证 - 逆向验证 & 模拟登录")
    print("=" * 50)

    # 1) 本地编码验证
    print("\n[验证] 本地编码 vs 抓包数据:")
    if verify():
        print("[OK] 编码验证全部通过!")
    else:
        print("[FAIL] 编码验证失败!")

    # 2) 在线登录测试
    print("\n[登录] 输入账号密码测试 (直接回车跳过):")
    identity = input("  学号: ").strip()
    if identity:
        password = input("  密码: ").strip()
        client = HunnuLogin()
        result = client.login(identity, password)
        print(f"\n[结果] {json.dumps(result, ensure_ascii=False)}")
