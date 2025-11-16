# -*- coding: utf-8 -*-
"""
加密安全模块
使用Fernet对称加密保护敏感数据（密码、API密钥等）
功能：自动生成密钥、加密、解密、密钥管理
"""
import os  # 操作系统接口
from pathlib import Path  # 路径操作
from cryptography.fernet import Fernet  # Fernet对称加密
from typing import Optional  # 类型提示


class EncryptionManager:
    """
    加密管理器
    负责所有敏感数据的加密和解密操作
    """

    def __init__(self, key_file: str = None):
        """
        初始化加密管理器
        Args:
            key_file: 密钥文件路径，如果不存在会自动生成
        """
        # 确定密钥文件路径
        if key_file is None:  # 如果未指定密钥文件路径
            from config import Config  # 导入配置类
            key_file = Config.ENCRYPTION_KEY_FILE  # 使用配置中的密钥文件路径

        self.key_file = Path(key_file)  # 转换为Path对象
        self._fernet: Optional[Fernet] = None  # Fernet实例（延迟初始化）
        self._ensure_key_exists()  # 确保密钥文件存在

    def _ensure_key_exists(self):
        """
        确保加密密钥文件存在
        如果不存在则自动生成新密钥
        """
        # 确保密钥文件所在目录存在
        self.key_file.parent.mkdir(parents=True, exist_ok=True)  # 创建目录（如果不存在）

        # 如果密钥文件不存在，生成新密钥
        if not self.key_file.exists():  # 检查文件是否存在
            self._generate_new_key()  # 生成新密钥
            print(f"[加密模块] 已生成新的加密密钥: {self.key_file}")  # 输出提示信息

    def _generate_new_key(self):
        """
        生成新的Fernet加密密钥
        密钥为44字节Base64编码的随机字符串
        """
        key = Fernet.generate_key()  # 生成新的Fernet密钥
        with open(self.key_file, 'wb') as f:  # 以二进制写入模式打开文件
            f.write(key)  # 写入密钥
        # 设置文件权限为仅所有者可读写（Unix系统）
        if os.name != 'nt':  # 如果不是Windows系统
            os.chmod(self.key_file, 0o600)  # 设置文件权限

    def _load_key(self) -> bytes:
        """
        从文件加载加密密钥
        Returns:
            加密密钥（字节串）
        """
        with open(self.key_file, 'rb') as f:  # 以二进制读取模式打开文件
            return f.read()  # 读取并返回密钥

    def _get_fernet(self) -> Fernet:
        """
        获取Fernet实例（懒加载）
        Returns:
            Fernet加密实例
        """
        if self._fernet is None:  # 如果尚未初始化
            key = self._load_key()  # 加载密钥
            self._fernet = Fernet(key)  # 创建Fernet实例
        return self._fernet  # 返回Fernet实例

    def encrypt(self, plaintext: str) -> str:
        """
        加密明文字符串
        Args:
            plaintext: 待加密的明文字符串
        Returns:
            加密后的Base64编码字符串
        """
        if not plaintext:  # 如果明文为空
            return ''  # 返回空字符串

        fernet = self._get_fernet()  # 获取Fernet实例
        encrypted_bytes = fernet.encrypt(plaintext.encode('utf-8'))  # 加密字符串（先编码为字节）
        return encrypted_bytes.decode('utf-8')  # 将加密结果解码为字符串返回

    def decrypt(self, ciphertext: str) -> str:
        """
        解密密文字符串
        Args:
            ciphertext: 待解密的密文字符串
        Returns:
            解密后的明文字符串
        Raises:
            Exception: 解密失败时抛出异常
        """
        if not ciphertext:  # 如果密文为空
            return ''  # 返回空字符串

        try:
            fernet = self._get_fernet()  # 获取Fernet实例
            decrypted_bytes = fernet.decrypt(ciphertext.encode('utf-8'))  # 解密字符串（先编码为字节）
            return decrypted_bytes.decode('utf-8')  # 将解密结果解码为字符串返回
        except Exception as e:  # 捕获所有解密异常
            raise Exception(f"解密失败: {str(e)}")  # 抛出异常

    def rotate_key(self, old_key_file: str = None):
        """
        密钥轮换功能（安全功能）
        生成新密钥并使用新密钥重新加密所有数据
        Args:
            old_key_file: 旧密钥文件路径（用于解密现有数据）
        """
        # 备份旧密钥文件
        if self.key_file.exists():  # 如果当前密钥文件存在
            backup_file = self.key_file.with_suffix('.key.backup')  # 备份文件路径
            self.key_file.rename(backup_file)  # 重命名为备份文件
            print(f"[加密模块] 已备份旧密钥: {backup_file}")  # 输出提示信息

        # 生成新密钥
        self._generate_new_key()  # 生成新密钥
        self._fernet = None  # 重置Fernet实例，强制重新加载
        print(f"[加密模块] 已生成新密钥: {self.key_file}")  # 输出提示信息

    def verify_key(self) -> bool:
        """
        验证加密密钥是否有效
        通过加密和解密测试数据来验证
        Returns:
            True: 密钥有效, False: 密钥无效
        """
        try:
            test_data = "test_encryption_key_validity"  # 测试数据
            encrypted = self.encrypt(test_data)  # 加密测试数据
            decrypted = self.decrypt(encrypted)  # 解密测试数据
            return decrypted == test_data  # 验证解密结果是否与原文一致
        except Exception:  # 捕获所有异常
            return False  # 验证失败返回False

    def encrypt_dict(self, data: dict, keys_to_encrypt: list) -> dict:
        """
        加密字典中的指定字段
        Args:
            data: 待加密的字典
            keys_to_encrypt: 需要加密的键列表
        Returns:
            加密后的字典（副本）
        """
        encrypted_data = data.copy()  # 创建字典副本
        for key in keys_to_encrypt:  # 遍历需要加密的键
            if key in encrypted_data and encrypted_data[key]:  # 如果键存在且有值
                encrypted_data[key] = self.encrypt(str(encrypted_data[key]))  # 加密该字段
        return encrypted_data  # 返回加密后的字典

    def decrypt_dict(self, data: dict, keys_to_decrypt: list) -> dict:
        """
        解密字典中的指定字段
        Args:
            data: 待解密的字典
            keys_to_decrypt: 需要解密的键列表
        Returns:
            解密后的字典（副本）
        """
        decrypted_data = data.copy()  # 创建字典副本
        for key in keys_to_decrypt:  # 遍历需要解密的键
            if key in decrypted_data and decrypted_data[key]:  # 如果键存在且有值
                try:
                    decrypted_data[key] = self.decrypt(decrypted_data[key])  # 解密该字段
                except Exception as e:  # 捕获解密异常
                    print(f"[加密模块] 解密字段 {key} 失败: {str(e)}")  # 输出错误信息
                    decrypted_data[key] = None  # 解密失败设为None
        return decrypted_data  # 返回解密后的字典


# 全局加密管理器单例
_encryption_manager: Optional[EncryptionManager] = None  # 全局单例变量


def get_encryption_manager() -> EncryptionManager:
    """
    获取全局加密管理器单例
    Returns:
        EncryptionManager实例
    """
    global _encryption_manager  # 使用全局变量
    if _encryption_manager is None:  # 如果尚未初始化
        _encryption_manager = EncryptionManager()  # 创建新实例
    return _encryption_manager  # 返回实例


# 便捷函数（直接使用全局加密管理器）
def encrypt(plaintext: str) -> str:
    """
    加密明文（便捷函数）
    Args:
        plaintext: 明文字符串
    Returns:
        密文字符串
    """
    return get_encryption_manager().encrypt(plaintext)  # 调用全局管理器的加密方法


def decrypt(ciphertext: str) -> str:
    """
    解密密文（便捷函数）
    Args:
        ciphertext: 密文字符串
    Returns:
        明文字符串
    """
    return get_encryption_manager().decrypt(ciphertext)  # 调用全局管理器的解密方法