#!/usr/bin/env python3
# 和风天气ED25519 JWT认证实现

import requests
import json
import time

# ED25519 JWT签名 - 需要安装 cryptography 库
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    print("⚠️ cryptography 库未安装，ED25519 JWT功能不可用")
    print("💡 如需安装: pip install cryptography")
    CRYPTO_AVAILABLE = False

print("=" * 100)
print("🔐 和风天气ED25519 JWT认证配置指南")
print("=" * 100)

if not CRYPTO_AVAILABLE:
    print("\n❌ 需要先安装 cryptography 库")
    print("💡 运行: pip install cryptography")
    exit(1)

print("\n" + "=" * 100)
print("📋 需要从和风天气控制台获取以下信息")
print("=" * 100)
print("1. ED25519私钥 (PEM格式)")
print("2. ED25519公钥 (可选)")
print("3. API Key (有时两者都需要)")
print("\n💡 请登录 https://dev.qweather.com/ 在项目中查看密钥信息")

# 示例配置 - 请根据实际情况修改
EXAMPLE_CONFIG = {
    "private_key_pem": """-----BEGIN PRIVATE KEY-----
# 这里粘贴您从和风天气获取的ED25519私钥
-----END PRIVATE KEY-----""",
    
    "api_key": "3b23528096d347b9ade4a0db934c8d24"
}

print("\n" + "=" * 100)
print("🔧 JWT生成实现示例")
print("=" * 100)

def generate_jwt_with_ed25519(private_key_pem, api_key):
    """使用ED25519私钥生成JWT Token"""
    
    if not CRYPTO_AVAILABLE:
        return None
    
    try:
        # 加载ED25519私钥
        private_key = load_pem_private_key(
            private_key_pem.encode('utf-8'),
            password=None,
            backend=default_backend()
        )
        
        # JWT Header
        header = {
            "alg": "EdDSA",
            "typ": "JWT"
        }
        
        # JWT Payload
        payload = {
            "iss": "qweather",
            "sub": api_key,
            "iat": int(time.time()),
            "exp": int(time.time()) + 3600  # 1小时过期
        }
        
        # 注意：完整的JWT实现需要base64编码和签名
        # 这里是概念示例，实际使用需要完整实现
        
        print("\n📝 JWT配置:")
        print(f"   Header: {header}")
        print(f"   Payload: {payload}")
        
        return "JWT_TOKEN_PLACEHOLDER"
        
    except Exception as e:
        print(f"\n❌ JWT生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None

print("\n" + "=" * 100)
print("📋 检查清单")
print("=" * 100)
print("请在和风天气开发者控制台检查:")
print("\n1. ✅ 确认您的项目类型 (Web API / SDK)")
print("2. ✅ 查看API Key的权限设置")
print("3. ✅ 检查是否有IP白名单/域名白名单")
print("4. ✅ 查看密钥管理部分是否有ED25519")
print("5. ✅ 查看API文档中关于认证方式的说明")
print("\n💡 提示: 如果是免费开发版，通常不需要JWT，直接用URL参数key即可！")
print("   如果是企业版或高级版，可能需要ED25519 JWT认证")
print("=" * 100)

print("\n🎯 建议:")
print("   1. 先在和风天气控制台仔细查看您的API文档")
print("   2. 确认您的API应该使用哪种认证方式")
print("   3. 查看是否有IP白名单限制")
print("   4. 截图或复制控制台信息，我们可以根据实际情况调整代码")
print("=" * 100)
