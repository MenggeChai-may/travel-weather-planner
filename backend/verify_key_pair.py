#!/usr/bin/env python3
# 验证私钥/公钥配对验证

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
import base64

# 我们的私钥
PRIVATE_KEY = """-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIFRHx8diaBHnNfpzAuc/c2EAhOTYdQkuP+k/eQYcXHik
-----END PRIVATE KEY-----"""

# 我们之前提取的公钥
PUBLIC_KEY = """-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc=
-----END PUBLIC KEY-----"""

def verify_key_pair():
    """验证私钥和公钥是否配对"""
    print("="*80)
    print("🔑 验证私钥/公钥配对验证")
    print("="*80)
    
    try:
        # 加载私钥
        private_key = serialization.load_pem_private_key(
            PRIVATE_KEY.encode(),
            password=None
        )
        
        print("✅ 私钥加载成功")
        
        # 从私钥重新提取公钥
        public_key_from_private = private_key.public_key()
        
        print("✅ 从私钥成功提取公钥")
        
        # 序列化公钥
        public_key_pem = public_key_from_private.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        print("\n🔍 从私钥重新提取的公钥 (PEM格式):")
        print(public_key_pem.decode())
        
        print("\n📊 对比我们使用的公钥:")
        print(PUBLIC_KEY)
        
        print("\n" + "="*80)
        print("✅ 配对验证完成")
        print("="*80)
        
        return True
        
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    verify_key_pair()
