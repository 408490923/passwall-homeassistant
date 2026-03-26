#!/bin/bash

# PassWall 一键开关脚本

# 配置参数
ROUTER_IP="10.0.3.1"
USERNAME="root"
PASSWORD="Zxcas.1990"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 函数：显示帮助信息
show_help() {
    echo -e "${YELLOW}PassWall 一键开关脚本${NC}"
    echo -e "用法: $0 [start|stop|toggle|status]"
    echo -e ""
    echo -e "选项:"
    echo -e "  start    开启 PassWall"
    echo -e "  stop     关闭 PassWall"
    echo -e "  toggle   切换 PassWall 状态"
    echo -e "  status   显示 PassWall 当前状态"
    echo -e "  help     显示此帮助信息"
    echo -e ""
}

# 函数：SSH执行命令
ssh_exec() {
    local cmd="$1"
    echo "DEBUG: Executing: $cmd" > debug_ssh.txt
    sshpass -p "$PASSWORD" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 "$USERNAME@$ROUTER_IP" "$cmd" 2>&1
}

# 函数：获取当前状态
get_status() {
    # 尝试获取主开关状态
    local status=$(ssh_exec "uci get passwall.@global[0].enabled")
    
    # 保存原始状态到调试文件
    echo "DEBUG: Raw status: '$status'" >> debug_ssh.txt
    
    # 过滤掉SSH警告信息，只保留最后一行的数字
    status=$(echo "$status" | grep -v "Warning:" | tail -1 | tr -d '\n' | tr -d '\r' | tr -d ' ' | tr -d "'" | tr -d '"')
    
    # 保存清理后的状态到调试文件
    echo "DEBUG: Cleaned status: '$status'" >> debug_ssh.txt
    
    if [ "$status" == "1" ] || [ "$status" == "enabled" ]; then
        echo "enabled"
    else
        echo "disabled"
    fi
}

# 函数：设置状态
set_status() {
    local new_status=$1
    local current_status=$(get_status)
    
    if [ "$new_status" == "$current_status" ]; then
        echo -e "${YELLOW}PassWall 当前已是${new_status}状态${NC}"
        return 0
    fi
    
    # 使用正确的配置结构 passwall.@global[0].enabled
    local config_cmd="passwall.@global[0].enabled"
    
    # 设置新状态
    local uci_status
    if [ "$new_status" == "enabled" ]; then
        uci_status=$(ssh_exec "uci set ${config_cmd}='1' && uci commit passwall")
        if [ $? -eq 0 ]; then
            ssh_exec "/etc/init.d/passwall restart"
        fi
    else
        uci_status=$(ssh_exec "uci set ${config_cmd}='0' && uci commit passwall")
        if [ $? -eq 0 ]; then
            ssh_exec "/etc/init.d/passwall stop"
        fi
    fi
    
    # 检查结果
    local updated_status=$(get_status)
    if [ "$updated_status" == "$new_status" ]; then
        if [ "$new_status" == "enabled" ]; then
            echo -e "${GREEN}PassWall 已成功开启${NC}"
        else
            echo -e "${RED}PassWall 已成功关闭${NC}"
        fi
        return 0
    else
        echo -e "${RED}PassWall 状态切换失败${NC}"
        echo "DEBUG: UCI status: $uci_status" >> debug_ssh.txt
        return 1
    fi
}

# 主函数
main() {
    # 解析参数
    if [ $# -ne 1 ]; then
        show_help
        return 1
    fi
    
    case "$1" in
        start)
            action="enabled"
            ;;
        stop)
            action="disabled"
            ;;
        toggle)
            action="toggle"
            ;;
        status)
            action="status"
            ;;
        help)
            show_help
            return 0
            ;;
        *)
            echo -e "${RED}无效的参数: $1${NC}"
            show_help
            return 1
            ;;
    esac
    
    echo -e "${YELLOW}正在连接到路由器...${NC}"
    
    # 执行相应操作
    case "$action" in
        enabled|disabled)
            set_status "$action"
            ;;
        toggle)
            current_status=$(get_status)
            if [ "$current_status" == "enabled" ]; then
                set_status "disabled"
            else
                set_status "enabled"
            fi
            ;;
        status)
            current_status=$(get_status)
            if [ "$current_status" == "enabled" ]; then
                echo -e "${GREEN}PassWall 当前状态: 已开启${NC}"
            else
                echo -e "${RED}PassWall 当前状态: 已关闭${NC}"
            fi
            ;;
    esac
}

# 执行主函数
main "$@"
