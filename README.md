# OpenWRT Passwall Home Assistant 集成

这是一个用于 Home Assistant 的自定义集成，可以通过 SSH 控制 OpenWRT 路由器上的 Passwall 插件。

## 功能特性

- 通过 SSH 连接 OpenWRT 路由器
- 获取 Passwall 插件的运行状态
- 通过 Home Assistant UI 控制 Passwall 的开启和关闭
- 支持多个路由器配置
- 实时状态更新 (5秒扫描间隔)
- 支持自定义 SSH 端口

## 安装方法

1. 将 `custom_components/openwrt_passwall` 文件夹复制到您的 Home Assistant 配置目录中的 `custom_components` 文件夹下。

2. 重启 Home Assistant。

3. 在 Home Assistant 中，进入 **设置** -> **设备与服务** -> **添加集成**。

4. 搜索并选择 **OpenWRT Passwall**。

5. 填写以下信息：
   - **路由器地址**: 您的 OpenWRT 路由器 IP 地址（例如：10.0.3.1）
   - **用户名**: 路由器 SSH 登录用户名（例如：root）
   - **密码**: 路由器 SSH 登录密码
   - **SSH 端口**: 路由器 SSH 端口（默认：22）

6. 点击提交完成配置。

## 使用方法

配置完成后，您可以在 Home Assistant 中：

1. 在 **设置** -> **设备与服务** 中找到 Passwall 开关实体
2. 在仪表盘中添加 Passwall 开关卡片
3. 通过开关控制 Passwall 的开启和关闭
4. 查看实时的 Passwall 状态

## 配置示例

根据您提供的信息：
- 路由器地址: `10.0.3.1`
- 用户名: `root`
- 密码: `password`
- SSH 端口: `22`（默认值，可自定义）
- Home Assistant 地址: `10.0.2.2:8123`

## 工作原理

本集成通过 SSH 连接到 OpenWRT 路由器，执行以下命令：

- **获取状态**: `uci get passwall.@global[0].enabled` - 检查 Passwall 全局配置
- **开启 Passwall**: `uci set passwall.@global[0].enabled='1' && uci commit passwall && /etc/init.d/passwall restart` - 设置启用并重启服务
- **关闭 Passwall**: `uci set passwall.@global[0].enabled='0' && uci commit passwall && /etc/init.d/passwall stop` - 设置禁用并停止服务

## 故障排除

如果遇到连接问题，请检查：

1. 确保路由器地址正确且可以从 Home Assistant 访问
2. 确认 SSH 用户名和密码正确
3. 确保路由器的 SSH 服务已启用（默认端口 22）
4. 检查路由器的防火墙设置，允许来自 Home Assistant 的 SSH 访问
5. 查看 Home Assistant 日志获取详细错误信息

## 前提条件

- OpenWRT 路由器已安装 Passwall 插件
- 路由器的 SSH 服务已启用
- Home Assistant 可以访问路由器的 SSH 端口（默认 22）
- SSH 用户具有执行 Passwall 控制命令的权限

## 安全建议

- 限制 SSH 访问的 IP 地址范围
- 定期更新路由器密码
- 考虑使用非标准 SSH 端口

## 开发

此集成使用以下技术：
- Home Assistant Config Flow
- Home Assistant Switch Platform
- asyncssh for SSH connections