#!/usr/bin/env python3
# 从私钥中提取公钥

from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    Encoding,
    PublicFormat,
    NoEncryption
)

print("=" * 100)
print("🔐 从私钥提取公钥")
print("=" * 100)

# 提供的私钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

print("\n📋 使用的私钥:")
print(PRIVATE_KEY)

try:
    # 加载私钥
    private_key = load_pem_private_key(
        PRIVATE_KEY.encode('utf-8'),
        password=None
    )
    
    # 提取公钥
    public_key = private_key.public_key()
    
    # 序列化公钥
    public_key_pem = public_key.public_bytes(
        encoding=Encoding.PEM,
        format=PublicFormat.SubjectPublicKeyInfo
    )
    
    print("\n" + "=" * 100)
    print("✅ 公钥已提取")
    print("=" * 100)
    print("\n📋 公钥内容 (请上传到和风天气控制台):")
    print(public_key_pem.decode('utf-8'))
    
    # 保存到文件
    with open("provided_public_key.pem", "wb") as f:
        f.write(public_key_pem)
    
    print("\n✅ 公钥已保存到: provided_public_key.pem")
    
    print("\n" + "=" * 100)
    print("🎯 下一步操作")
    print("=" * 100)
    print("\n1️⃣  登录 https://dev.qweather.com/")
    print("2️⃣  进入项目设置")
    print("3️⃣  找到JWT/密钥管理")
    print("4️⃣  确认凭据ID为: CJ59BRBWA7")
    print("5️⃣  将上面的公钥内容粘贴上传")
    print("6️⃣  等待验证通过")
    print("7️⃣  告诉我可以继续测试API了")
    print("=" * 100)
    
except Exception as e:
    print(f"\n❌ 提取公钥失败: {e}")
    import traceback
    traceback.print_exc()
