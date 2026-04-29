#!/usr/bin/env python3
# 检查不同换行符的SHA256

import hashlib

print("=" * 120)
print("🔍 检查不同换行符的SHA-256")
print("=" * 120)

# 公钥内容
PK_CONTENT = "MCowBQYDK2VwAyEA/L7uCjBiJtIqcUWBKzFTdILB1xbSuGk/ErRxDU+EuZc="

print(f"\n公钥内容: {PK_CONTENT}")

# 测试1: \n
pub1 = f"-----BEGIN PUBLIC KEY-----\n{PK_CONTENT}\n-----END PUBLIC KEY-----"
sha1 = hashlib.sha256(pub1.encode('utf-8')).hexdigest()
print(f"\n1. LF换行 (\n) SHA256: {sha1}")
print(repr(pub1))

# 测试2: \r\n
pub2 = f"-----BEGIN PUBLIC KEY-----\r\n{PK_CONTENT}\r\n-----END PUBLIC KEY-----"
sha2 = hashlib.sha256(pub2.encode('utf-8')).hexdigest()
print(f"\n2. CRLF换行 (\r\n) SHA256: {sha2}")
print(repr(pub2))

# 测试3: \r
pub3 = f"-----BEGIN PUBLIC KEY-----\r{PK_CONTENT}\r-----END PUBLIC KEY-----"
sha3 = hashlib.sha256(pub3.encode('utf-8')).hexdigest()
print(f"\n3. CR换行 (\r) SHA256: {sha3}")
print(repr(pub3))

# 目标SHA256
target_sha = "fa9e726483bf99e6104c0165bdc2c00f5c1bf1bd7bc53d7fc17367511db75d9f"
print(f"\n\n目标SHA-256: {target_sha}")

print(f"\n{'='*120}")
if sha1 == target_sha:
    print("✅✅✅ 是LF换行！匹配！")
elif sha2 == target_sha:
    print("✅✅✅ 是CRLF换行！匹配！")
elif sha3 == target_sha:
    print("✅✅✅ 是CR换行！匹配！")
else:
    print("❌ 都不匹配！需要其他检查！")

print(f"{'='*120}")
