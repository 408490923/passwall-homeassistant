"""OpenWRT Passwall integration for Home Assistant using SSH."""
import asyncio
import logging
from typing import Any

import asyncssh
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    Platform,
)
from homeassistant.core import HomeAssistant

from .const import DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SWITCH]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up OpenWRT Passwall from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    
    coordinator = OpenWRTPasswallCoordinator(
        hass,
        entry.data[CONF_HOST],
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
        entry.data.get(CONF_PORT, DEFAULT_PORT),
    )
    
    await coordinator.async_config_entry_first_refresh()
    
    hass.data[DOMAIN][entry.entry_id] = coordinator
    
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    
    return unload_ok


class OpenWRTPasswallCoordinator:
    """Coordinator for OpenWRT Passwall API."""
    
    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        username: str,
        password: str,
        port: int,
    ) -> None:
        """Initialize coordinator."""
        self.hass = hass
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self._is_on = False
        self._lock = asyncio.Lock()
    
    async def _execute_command(self, command: str) -> str:
        """Execute command on OpenWRT via SSH."""
        try:
            async with asyncssh.connect(
                self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                known_hosts=None,
            ) as conn:
                result = await conn.run(command)
                if result.exit_status != 0:
                    _LOGGER.error("命令执行失败: %s, 错误: %s", command, result.stderr)
                    raise Exception(f"命令执行失败: {result.stderr}")
                return result.stdout.strip()
        except Exception as err:
            _LOGGER.error("SSH 命令执行失败: %s", err)
            raise
    
    async def async_get_status(self) -> bool:
        """Get current status of Passwall using UCI."""
        try:
            # 使用 UCI 获取 Passwall 状态
            output = await self._execute_command("uci get passwall.@global[0].enabled 2>/dev/null || echo '0'")
            
            # 清理输出，移除警告信息
            output = output.strip().strip("'").strip('"')
            
            # 过滤掉 SSH 警告信息
            lines = output.split('\n')
            for line in reversed(lines):
                line = line.strip()
                if line and not line.startswith('Warning'):
                    output = line
                    break
            
            # 检查状态
            self._is_on = output == "1" or output.lower() == "enabled"
            _LOGGER.debug("Passwall 状态: %s (原始值: '%s')", "开启" if self._is_on else "关闭", output)
            return self._is_on
        except Exception as err:
            _LOGGER.error("获取 Passwall 状态失败: %s", err)
            return self._is_on
    
    async def async_turn_on(self) -> bool:
        """Turn on Passwall using UCI."""
        async with self._lock:
            try:
                # 设置 UCI 配置并提交
                await self._execute_command("uci set passwall.@global[0].enabled='1' && uci commit passwall")
                
                # 重启 Passwall 服务
                await self._execute_command("/etc/init.d/passwall restart")
                
                # 等待服务启动
                await asyncio.sleep(3)
                
                # 验证是否启动成功
                self._is_on = await self.async_get_status()
                return self._is_on
            except Exception as err:
                _LOGGER.error("开启 Passwall 失败: %s", err)
                return False
    
    async def async_turn_off(self) -> bool:
        """Turn off Passwall using UCI."""
        async with self._lock:
            try:
                # 设置 UCI 配置并提交
                await self._execute_command("uci set passwall.@global[0].enabled='0' && uci commit passwall")
                
                # 停止 Passwall 服务
                await self._execute_command("/etc/init.d/passwall stop")
                
                # 等待服务停止
                await asyncio.sleep(2)
                
                # 验证是否停止成功
                self._is_on = await self.async_get_status()
                return not self._is_on
            except Exception as err:
                _LOGGER.error("关闭 Passwall 失败: %s", err)
                return False
    
    async def async_config_entry_first_refresh(self) -> None:
        """Refresh data for first time."""
        await self.async_get_status()