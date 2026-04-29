#!/usr/bin/env python3
# 用您提供的公钥精确内容计算指纹

import hashlib
import base64
from cryptography.hazmat.primitives import serialization

# 您提供的公钥（精确格式）
PUBLIC_KEY_YOU_PROVIDED = """-----BEGIN PUBLIC KEY----- 
 MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc= 
 -----END PUBLIC KEY-----"""

# 清理格式
PUBLIC_KEY_CLEAN = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc=
-----END PUBLIC KEY-----"""

# 您截图中的SHA-256
EXPECTED_SHA256 = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"

print("=" * 120)
print("🔐 用您提供的公钥精确内容计算SHA-256")
print("=" * 120)

def test_public_key(public_key_str, label):
    print(f"\n{'='*120}")
    print(f"📋 {label}")
    print(f"{'='*120}")
    print(f"\n公钥内容:")
    print(repr(public_key_str))
    
    try:
        public_key = serialization.load_pem_public_key(public_key_str.encode('utf-8'))
        
        # 获取DER编码
        der_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        # 计算SHA-256
        sha256_hash = hashlib.sha256(der_bytes).hexdigest()
        
        print(f"\n🔑 SHA-256指纹:")
        print(f"   {sha256_hash}")
        
        print(f"\n📋 您截图中的SHA-256:")
        print(f"   {EXPECTED_SHA256}")
        
        print(f"\n{'='*120}")
        if sha256_hash.lower() == EXPECTED_SHA256.lower():
            print("✅ 匹配！")
            return True
        else:
            print("❌ 不匹配")
            return False
            
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        return False

# 测试1 - 用您原始提供的（有空格）
test1 = test_public_key(PUBLIC_KEY_YOU_PROVIDED, "您提供的原始公钥")

# 测试2 - 用清理后的格式
test2 = test_public_key(PUBLIC_KEY_CLEAN, "清理后的公钥")

print(f"\n{'='*120}")
print(f"📊 总结:")
print(f"{'='*120}")
print(f"   原始格式匹配: {test1}")
print(f"   清理格式匹配: {test2}")
print(f"{'='*120}")
