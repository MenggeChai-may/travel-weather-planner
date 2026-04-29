#!/usr/bin/env python3
# 验证公钥的SHA-256指纹是否匹配

import hashlib
import base64
from cryptography.hazmat.primitives import serialization

# 公钥
PUBLIC_KEY = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc=
-----END PUBLIC KEY-----"""

# 您截图中的SHA-256指纹
EXPECTED_SHA256 = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"

print("=" * 120)
print("🔐 验证公钥SHA-256指纹")
print("=" * 120)

# 加载公钥
try:
    public_key = serialization.load_pem_public_key(PUBLIC_KEY.encode('utf-8'))
    
    # 获取DER编码（PKIX SubjectPublicKeyInfo格式）
    der_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    # 计算SHA-256
    sha256_hash = hashlib.sha256(der_bytes).hexdigest()
    
    print(f"\n🔑 我们的公钥SHA-256:")
    print(f"   {sha256_hash}")
    
    print(f"\n📋 您截图中的SHA-256:")
    print(f"   {EXPECTED_SHA256}")
    
    print(f"\n{'='*120}")
    if sha256_hash.lower() == EXPECTED_SHA256.lower():
        print("✅ 公钥指纹匹配！")
        print("   您上传到控制台的公钥是正确的！")
    else:
        print("❌ 公钥指纹不匹配！")
        print("   您上传的公钥和我们当前使用的不一致！")
    
    print(f"\n💡 如果不匹配，可能的原因:")
    print("   1. 您上传的公钥和我们生成的不是一对")
    print("   2. 公钥格式有细微差异")
    print(f"\n{'='*120}")
    
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
