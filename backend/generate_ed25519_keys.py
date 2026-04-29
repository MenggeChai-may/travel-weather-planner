#!/usr/bin/env python3
# 使用Python生成ED25519密钥对

import os
import base64

print("=" * 100)
print("🔐 生成ED25519密钥对")
print("=" * 100)

# 尝试使用cryptography库
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (
        Encoding,
        PrivateFormat,
        PublicFormat,
        NoEncryption
    )
    
    print("✅ 使用cryptography库可用")
    
    # 生成私钥
    print("\n🔑 正在生成ED25519私钥...")
    private_key = Ed25519PrivateKey.generate()
    
    # 序列化私钥
    private_pem = private_key.private_bytes(
        encoding=Encoding.PEM,
        format=PrivateFormat.PKCS8,
        encryption_algorithm=NoEncryption()
    )
    
    # 获取公钥
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=Encoding.PEM,
        format=PublicFormat.SubjectPublicKeyInfo
    )
    
    # 保存文件
    private_key_path = "ed25519-private.pem"
    public_key_path = "ed25519-public.pem"
    
    with open(private_key_path, "wb") as f:
        f.write(private_pem)
    with open(public_key_path, "wb") as f:
        f.write(public_pem)
    
    print(f"\n✅ 私钥已保存: {private_key_path}")
    print(f"✅ 公钥已保存: {public_key_path}")
    
    print("\n" + "=" * 100)
    print("📋 公钥内容 (需要上传到和风天气控制台)")
    print("=" * 100)
    print(public_pem.decode('utf-8'))
    
    print("\n" + "=" * 100)
    print("📋 私钥内容 (用于签名JWT)")
    print("=" * 100)
    print(private_pem.decode('utf-8'))
    
    print("\n" + "=" * 100)
    print("🎯 下一步操作")
    print("=" * 100)
    print("1. 复制上面的公钥内容")
    print("2. 登录 https://dev.qweather.com/")
    print("3. 在项目设置中找到密钥管理")
    print("4. 将公钥内容粘贴并上传")
    print("5. 等待公钥验证通过")
    print("6. 然后我们继续编写JWT签名代码")
    print("=" * 100)
    
except ImportError:
    print("❌ cryptography库未安装")
    print("\n💡 正在尝试安装...")
    import subprocess
    subprocess.check_call(["pip", "install", "cryptography"])
    print("\n✅ cryptography库安装成功，请重新运行此脚本")
    
except Exception as e:
    print(f"\n❌ 密钥生成失败: {e}")
    import traceback
    traceback.print_exc()
