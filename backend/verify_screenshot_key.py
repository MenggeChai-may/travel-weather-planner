#!/usr/bin/env python3
# 精确验证截图中的公钥

import hashlib
from cryptography.hazmat.primitives import serialization

# 截图中显示的公钥（精确复制）
PUBLIC_KEY_FROM_SCREENSHOT = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc=
-----END PUBLIC KEY-----"""

# 用户提供的SHA-256
USER_SHA256 = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"

print("=" * 120)
print("🔍 精确验证截图中的公钥")
print("=" * 120)

print(f"\n📋 截图中的公钥:")
print(PUBLIC_KEY_FROM_SCREENSHOT)

# 计算SHA-256
try:
    public_key = serialization.load_pem_public_key(PUBLIC_KEY_FROM_SCREENSHOT.encode('utf-8'))
    der_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    sha256_hash = hashlib.sha256(der_bytes).hexdigest()
    
    print(f"\n🔑 计算得到的SHA-256:")
    print(f"   {sha256_hash}")
    
    print(f"\n📋 用户提供的SHA-256:")
    print(f"   {USER_SHA256}")
    
    print(f"\n{'='*120}")
    if sha256_hash.lower() == USER_SHA256.lower():
        print("✅ 匹配！")
    else:
        print("❌ 不匹配！")
        print(f"\n💡 这意味着截图中的公钥和实际上传的不是同一个！")
        
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

# 检查是否有其他密钥文件
print(f"\n{'='*120}")
print("🔍 检查项目中的所有密钥文件")
print(f"{'='*120}")

import glob
key_files = glob.glob("*.pem") + glob.glob("*.key")

for key_file in key_files:
    try:
        with open(key_file, 'r') as f:
            content = f.read()
        
        if "PUBLIC KEY" in content:
            pub_key = serialization.load_pem_public_key(content.encode('utf-8'))
            der = pub_key.public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            sha = hashlib.sha256(der).hexdigest()
            
            print(f"\n📄 {key_file}:")
            print(f"   SHA-256: {sha}")
            
            if sha.lower() == USER_SHA256.lower():
                print("   ✅✅✅ 匹配用户提供的SHA-256！")
                print("   ⚠️  这个公钥对应的私钥在哪里？")
                
    except Exception as e:
        print(f"\n📄 {key_file}: 无法解析")
